import serial

#(1) 내 로봇은 첫 번째·세 번째만 사용
port='/dev/ttyUSB1' #ring_mic
#port = '/dev/serial/by-path/platform-xhci-hcd.1-usb-0:2.1:1.0-port0'

#(2) 웨이크워드 확인
WAKE = bytes.fromhex('aa550300fb') #Hello, Hiwonder
s = serial.Serial(port, 115200, timeout=1) #최대 1초 대기(16byte가 모두 채워지지 않더라도 감지를 마침)
print('Wake word를 말해보세요.. (종료: Ctrl+C)')
while True:
    d = s.read(16) #최대 16byte 읽기
    if WAKE in d:
        print('깨어남!')
