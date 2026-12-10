# STEP 1 - Download the two public datasets into the lakehouse "Files" folder
import requests
import zipfile

# RBA login data: 33 million real login attempts (1.1 GB zip) from Zenodo
r = requests.get("https://zenodo.org/records/6782156/files/rba-dataset.zip?download=1")
open("/tmp/rba-dataset.zip", "wb").write(r.content)
zipfile.ZipFile("/tmp/rba-dataset.zip").extract("rba-dataset.csv", "/lakehouse/default/Files/")

# SPML prompt-injection data: 16,000 chatbot prompts labelled safe or attack (Hugging Face)
r = requests.get("https://huggingface.co/datasets/reshabhs/SPML_Chatbot_Prompt_Injection/resolve/main/spml_prompt_injection.csv")
open("/lakehouse/default/Files/spml.csv", "wb").write(r.content)

print("Both files are in the lakehouse Files folder")
