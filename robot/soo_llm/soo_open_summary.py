import os
import sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from config import *
#from speech import speech
import os, sys, contextlib  #www.hiwonder.com 배너없애기
with open(os.devnull, 'w') as f, contextlib.redirect_stdout(f):
    from speech import speech

client = speech.OpenAIAPI(llm_api_key, llm_base_url)
#print(client.llm('Artificial intelligence (AI) is a branch of computer science that aims to create systems that can simulate human intelligent behavior. The application range of AI is very wide, including natural language processing, image recognition, machine learning, autonomous driving, and intelligent recommendation systems. In recent years, the rise of deep learning has greatly promoted the development of artificial intelligence. Deep learning is a type of machine learning that processes and analyzes data by simulating the working method of neurons in the human brain. Using large amounts of data, deep learning models can recognize patterns, classify, and perform excellent performance in complex tasks. Although artificial intelligence has made significant progress in many fields, it still faces some challenges. For example, how to ensure the transparency and fairness of decision-making in AI systems, and how to deal with the impact of AI on the job market are urgent issues to be solved. With the continuous advancement of technology, the potential of artificial intelligence will continue to be tapped, bringing more innovation and changes to society. However, ensuring the safety and controllability of AI will be the key to future development. Please summarize the above content within 100 characters.', prompt='', model='gpt-4o-mini'))
print(client.llm('AI 시대에 청년들이 키워야 할 능력은 좋은 질문을 던지고 답의 타당성을 스스로 판단하는 힘이다. 이를 위해 전공의 기초를 익히고, AI가 내놓은 답을 자료와 대조하거나 직접 실험해 확인하는 습관을 들여야 한다. 가령 팀 과제에서 AI로 설문 결과를 요약했다면, 그 요약에서 소수의 의견이 빠지지는 않았는지 원문을 살펴볼 수 있다. 또 서로 다른 해석을 내놓은 동료의 말을 듣고, 더 나은 근거가 있을 때 자기 생각을 고치는 태도도 중요하다. 이런 경험이 쌓이면 새로운 도구가 등장해도 자신의 판단으로 활용하고 그 결과에 책임질 수 있다. 위 문장을 30자 내외로 요약해줘', prompt='', model='gpt-4o-mini'))