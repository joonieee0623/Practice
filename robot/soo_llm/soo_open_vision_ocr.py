import os, sys, contextlib 
with open(os.devnull, 'w') as f, contextlib.redirect_stdout(f):
    from speech import speech

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

import cv2
import base64
from config import *

client = speech.OpenAIAPI(llm_api_key, llm_base_url)
#img = cv2.imread('./resources/pictures/ocr_Suttanipata.png')
img = cv2.imread('./resources/pictures/ocr_hangul.png')

#response = client.vllm('이 이미지 속 텍스트를 인식하세요. 그 외의 질문에는 답하지 마세요.', img, prompt='', model='gpt-4o-mini')
response = client.vllm('이미지 속 텍스트를 인식하세요.', img, prompt='', model='gpt-6-luna') #옛한글

print(response)