import os, sys, contextlib 
with open(os.devnull, 'w') as f, contextlib.redirect_stdout(f):
    from speech import speech

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

import cv2
import base64
from config import *

client = speech.OpenAIAPI(llm_api_key, llm_base_url)
img = cv2.imread('./resources/pictures/monet_lilypond.png')

response = client.vllm('이 그림의 화가와 작품명을 알려줘.', img, prompt='', model='gpt-4o-mini')
print(response)

# OpenAI의 소형 멀티 모달 모델 
# model='gpt-4o-mini' (가장 저렴한 텍스트와 이미지를 입력받아 텍스트 리턴)
# gpt-6-luna ($0.10/ $0.50) 입력/출력 1M당 토큰 가격
# gpt-6.1-terra ($1.00/ $5.00)

