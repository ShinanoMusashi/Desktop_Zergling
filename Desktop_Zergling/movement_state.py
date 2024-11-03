import time
import random
import math


class MovementState:
    def __init__(self, screen_width, screen_height, margin=100):
        self.reset_follow_state()

        # 屏幕边缘
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.margin = margin

        # 目标位置
        self.current_target = None
        self.target_change_timer = time.time()
        self.min_target_duration = 2.0
        self.distance_threshold = 50
        self.generate_new_target()

    def reset_follow_state(self):
        """重制跟随状态"""
        self.start_time = time.time()
        self.follow_duration = 5.0
        self.is_following_mouse = True

    def update(self):
        current_time = time.time()
        if self.is_following_mouse and (current_time - self.start_time) > self.follow_duration:
            self.is_following_mouse = False

    def generate_new_target(self):
        self.current_target = (
            random.uniform(self.margin, self.screen_width - self.margin),
            random.uniform(self.margin, self.screen_height - self.margin)
        )
        self.target_change_timer = time.time()

    def should_update_target(self, current_x, current_y):
        if self.current_target is None:
            return True

        dx = current_x - self.current_target[0]
        dy = current_y - self.current_target[1]
        distance = math.hypot(dx, dy)

        time_since_last_target = time.time() - self.target_change_timer
        return (time_since_last_target > self.min_target_duration and
                distance < self.distance_threshold)