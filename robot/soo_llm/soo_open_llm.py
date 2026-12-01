import os, sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from config import *
from speech import speech

client = speech.OpenAIAPI(llm_api_key, llm_base_url)
print(client.llm('What is your name?', prompt='', model='gpt-4o-mini'))