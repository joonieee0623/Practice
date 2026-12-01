import os, sys, contextlib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from config import *
#www.hiwonder.com 배너없애기
with open(os.devnull, 'w') as f, contextlib.redirect_stdout(f):
    from speech import speech

client = speech.OpenAIAPI(llm_api_key, llm_base_url)

messages = [{'role':'user', "content":'내 이름은 최주원이야'}]
answer1 = client.llm_multi_turn(messages, model='gpt-4o-mini')
print(answer1)

messages.append({'role':'assistant', 'content': answer1})
messages.append({'role':'user', 'content':'내 이름이 뭐라고 했지?'})
answer2 = client.llm_multi_turn(messages, model='gpt-4o-mini')
print(answer2)