import os
import sys
import wave
import tempfile
import numpy as np
import sounddevice as sd
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# ----------------------------------------------------------------------
# 검증된 기본값 (robot00 / WonderEcho Pro / 조용한 실내 기준)
# ----------------------------------------------------------------------
DEFAULT_LANGUAGE = 'ko'      # 한국어
DEFAULT_MODEL = 'gpt-transcribe'  # ‘whisper-1’ OR ‘gpt-transcribe’ (최신모델)
DEFAULT_THRESHOLD = 0.003    # 실측 확정값 (0.02는 이 마이크에 너무 높음)
DEFAULT_SILENCE = 3.0        # 무음 0.0초면 발화 종료로 판단
DEFAULT_MAX_DURATION = 10.0  # 최대 녹음 시간(안전장치)
DEFAULT_MIN_DURATION = 0.5   # 이보다 짧으면 무시


class SooASR:

    def __init__(self,
                 language=DEFAULT_LANGUAGE,
                 model=DEFAULT_MODEL,
                 rate=16000,                       # Whisper 권장
                 channel=1,
                 device=None,                      # None = 시스템 기본(.asoundrc)
                 threshold=DEFAULT_THRESHOLD,
                 silence_duration=DEFAULT_SILENCE,
                 max_duration=DEFAULT_MAX_DURATION,
                 min_duration=DEFAULT_MIN_DURATION,
                 log=None):
        self.language = language
        self.model = model
        self.rate = rate
        self.channel = channel
        self.device = device
        self.threshold = threshold
        self.silence_duration = silence_duration
        self.max_duration = max_duration
        self.min_duration = min_duration
        self.log = log

        self.client = OpenAI(
            api_key=os.getenv('OPENAI_API_KEY'),
            base_url=os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        )

    # ------------------------------------------------------------------
    def _info(self, msg):
        if self.log:
            self.log.info(msg)
        else:
            print(msg)

    # ------------------------------------------------------------------
    def record_fixed(self, duration=5.0):
        # 고정 시간 녹음
        self._info('[SooASR] recording %ss ...' % duration)
        audio = sd.rec(int(duration * self.rate),
                       samplerate=self.rate,
                       channels=self.channel,
                       dtype='int16',
                       device=self.device)
        sd.wait()
        return audio

    # ------------------------------------------------------------------
    def record_vad(self):
        # 무음 감지 녹음 (말이 끝나면 자동 종료)
        block = int(self.rate * 0.1)                    # 0.1초 단위 검사
        silence_blocks = int(self.silence_duration / 0.1)
        max_blocks = int(self.max_duration / 0.1)

        frames = []
        silent_count = 0
        started = False

        self._info('[SooASR] listening ... (speak now)')
        with sd.InputStream(samplerate=self.rate,
                            channels=self.channel,
                            dtype='int16',
                            blocksize=block,
                            device=self.device) as stream:
            for _ in range(max_blocks):
                data, _overflow = stream.read(block)
                frames.append(data)

                level = np.abs(data.astype(np.float32) / 32768.0).mean()

                if level > self.threshold:
                    started = True
                    silent_count = 0
                elif started:
                    silent_count += 1
                    if silent_count >= silence_blocks:
                        break

        if not started:
            return None
        return np.concatenate(frames, axis=0)

    # ------------------------------------------------------------------
    def _save_wav(self, audio, path):
        with wave.open(path, 'wb') as wf:
            wf.setnchannels(self.channel)
            wf.setsampwidth(2)                          # int16 = 2byte
            wf.setframerate(self.rate)
            wf.writeframes(audio.tobytes())

    # ------------------------------------------------------------------
    def asr(self, duration=None, save_path=None, model=None, language=None):
        # duration : None이면 VAD 모드, 숫자면 고정 녹음
        # save_path: 지정시 녹음 wav 보관
        # 반환      : 인식 텍스트(str) / 실패시 ''
        model = model or self.model
        language = language if language is not None else self.language

        # 1) 녹음
        try:
            audio = self.record_fixed(duration) if duration else self.record_vad()
        except Exception as e:
            self._info('[SooASR] record error: %s' % e)
            return ''

        if audio is None or len(audio) < self.rate * self.min_duration:
            self._info('[SooASR] no speech detected')
            return ''

        # 2) wav 저장
        if save_path:
            path = save_path
        else:
            tmp = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            path = tmp.name
            tmp.close()
        self._save_wav(audio, path)

        # 3) Whisper REST 전송
        try:
            with open(path, 'rb') as f:
                kwargs = {'model': model, 'file': f}
                if language:
                    kwargs['language'] = language
                result = self.client.audio.transcriptions.create(**kwargs)
            text = (result.text or '').strip()
            self._info('[SooASR] result: %s' % text)
            return text
        except Exception as e:
            self._info('[SooASR] api error: %s' % e)
            return ''
        finally:
            if not save_path and os.path.exists(path):
                os.remove(path)

    # ------------------------------------------------------------------
    def update_session(self, **kwargs):
        # speech.RealTimeOpenAIASR 호환용 (기존 호출부 무수정 지원)
        #
        # 주의) language / threshold / silence_duration_ms 는 의도적으로 무시함
        #   - language : 제조사 코드가 'en'을 넘겨 한국어 설정을 덮어쓰는 것 방지
        #   - threshold: 제조사(Realtime VAD)와 볼륨 스케일 기준이 달라 값 충돌
        #                (제조사 0.2 <-> 본 모듈 0.003)
        #   - 변경이 필요하면 생성자 인자로 지정할 것
        if 'model' in kwargs:
            self.model = kwargs['model']
        return self


# ----------------------------------------------------------------------
# 볼륨 측정 도구 : 교실 환경에서 threshold 재튜닝시 사용
#   python3 soo_asr.py --level
# ----------------------------------------------------------------------
def check_level(seconds=5, rate=16000, device=None):
    print('=== 볼륨 측정 (%s초) ===' % seconds)
    print('보통 목소리로 말해보세요. 조용할 때 값도 함께 확인하세요.')
    levels = []
    with sd.InputStream(samplerate=rate, channels=1,
                        dtype='int16', device=device) as s:
        for i in range(int(seconds * 10)):
            d, _ = s.read(int(rate * 0.1))
            lv = np.abs(d.astype(np.float32) / 32768.0).mean()
            levels.append(lv)
            print('%.4f' % lv, end=' ', flush=True)
            if i % 10 == 9:
                print()
    print()
    print('---------------------------------------')
    print('최대: %.4f   최소: %.4f   평균: %.4f'
          % (max(levels), min(levels), sum(levels) / len(levels)))
    print('권장 threshold: %.4f  (최소와 최대 사이)'
          % ((max(levels) + min(levels)) / 4))
    print('현재 기본값: %.4f' % DEFAULT_THRESHOLD)


# ----------------------------------------------------------------------
if __name__ == '__main__':
    if '--level' in sys.argv:
        check_level()
    else:
        asr = SooASR()
        print('=== 1) VAD 모드 (말하고 1초 쉬면 종료) ===')
        print('->', asr.asr())
        print()
        print('=== 2) 고정 5초 모드 ===')
        print('->', asr.asr(duration=5))