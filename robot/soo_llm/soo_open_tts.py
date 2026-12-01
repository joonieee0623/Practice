import os, sys, contextlib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from config import *
#www.hiwonder.com 배너없애기
with open(os.devnull, 'w') as f, contextlib.redirect_stdout(f):
    from speech import speech

tts = speech.RealTimeOpenAITTS()
#(1)말하기
tts.tts('안녕하세요, 무엇을 도와드릴까요?', model="gpt-4o-mini-tts", voice="fable", speed=1.0, instructions='Speak like a young, witty, energetic superhero.')

#(2)파일(.wav)저장
#tts.save_audio('SooSSAM, I love you.', model="gpt-4o-mini-tts", voice="onyx", speed=1.0, instructions='Speak in a cheerful and positive tone.', audio_format='wav', save_path="./resources/audio/test_team2_audio.wav")

#GPT옵션1) model=""
# gpt-4o-mini-tts   => instructions(억양, 감정, 말하는 속도, 톤, 속삭임) 가능( 가장최신모델 )
# tts-1             => instructions 불가
# tts-1-hd          => instructions 불가

#GPT옵션2) voice=""
# tts-1, tts-1-hd: alloy, ash, coral, echo, fable, onyx, nova, sage, shimmer (총9개 지원)
# gpt-4o-mini-tts: 위 9가지에 ballad, verse 추가됨