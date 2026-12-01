#www.hiwonder.com 배너없애기
import os, sys, contextlib, shutil
with open(os.devnull, 'w') as f, contextlib.redirect_stdout(f):
    from speech import speech

#llm_api_key, llm_base_url 찾기
import os, sys, time
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from config import *
from speech import awake
from speech import speech
from soo_asr import SooASR

#(0) wav리소스
wakeup_audio_path = './resources/audio/en/wakeup.wav'
start_audio_path = './resources/audio/en/start_audio.wav'
no_voice_audio_path = './resources/audio/en/no_voice.wav'

#(1) 아래의 2개가 모두 허용됨
port='/dev/ttyUSB1' #ring_mic
#port = '/dev/serial/by-path/platform-xhci-hcd.1-usb-0:2.1:1.0-port0'

#(2) OpenAI 클라이언트 생성
keyword = awake.WonderEchoPro(port)
asr = SooASR() #기본값(ko, 0.003, VAD)
tts = speech.RealTimeOpenAITTS()
client = speech.OpenAIAPI(llm_api_key, llm_base_url)

#(3) 대화
HAS_PINCTRL = shutil.which('pinctrl') is not None
if HAS_PINCTRL:
    os.system('pinctrl FAN_PWM op dh')   # 팬 최대

speech.set_volume(80)
speech.play_audio(start_audio_path)

def main():
    keyword.start()
    print('(1) waiting for wakeword...')   # 추가
    while True:
        try:
            if keyword.wakeup(): # Wake word detected
                print('(2) wakeword detected!')        # 추가
                speech.play_audio(wakeup_audio_path)    # wake-up sound 실행
                asr_result = asr.asr() # voice recognition 시작
                print('asr_result:', asr_result)
                if asr_result:
                    response = client.llm(asr_result, model='gpt-4o-mini')
                    print('llm response:', response)
                    tts.tts(response)
                else:
                    speech.play_audio(no_voice_audio_path)
            time.sleep(0.02)
        except KeyboardInterrupt:
            keyword.exit()
            if HAS_PINCTRL:
                os.system('pinctrl FAN_PWM a0')   # 팬 자동 제어로 복귀
            break
        except BaseException as e:
            print(e)

if __name__ == '__main__':
    main()