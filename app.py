"""
app.py
------
Streamlit frontend for the HMDA Natural Language Database Query Tool.
Run with: streamlit run app.py
"""

import re
import io
import getpass
import shlex
import warnings
import paramiko
import pandas as pd
import streamlit as st
from llama_cpp import Llama

warnings.filterwarnings("ignore")

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="HMDA Query Tool",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, .stApp {
    background-color: #0a0e1a !important;
    color: #e2e8f0;
    font-family: 'Syne', sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }

/* ── hero header ── */
.hero {
    padding: 2.5rem 0 1.5rem 0;
    border-bottom: 1px solid #1e293b;
    margin-bottom: 2rem;
}
.hero-title {
    font-size: 2.8rem;
    font-weight: 800;
    letter-spacing: -1.5px;
    color: #f8fafc;
    line-height: 1;
}
.hero-title span {
    color: #38bdf8;
}
.hero-sub {
    font-size: 0.95rem;
    color: #475569;
    margin-top: 0.4rem;
    font-family: 'JetBrains Mono', monospace;
}

/* ── login box ── */
.login-box {
    max-width: 420px;
    margin: 6rem auto;
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 16px;
    padding: 2.5rem;
}
.login-box h2 {
    font-size: 1.6rem;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 0.3rem;
}
.login-box p {
    font-size: 0.85rem;
    color: #475569;
    font-family: 'JetBrains Mono', monospace;
    margin-bottom: 1.5rem;
}

/* ── section labels ── */
.label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #38bdf8;
    margin-bottom: 0.5rem;
    font-family: 'JetBrains Mono', monospace;
}

/* ── question display ── */
.q-display {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-left: 3px solid #38bdf8;
    border-radius: 10px;
    padding: 1.2rem 1.5rem;
    font-size: 1.1rem;
    color: #f1f5f9;
    margin-bottom: 1.5rem;
}

/* ── result panels ── */
.panel {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1rem;
}

/* ── user badge ── */
.badge {
    display: inline-block;
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 20px;
    padding: 0.3rem 0.9rem;
    font-size: 0.8rem;
    color: #94a3b8;
    font-family: 'JetBrains Mono', monospace;
}
.badge span { color: #38bdf8; }

/* ── buttons ── */
.stButton > button {
    background: #38bdf8 !important;
    color: #0a0e1a !important;
    border: none !important;
    font-weight: 700 !important;
    font-family: 'Syne', sans-serif !important;
    font-size: 0.95rem !important;
    border-radius: 8px !important;
    padding: 0.6rem 1.5rem !important;
    transition: all 0.15s ease !important;
}
.stButton > button:hover {
    background: #7dd3fc !important;
    transform: translateY(-1px) !important;
}

/* ── inputs ── */
.stTextInput input, .stTextArea textarea {
    background: #0f172a !important;
    border: 1px solid #1e293b !important;
    color: #f1f5f9 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.95rem !important;
    border-radius: 8px !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #38bdf8 !important;
    box-shadow: 0 0 0 2px rgba(56,189,248,0.15) !important;
}
.stTextInput label, .stTextArea label {
    color: #94a3b8 !important;
    font-size: 0.85rem !important;
}

/* ── code blocks ── */
.stCode pre, pre code {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.9rem !important;
    background: #020617 !important;
}

/* ── dataframe ── */
.stDataFrame { border-radius: 10px; overflow: hidden; }

/* ── divider ── */
hr { border-color: #1e293b !important; margin: 1.5rem 0 !important; }

/* ── expander ── */
.streamlit-expanderHeader {
    color: #38bdf8 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85rem !important;
}
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
# Update these paths if your files live somewhere else.
# MODEL_PATH can be absolute or relative to the folder where you run Streamlit.
MODEL_PATH      = "qwen.gguf"
PROMPT_PATH     = "Prompt_template.txt"
ILAB_HOST       = "butter.cs.rutgers.edu"
ILAB_SCRIPT     = "~/Data_MGMT/ilab_script.py"
LLM_CONTEXT     = 2560
LLM_MAX_TOKENS  = 120

# ── Session state init ────────────────────────────────────────────────────────
for key, default in [
    ("logged_in", False), ("username", ""), ("password", ""),
    ("history", [])
]:
    if key not in st.session_state:
        st.session_state[key] = default

# ── Cached helpers ────────────────────────────────────────────────────────────
@st.cache_resource
def load_llm():
    return Llama(model_path=MODEL_PATH, n_ctx=LLM_CONTEXT, verbose=False)

@st.cache_data
def load_prompt_template() -> str:
    with open(PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read()

def build_prompt(question: str) -> str:
    """Use the same prompt template as the working command-line version."""
    template = load_prompt_template()
    question = question.strip()

    if "[Insert Query Here]" in template:
        prompt = template.replace("[Insert Query Here]", question)
    else:
        prompt = template.rstrip() + f"\n\nUser question:\n{question}\n\nSQL:\n"

    if not prompt.rstrip().endswith("SQL:"):
        prompt = prompt.rstrip() + f"\n\nUser question:\n{question}\n\nSQL:\n"

    return prompt

def validate_select_only(sql: str) -> None:
    cleaned = sql.strip().lower()
    if not (cleaned.startswith("select") or cleaned.startswith("with")):
        raise ValueError("Generated SQL must start with SELECT or WITH.")

    disallowed = {
        "insert", "update", "delete", "drop", "alter", "create", "truncate",
        "grant", "revoke", "copy", "vacuum", "analyze", "merge"
    }
    tokens = set(re.findall(r"\b[a-z_]+\b", cleaned))
    bad = sorted(tokens.intersection(disallowed))
    if bad:
        raise ValueError(f"Generated SQL contains disallowed keyword(s): {', '.join(bad)}")

def strip_qwen_thinking(text: str) -> str:
    think_index = text.lower().find("<think>")
    if think_index != -1:
        before_think = text[:think_index].strip()
        if before_think:
            return before_think
    return text

def extract_sql(raw: str):
    """Extract one SELECT/WITH query from the local LLM output."""
    text = strip_qwen_thinking(raw.strip())
    text = re.sub(r"^```(?:sql|postgresql)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)

    match = re.search(r"\b(select|with)\b", text, flags=re.IGNORECASE)
    if not match:
        return None

    sql = text[match.start():].strip()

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

    semicolon_index = sql.find(";")
    if semicolon_index != -1:
        sql = sql[:semicolon_index + 1].strip()
    else:
        sql = sql.strip() + ";"

    try:
        validate_select_only(sql)
    except ValueError:
        return None

    return sql

def run_on_ilab(sql: str, username: str, password: str):
    """Run the generated SQL through the ilab stub script over SSH."""
    client = paramiko.SSHClient()
    client.load_system_host_keys()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(
            ILAB_HOST,
            username=username,
            password=password,
            timeout=30,
            banner_timeout=30,
            auth_timeout=30,
            look_for_keys=True,
            allow_agent=True,
        )

        # Run the ilab stub exactly like the working terminal version:
        #   python3 ~/Data_MGMT/ilab_script.py "SELECT ...;"
        # shlex.quote protects spaces, quotes, and newlines in the generated SQL.
        command = f"python3 {ILAB_SCRIPT} {shlex.quote(sql)}"
        _, stdout, stderr = client.exec_command(command, get_pty=False)

        out = stdout.read().decode("utf-8", errors="replace")
        err = stderr.read().decode("utf-8", errors="replace")
        return out, err
    finally:
        client.close()
# ── LOGIN PAGE ────────────────────────────────────────────────────────────────
if not st.session_state.logged_in:
    st.markdown("## 🏦 HMDA Query Tool")
    st.markdown("sign in with your ilab credentials")

    netid = st.text_input("iLab NetID", key="login_netid")
    pw    = st.text_input("iLab Password", type="password", key="login_pw")

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Sign In →", use_container_width=True):
        if not pw.strip():
            st.error("Please enter your password.")
        else:
            st.session_state.username  = netid
            st.session_state.password  = pw
            st.session_state.logged_in = True
            st.rerun()


# ── MAIN PAGE ─────────────────────────────────────────────────────────────────
else:
    # Header
    col_title, col_user = st.columns([5, 1])
    with col_title:
        st.markdown(
            '<div class="hero">'
            '<div class="hero-title">HMDA <span>Query</span> Tool</div>'
            '<div class="hero-sub">// natural language → sql → results</div>'
            '</div>',
            unsafe_allow_html=True
        )
    with col_user:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown(
            f'<div class="badge">signed in as <span>{st.session_state.username}</span></div>',
            unsafe_allow_html=True
        )
        if st.button("Sign Out"):
            st.session_state.logged_in = False
            st.session_state.password  = ""
            st.rerun()

    # Question input
    st.markdown('<div class="label">Ask a Question</div>', unsafe_allow_html=True)
    question = st.text_area(
        "question",
        placeholder="e.g. What is the most common loan denial reason?",
        height=100,
        label_visibility="collapsed"
    )

    run_btn = st.button("Run Query →", use_container_width=True)

    if run_btn:
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            with st.spinner("Asking LLM..."):
                llm     = load_llm()
                prompt  = build_prompt(question)
                raw     = llm(
                    prompt,
                    max_tokens=LLM_MAX_TOKENS,
                    temperature=0.0,
                    top_p=0.9,
                    stop=["\n\nQ:", "\nQ:", "\n\nQuestion:", "\n\nUser question:", "\nA:", "\n<think>", "<think>", "</s>"],
                )["choices"][0]["text"]
                sql     = extract_sql(raw)

            if not sql:
                st.error("Could not extract a SQL query. Try rephrasing.")
            else:
                with st.spinner("Running on ilab..."):
                    output, error = run_on_ilab(sql, st.session_state.username, st.session_state.password)

                st.session_state.history.insert(0, {
                    "question": question,
                    "raw_llm":  raw.strip(),
                    "sql":      sql,
                    "output":   output,
                    "error":    error
                })
                st.rerun()

    # Results
    if st.session_state.history:
        st.markdown("---")
        for i, entry in enumerate(st.session_state.history):
            is_latest = (i == 0)

            # Question display
            st.markdown('<div class="label">Question</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="q-display">{entry["question"]}</div>', unsafe_allow_html=True)

            left, right = st.columns(2, gap="large")

            with left:
                st.markdown('<div class="label">Generated SQL</div>', unsafe_allow_html=True)
                st.code(entry["sql"], language="sql")

                with st.expander("🤖 Raw LLM Output"):
                    st.text(entry["raw_llm"])

            with right:
                st.markdown('<div class="label">Results</div>', unsafe_allow_html=True)
                err = entry["error"]
                if err and "UserWarning" not in err and "Warning" not in err:
                    st.error(err)
                else:
                    st.code(entry["output"] or "No results returned.")

            if i < len(st.session_state.history) - 1:
                st.markdown("---")
