README


Project Features: 

	We have a database_llm.py file which takes in an ilab (eg. ilab2.cs.rutgers.edu) to run, then asks for netid, password. intakes user requests (English database question / exit command), and then generates a sql command using Qwen3.5-4b-k(?).gguf (I used one of the newer qwens - 4B params, not sure which specific level of compression it was) --- generation takes 1-2 minutes depending on query complexity. This sql command is piped to the ilab where it's ran and then piped back to the user's local machine. The local output (llm sql) and ilab output (ilab sql table) are then both printed (whole process takes ~2 min). Both database_llm.py and ilab_script.py can be run locally as well (with the ilab_script.py taking in sql queries when called / not when it's already running, from cmd).

As a final note, Sriman and Harshit made a front end so we have that as well (app.py). 

Model Name: Qwen3.5-4B-Q4_K_M.gguf

How to run: 
	
	1. Change the default path in database_llm.py and ilab_script.py from my paths to whatever folders you have the projects/files in 

	database_llm.py:
		navigate to project folder / change model file to whatever you have ->

		python database_llm.py --model "qwen.gguf" --prompt Prompt_template.txt --execute-remote --ssh-host butter.cs.rutgers.edu  (can change ilab as needed)

		run desired text query / exit

		for local running do:
		python database_llm.py --model "qwen.gguf" --prompt Prompt_template.txt
	

	ilab_script.py (for local only use):
		python3 ~/user_path/ilab_script.py "SELECT COUNT(*) FROM Application;"
	2.
	
	front end (app.py):
		 (Once you have part 1 configured), update the following:
			MODEL_PATH      = "qwen.gguf"
			PROMPT_PATH     = "Prompt_template.txt"
			ILAB_HOST       = "butter.cs.rutgers.edu"
			ILAB_SCRIPT     = "~/Data_MGMT/ilab_script.py"

		 Then run:
		
		 pip install streamlit
		 python -m streamlit run app.py
			
		open the local or network host to see / interact with the website. 

To reconstitute my database from project 3 (if you need to):
	run main.sql (change .csv file path inside the sql to local csv location), then p3_final.sql (I think you need to change path as well). Main imports the large csv, p3_final.sql normalized the csv into BCNF 3rd form, takes like half an hour. 


Interesting / challenging things: 

Some of the things I found interesting or challenging were choosing a model for my local llm. While this is just essentially window shopping, it took me some time to orient myself as far figuring out where the paramter sizes are listed on huggingface, comparing inter-model performance metrics, as well as the naming convention for model compression levels. I, at first unkowingly downloaded the wrong Qwen model, which had something like 14B parameters, without realizing (until it took 5 minutes for single, very well thought through query). 

Another challenge was figuring out how to port the hmda database from my local server to the ilab, as I did not end up figuring out how to do that with the previous assignment (although it's not that hard). Took a little bit of tinkering (with cmd inputs) to figure out how to access the ilab postgres server, as well as the various schema/sub-servers within. Each user has a database with the same name as their username (their netid), so I was slightly confused at first.


Do we have the front end: yes

Members (Group 19):
Sriman
Harshit
Nikhil
Dennis

Who did what:
	I made the code for the raw query generation and processing (both scripts, local llm/ilab py). Sriman and Harshit worked together to create the front end as well as connecting it to my existing code (the ilab input needed adjusting). Nikhil ran everything on his machine and made sure it all worked for confirmation, and helped resolve some final bugs. 

Transcripts of all chats from LLMs
https://claude.ai/share/54d193fe-b75a-4e75-a0a5-fffd19585643
https://chatgpt.com/share/69f94159-e748-83ea-93fd-6fe85b6e1588
https://chatgpt.com/share/69f9416b-3c3c-83ea-af2f-2804e428fa54
https://chatgpt.com/share/69f9417b-1ad4-83ea-bc93-992c3f0c12a7
https://chatgpt.com/share/69f94187-c440-83ea-a2ee-ad94c74b2759