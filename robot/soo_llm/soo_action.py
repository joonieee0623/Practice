import time

def forward():
    print('▶ forward (앞으로 한 칸)'); time.sleep(0.5)

def back():
    print('▶ back (뒤로 한 칸)'); time.sleep(0.5)

def turn_left():
    print('▶ turn_left (왼쪽 턴)'); time.sleep(0.5)

def turn_right():
    print('▶ turn_right (오른쪽 턴)'); time.sleep(0.5)

def track(color):
    print('track', color)