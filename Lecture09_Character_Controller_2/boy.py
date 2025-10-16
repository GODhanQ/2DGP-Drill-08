from pico2d import load_image, get_time
from sdl2 import SDL_KEYDOWN, SDLK_SPACE, SDLK_RIGHT, SDL_KEYUP, SDLK_LEFT, SDLK_a

from state_machine import StateMachine

# 이벤트 체크 함수
def space_down(e): # e가 space 눌림을 체크해 bool로 변환
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_SPACE
def time_out(e): # e가 시간 초과를 체크해 bool로 변환
    return e[0] == 'TIME_OUT'
def right_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_RIGHT
def left_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_LEFT
def right_up(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYUP and e[1].key == SDLK_RIGHT
def left_up(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYUP and e[1].key == SDLK_LEFT
def Akey_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_a
def Akey_up(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYUP and e[1].key == SDLK_a

class AutoRun:
    def __init__(self, boy):
        self.boy = boy

    def enter(self, e):
        self.scale_factor = 100
        self.speed_factor = 5
        self.start_time = get_time()
        if self.boy.dir == 0:
            if self.boy.face_dir == 1:
                self.boy.dir = 1
            elif self.boy.face_dir == -1:
                self.boy.dir = 0

    def exit(self, e):
        self.scale_factor = 100
        self.speed_factor = 5
        self.boy.y = 90
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        self.boy.x += self.boy.dir * self.speed_factor
        self.scale_factor += 1
        self.scale_factor += 1

        if get_time() - self.start_time > 5.0:
            self.boy.state_machine.handle_state_event(('TIME_OUT', None))

        if self.boy.dir == 1: self.boy.face_dir = 1

        self.boy.x += self.boy.dir * self.speed_factor
        self.boy.y += 0.5
        if self.boy.x >= 800:
            self.boy.x = 800
            self.boy.dir = -1
            self.boy.face_dir = -1
        elif self.boy.x <= 0:
            self.boy.x = 0
            self.boy.dir = 1
            self.boy.face_dir = 1

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_draw(self.boy.frame * 100, 100, 100, 100,
                                     self.boy.x, self.boy.y, self.scale_factor, self.scale_factor)
        else: # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 0, 100, 100,
                                     self.boy.x, self.boy.y, self.scale_factor, self.scale_factor)


class Run:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, e):
        if right_down(e) or left_up(e):
            self.boy.dir = self.boy.face_dir = 1
        elif left_down(e) or right_up(e):
            self.boy.dir = self.boy.face_dir = -1
        pass

    def exit(self, e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        self.boy.x += self.boy.dir * 5

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_draw(self.boy.frame * 100, 100, 100, 100, self.boy.x, self.boy.y)
        else: # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 0, 100, 100, self.boy.x, self.boy.y)

class Sleep:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, e):
        self.boy.dir = 0

    def exit(self, e):
        pass

    def do(self):
        # self.boy.frame = (self.boy.frame + 1) % 8
        pass

    def draw(self):
        if self.boy.face_dir == 1:
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 300, 100, 100, 3.141592 / 2, '', self.boy.x - 25,
                                               self.boy.y - 25, 100, 100)
        else:
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 200, 100, 100, -3.141592 / 2, '', self.boy.x + 25,
                                               self.boy.y - 25, 100, 100)

class Idle:

    def __init__(self, boy):
        self.boy = boy

    def enter(self, e):
        if self.boy.dir == 1: self.boy.dir = 1
        elif self.boy.dir == -1: self.boy.dir = -1
        elif self.boy.dir == 0: self.boy.dir = 1
        self.boy.wait_time = get_time()

    def exit(self, e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        if get_time() - self.boy.wait_time > 2.0:
            self.boy.state_machine.handle_state_event(('TIME_OUT', None))

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_draw(self.boy.frame * 100, 300, 100, 100, self.boy.x, self.boy.y)
        else: # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 200, 100, 100, self.boy.x, self.boy.y)

class Boy:
    def __init__(self):
        self.x, self.y = 400, 90
        self.frame = 0
        self.face_dir = 1
        self.dir = 0
        self.image = load_image('animation_sheet.png')

        self.IDLE = Idle(self)
        self.SLEEP = Sleep(self)
        self.RUN = Run(self)
        self.AUTORUN = AutoRun(self)
        self.state_machine = StateMachine(
            self.IDLE,
            {
                self.SLEEP : {space_down : self.IDLE,
                              right_down : self.RUN, left_down : self.RUN,
                              right_up : self.RUN, left_up : self.RUN,
                              Akey_down : self.AUTORUN},
                self.IDLE : {time_out : self.SLEEP,
                             right_down : self.RUN, left_down : self.RUN,
                             right_up : self.RUN, left_up : self.RUN,
                             Akey_down : self.AUTORUN},
                self.RUN : {right_down : self.IDLE, left_down : self.IDLE,
                            right_up : self.IDLE, left_up : self.IDLE,
                            },
                self.AUTORUN : {time_out : self.IDLE,
                                right_down: self.RUN, left_down: self.RUN,
                                right_up: self.RUN, left_up: self.RUN,}
            }
        )

    def update(self):
        self.state_machine.update()


    def draw(self):
        self.state_machine.draw()

    def handle_event(self, event):
        # 내, 외부 이벤트를 처리하도록 가공 후 전달
        self.state_machine.handle_state_event(('INPUT', event))
