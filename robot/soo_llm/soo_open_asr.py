from soo_asr import SooASR

asr = SooASR()

print('start talking...')

#def asr(self, duration=None, save_path=None, model=None, language=None): 정의된함수확인

#(1) 시도1 (기본)
print(asr.asr()) #VAD 모드 (말 끝나면 자동종료)

#(2) 시도2 (옵션1)
#print(asr.asr(duration=5)) #(1) 5초까지만 인식

#(3) 시도3 (옵션2)
#print(asr.asr(save_path='./resources/audio/asr_audio.wav')) #(2) 인식된 음성 파일 저장
#로봇의스피커에서 플레이 됨 > aplay ~/large_models/resources/audio/asr_audio.wav
