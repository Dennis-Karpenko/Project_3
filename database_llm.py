#!/usr/bin/env python3
"""
database_llm.py

Local script for CS336 Project 3:
  user natural-language question
    -> prompt template
    -> local llama.cpp LLM
    -> extracted SQL SELECT query
    -> optional SSH execution on ilab via paramiko
    -> printed result table

Install locally:
  pip install llama-cpp-python paramiko

Local-only run:
  python database_llm.py --model qwen.gguf --prompt Prompt_template.txt

Full remote-execution run:
  python database_llm.py --model qwen.gguf --prompt Prompt_template.txt --execute-remote --ssh-host butter.cs.rutgers.edu

When --execute-remote is used, this script prompts interactively for:
  SSH NetID
  SSH password
The password is read with getpass and is not displayed.
"""

from __future__ import annotations

import argparse
import getpass
import re
import sys
from pathlib import Path
from typing import Optional

try:
    from llama_cpp import Llama
except ImportError:
    Llama = None  # handled in main()

try:
    import paramiko
except ImportError:
    paramiko = None  # handled only if --execute-remote is used


DISALLOWED_SQL_WORDS = {
    "insert", "update", "delete", "drop", "alter", "create", "truncate",
    "grant", "revoke", "copy", "vacuum", "analyze", "merge"
}


class RemoteExecutionError(RuntimeError):
    """Raised when the ilab remote command fails."""


def load_text_file(path: str | Path) -> str:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return path.read_text(encoding="utf-8")


def build_prompt(template: str, question: str) -> str:
    """
    Inserts the user's question into the prompt template.

    Supports the placeholder:
      [Insert Query Here]

    Also supports a fallback where the question is appended near the end.
    """
    question = question.strip()

    if "[Insert Query Here]" in template:
        prompt = template.replace("[Insert Query Here]", question)
    else:
        prompt = template.rstrip() + f"\n\nUser question:\n{question}\n\nSQL:\n"

    # Small local models tend to behave better when the final thing they see is SQL:.
    if not prompt.rstrip().endswith("SQL:"):
        prompt = prompt.rstrip() + f"\n\nUser question:\n{question}\n\nSQL:\n"

    return prompt


def strip_qwen_thinking(text: str) -> str:
    """
    Qwen reasoning models may emit <think>...</think> or trailing <think> blocks.
    For SQL extraction, keep text before the first thinking block when SQL came first.
    """
    think_index = text.lower().find("<think>")
    if think_index != -1:
        before_think = text[:think_index].strip()
        if before_think:
            return before_think
    return text


def extract_sql(raw_output: str) -> str:
    """
    Extracts a single PostgreSQL SELECT/WITH query from model output.

    Handles outputs like:
      SELECT ...;
      ```sql SELECT ...; ```
      SELECT ...; <think> reasoning text...
      Here is the query: SELECT ...;
    """
    text = strip_qwen_thinking(raw_output.strip())

    # Remove common markdown fences while preserving the SQL inside.
    text = re.sub(r"^```(?:sql|postgresql)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)

    # Find the first SELECT or WITH.
    match = re.search(r"\b(select|with)\b", text, flags=re.IGNORECASE)
    if not match:
        raise ValueError("No SELECT or WITH query found in LLM output.")

    sql = text[match.start():].strip()

    # Cut off common prompt-continuation artifacts.
    artifact_patterns = [
        r"\n\s*Q\s*:",
        r"\n\s*Question\s*:",
        r"\n\s*User question\s*:",
        r"\n\s*A\s*:",
        r"\n\s*Answer\s*:",
        r"\n\s*Explanation\s*:",
        r"\n\s*<think>",
    ]
    for pattern in artifact_patterns:
        artifact = re.search(pattern, sql, flags=re.IGNORECASE)
        if artifact:
            sql = sql[:artifact.start()].strip()

    # Prefer stopping at the first semicolon, if present.
    semicolon_index = sql.find(";")
    if semicolon_index != -1:
        sql = sql[:semicolon_index + 1].strip()
    else:
        sql = sql.strip() + ";"

    validate_select_only(sql)
    return sql


def validate_select_only(sql: str) -> None:
    """
    Basic safety check. This is not a full SQL parser, but it prevents obvious non-SELECT output.
    """
    cleaned = sql.strip().lower()

    if not (cleaned.startswith("select") or cleaned.startswith("with")):
        raise ValueError("Generated SQL must start with SELECT or WITH.")

    tokens = set(re.findall(r"\b[a-z_]+\b", cleaned))
    forbidden_found = sorted(tokens.intersection(DISALLOWED_SQL_WORDS))
    if forbidden_found:
        raise ValueError(f"Generated SQL contains disallowed keyword(s): {', '.join(forbidden_found)}")


def generate_sql(
    llm: "Llama",
    prompt: str,
    max_tokens: int,
    temperature: float,
    top_p: float,
) -> tuple[str, str]:
    """Calls llama.cpp and returns (raw_output, extracted_sql)."""
    response = llm(
        prompt,
        max_tokens=max_tokens,
        temperature=temperature,
        top_p=top_p,
        stop=["\n\nQ:", "\nQ:", "\n\nQuestion:", "\n\nUser question:", "\nA:", "\n<think>", "<think>", "</s>"],
    )

    raw_output = response["choices"][0]["text"].strip()
    sql = extract_sql(raw_output)
    return raw_output, sql


class IlabSSHRunner:
    """
    Keeps one SSH connection open and sends extracted SQL to a remote ilab script.

    The SQL is sent through stdin to avoid shell-quoting problems with SQL strings.
    The remote ilab_script.py should read from stdin when no command-line SQL argument is present.
    """

    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        remote_command: str,
        port: int = 22,
        timeout: int = 30,
    ) -> None:
        if paramiko is None:
            raise RuntimeError("paramiko is not installed. Install it locally with: pip install paramiko")

        self.host = host
        self.username = username
        self.password = password
        self.remote_command = remote_command
        self.port = port
        self.timeout = timeout
        self.client: Optional["paramiko.SSHClient"] = None

    def connect(self) -> None:
        client = paramiko.SSHClient()
        client.load_system_host_keys()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(
            hostname=self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            timeout=self.timeout,
            banner_timeout=self.timeout,
            auth_timeout=self.timeout,
            look_for_keys=True,
            allow_agent=True,
        )
        self.client = client

    def close(self) -> None:
        if self.client is not None:
            self.client.close()
            self.client = None

    def run_sql(self, sql: str) -> str:
        if self.client is None:
            raise RuntimeError("SSH client is not connected.")

        stdin, stdout, stderr = self.client.exec_command(
            self.remote_command,
            get_pty=False,
            timeout=None,
        )
        stdin.write(sql)
        stdin.write("\n")
        stdin.channel.shutdown_write()

        out = stdout.read().decode("utf-8", errors="replace")
        err = stderr.read().decode("utf-8", errors="replace")
        exit_code = stdout.channel.recv_exit_status()

        if exit_code != 0:
            raise RemoteExecutionError(
                f"Remote command failed with exit code {exit_code}.\nSTDERR:\n{err}\nSTDOUT:\n{out}"
            )

        if err.strip():
            return out.rstrip() + "\n\n[remote stderr]\n" + err.rstrip()
        return out.rstrip()


def make_ssh_runner(args: argparse.Namespace) -> Optional[IlabSSHRunner]:
    if not args.execute_remote:
        return None

    if paramiko is None:
        raise RuntimeError("paramiko is not installed. Install it locally with: pip install paramiko")

    ssh_user = input("SSH NetID: ").strip()
    if not ssh_user:
        raise ValueError("SSH NetID cannot be blank.")

    ssh_password = getpass.getpass("SSH password: ")

    runner = IlabSSHRunner(
        host=args.ssh_host,
        username=ssh_user,
        password=ssh_password,
        remote_command=args.remote_command,
        port=args.ssh_port,
        timeout=args.ssh_timeout,
    )
    print(f"Connecting to {ssh_user}@{args.ssh_host}...")
    runner.connect()
    print("SSH connected.\n")
    return runner


def interactive_loop(
    llm: "Llama",
    template: str,
    max_tokens: int,
    temperature: float,
    top_p: float,
    show_prompt: bool,
    show_raw: bool,
    ssh_runner: Optional[IlabSSHRunner],
) -> None:
    print("Type a database question, or type exit to quit.\n")

    while True:
        try:
            question = input("Question> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            return

        if question == "exit":
            print("Exiting.")
            return

        if not question:
            continue

        prompt = build_prompt(template, question)

        if show_prompt:
            print("\n----- FULL PROMPT SENT TO LLM -----")
            print(prompt)
            print("----- END PROMPT -----\n")

        try:
            raw_output, sql = generate_sql(
                llm=llm,
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
            )
        except Exception as exc:
            print(f"\nLLM/SQL extraction error: {exc}\n")
            continue

        if show_raw:
            print("\n----- RAW LLM OUTPUT -----")
            print(raw_output)

        print("\n----- EXTRACTED SQL -----")
        print(sql)

        if ssh_runner is not None:
            try:
                result = ssh_runner.run_sql(sql)
            except Exception as exc:
                print(f"\nREMOTE EXECUTION ERROR:\n{exc}\n")
                continue

            print("\n----- DATABASE RESULT -----")
            print(result if result else "[No rows returned]")

        print()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate PostgreSQL SELECT queries from natural language using a local llama.cpp model, optionally execute them on ilab over SSH."
    )
    parser.add_argument(
        "--model",
        required=True,
        help="Path to local GGUF model file, e.g. Qwen/Phi GGUF.",
    )
    parser.add_argument(
        "--prompt",
        default="Prompt_template.txt",
        help="Path to prompt template text file. Default: Prompt_template.txt",
    )
    parser.add_argument(
        "--n-ctx",
        type=int,
        default=2560,
        help="Context window for llama.cpp. Default: 2560.",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=120,
        help="Maximum tokens generated by the LLM. Default: 120. Increase to 200 if queries get cut off.",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="Lower is more deterministic. Default: 0.0.",
    )
    parser.add_argument(
        "--top-p",
        type=float,
        default=0.9,
        help="Nucleus sampling parameter. Default: 0.9.",
    )
    parser.add_argument(
        "--n-gpu-layers",
        type=int,
        default=0,
        help="Number of layers to offload to GPU. Use 0 for CPU-only. Default: 0.",
    )
    parser.add_argument(
        "--verbose-llama",
        action="store_true",
        help="Show llama.cpp internal logs.",
    )
    parser.add_argument(
        "--show-prompt",
        action="store_true",
        help="Print the full prompt before generation for debugging.",
    )
    parser.add_argument(
        "--show-raw",
        action="store_true",
        help="Print the raw LLM output. Useful for transcripts/debugging, but noisier.",
    )

    # SSH / ilab options. Username/password are prompted interactively to match the project flow.
    parser.add_argument(
        "--execute-remote",
        action="store_true",
        help="After generating SQL, send it to ilab over SSH and print the database result.",
    )
    parser.add_argument(
        "--ssh-host",
        default="butter.cs.rutgers.edu",
        help="ilab SSH host. Default: butter.cs.rutgers.edu",
    )
    parser.add_argument(
        "--ssh-port",
        type=int,
        default=22,
        help="SSH port. Default: 22.",
    )
    parser.add_argument(
        "--ssh-timeout",
        type=int,
        default=30,
        help="SSH connection timeout in seconds. Default: 30.",
    )
    parser.add_argument(
        "--remote-command",
        default="python3 ~/Data_MGMT/ilab_script.py",
        help="Command to run on ilab. SQL is sent to this command over stdin. Default: python3 ~/Data_MGMT/ilab_script.py",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if Llama is None:
        print(
            "ERROR: llama-cpp-python is not installed.\n"
            "Install it with:\n"
            "  pip install llama-cpp-python",
            file=sys.stderr,
        )
        return 1

    try:
        template = load_text_file(args.prompt)
    except Exception as exc:
        print(f"ERROR loading prompt template: {exc}", file=sys.stderr)
        return 1

    model_path = Path(args.model)
    if not model_path.exists():
        print(f"ERROR: model file not found: {model_path}", file=sys.stderr)
        return 1

    ssh_runner: Optional[IlabSSHRunner] = None
    try:
        ssh_runner = make_ssh_runner(args)
    except Exception as exc:
        print(f"ERROR setting up SSH: {exc}", file=sys.stderr)
        return 1

    print("Loading local LLM...")
    try:
        llm = Llama(
            model_path=str(model_path),
            n_ctx=args.n_ctx,
            n_gpu_layers=args.n_gpu_layers,
            verbose=args.verbose_llama,
        )
    except Exception as exc:
        if ssh_runner is not None:
            ssh_runner.close()
        print(f"ERROR loading model: {exc}", file=sys.stderr)
        return 1

    try:
        interactive_loop(
            llm=llm,
            template=template,
            max_tokens=args.max_tokens,
            temperature=args.temperature,
            top_p=args.top_p,
            show_prompt=args.show_prompt,
            show_raw=args.show_raw,
            ssh_runner=ssh_runner,
        )
    finally:
        if ssh_runner is not None:
            ssh_runner.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
