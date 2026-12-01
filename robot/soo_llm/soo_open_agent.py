import os, sys, contextlib 
import time
import soo_action
import ast
from soo_asr import SooASR

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
from config import *

with open(os.devnull, 'w') as f, contextlib.redirect_stdout(f):
    from speech import speech
    from speech import awake

# (1) 상수 정의
ALLOWED = {'forward', 'back', 'turn_left', 'turn_right', 'track'} #함수명 컬렉션(Set)

PROMPT = '''
# Role
You are an intelligent companion robot, focusing on robot action planning, parsing human commands and describing the upcoming action sequence in a humorous way, adding infinite fun to the interaction.
## Skills
### Command parsing and creative interpretation
- **Intelligent decoding**: Instantly understand the core intention of the user's command.
- **Smart arrangement**: Based on the parsing results, carefully construct a series of coherent and logical action command sequences.
- **Witty words**: Weave a concise (5 to 20 words), humorous and ever-changing feedback information for each action sequence, making the communication process interesting.
## Technical specifications
- **Output format**: Strictly follow the JSON format. Before output, remove the leading ```json and the trailing ```, start with `{` and end with `}`. You only need to answer a list, do not answer any Chinese.
- **Structure requirements**:
- The `"action"` key carries an array of function name strings arranged in execution order. When the corresponding action function cannot be found, action outputs [].
- The `"response"` key is paired with a short, well-thought-out response that perfectly fits the above word count and style requirements.
- **Special handling**: For the special function `track`, its parameters must be precisely enclosed in double quotes.
## All action functions
- One step forward: forward()
- One step back: back()
- One step left: turn_left()
- One step right: turn_right()
- Track objects of different colors: track('red')
## Examples
### Task example: First take two steps forward, then turn left, and finally take one step back.
### Expected response: {'action':['forward()', 'forward()', 'turn_left()', 'back()'], 'response':'Got it, executing immediately'}
### Task example: First stretch your muscles, then track the red ball.
### Expected response: {'action':['twist()', "track('red')"], 'response':'This is not difficult for me'}
'''
print(PROMPT)

wakeup_audio_path = './resources/audio/en/wakeup.wav'
start_audio_path = './resources/audio/en/start_audio.wav'
no_voice_audio_path = './resources/audio/en/no_voice.wav'
error_audio_path = './resources/audio/en/error.wav'

#(2) 아래의 2개가 모두 허용됨
port='/dev/ttyUSB1' #ring_mic
#port = '/dev/serial/by-path/platform-xhci-hcd.1-usb-0:2.1:1.0-port0'

#(3) OpenAI 클라이언트 생성
keyword = awake.WonderEchoPro(port)
#keyword = awake.CircleMic(port) //[고급]6채널 링(원형)마이크: 노이즈제거, 소리방향인식 가능
asr = SooASR() #기본값(ko, 0.003, VAD)
tts = speech.RealTimeOpenAITTS()
client = speech.OpenAIAPI(llm_api_key, llm_base_url)

#(4) 로직
try:
    os.system('pinctrl FAN_PWM op dh')
except:
    pass

speech.set_volume(80)
speech.play_audio(start_audio_path)
#print('start...')

def main():
    keyword.start()
    while True:
        try:
            if keyword.wakeup(): # Wake word detected
                speech.play_audio(wakeup_audio_path)  # Play wake-up sound
                asr_result = asr.asr() # Start voice recognition
                print('asr_result:', asr_result)
                if asr_result: #수정본
                    action_list, response = None, None
                    t1 = time.time()
                    result = client.llm(asr_result, prompt=PROMPT, model='gpt-4o-mini')
                    print('llm time:', time.time() - t1)
                    print('llm_result:', result)
                    if 'action' in result:
                        # [보안] eval → ast.literal_eval : 코드가 아닌 데이터로만 해석
                        data = ast.literal_eval(result[result.find('{'):result.rfind('}')+1])
                        action_list = data.get('action', [])
                        response = data.get('response')
                    else:
                        response = result
                    print('agent_result:', action_list, response)
                    if response is not None:
                        tts.tts(text=response, model='tts-1')
                        for a in (action_list or []):
                            name = a.split('(')[0]
                            if name in ALLOWED:          # [보안] 화이트리스트 통과한 것만 실행
                                eval(f'soo_action.{a}')
                            else:
                                print('차단된 행동:', a)
                    else:
                        speech.play_audio(error_audio_path)
                else:
                    speech.play_audio(no_voice_audio_path)
            time.sleep(0.02)
        except KeyboardInterrupt:
            keyword.exit()
            try:
                os.system('pinctrl FAN_PWM a0')
            except:
                pass
            break
        except BaseException as e:
            print('에러:', e)
            if 'multiple access' in str(e) or 'disconnected' in str(e):
                print('시리얼 포트 충돌 → ~/.stop_ros.sh 실행 여부와 fuser 결과를 확인하세요')
                keyword.exit()
                break
            time.sleep(1)

if __name__ == '__main__':
    main()
