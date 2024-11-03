import math
import os
import objc
import random
import time
from Cocoa import (
    NSWindow, NSWindowStyleMaskBorderless, NSBackingStoreBuffered, NSMakeRect,
    NSColor, NSFloatingWindowLevel, NSApp, NSImageView, NSImage,
    NSTimer, NSScreen, NSEvent, NSLeftMouseDown, NSEventMaskLeftMouseDown,
)
from window_manager import create_window
from character import Character
from movement_state import MovementState
from Foundation import NSObject
import Quartz.CoreGraphics as CG


class AppDelegate(NSObject):
    def applicationDidFinishLaunching_(self, notification):
        self._setup_screen_dimensions()
        self._initialize_characters()
        self._setup_timer()
        self._setup_movement_state()
        self._setup_click_monitor()
        NSApp.setActivationPolicy_(1)
        print("程序启动")

    def _setup_screen_dimensions(self):
        screenRect = NSScreen.mainScreen().frame()
        self.screenWidth = screenRect.size.width
        self.screenHeight = screenRect.size.height
        self.windowWidth = 90
        self.windowHeight = 90
        self.x = self.screenWidth / 2
        self.y = self.screenHeight / 2

    def _setup_movement_state(self):
        self.movement_state = MovementState(self.screenWidth, self.screenHeight)
        self.min_mouse_distance = 20.0
        self.click_detection_radius = 45
        print("基础移动")  # √

    def _setup_click_monitor(self):
        # 检测点击
        self.click_monitor = NSEvent.addGlobalMonitorForEventsMatchingMask_handler_(
            NSEventMaskLeftMouseDown,
            self.handle_mouse_click
        )
        print("检测点击")  # √

    def handle_mouse_click(self, event):
        print("鼠标点击！")  # X

        # 点击位置
        mouse_location = NSEvent.mouseLocation()

        # 狗的中心
        zergling_center_x = self.x + self.windowWidth / 2
        zergling_center_y = self.y + self.windowHeight / 2

        # 鼠标与狗中心的距离，本质上和刚刚的向量差一个样子
        distance = math.hypot(
            mouse_location.x - zergling_center_x,
            mouse_location.y - zergling_center_y
        )

        print(f"点击位置: ({mouse_location.x}, {mouse_location.y})")  # X
        print(f"狗的中心: ({zergling_center_x}, {zergling_center_y})")  # X
        print(f"鼠标距离: {distance}")  # X
        print(f"检测范围: {self.click_detection_radius}")  # X

        # 跟随
        if distance <= self.click_detection_radius:
            print("跟随成功")  # X
            self.movement_state.reset_follow_state()


    def _initialize_characters(self):
        # 狗
        self.zergling = Character(
            window=create_window(self.x, self.y, self.windowWidth, self.windowHeight),
            image_paths=self._get_zergling_images(),
            initial_direction='right'
        )

        # # Initialize Marine
        # self.marine = Character(
        #     window=create_window(self.x, self.y - 50, self.windowWidth, self.windowHeight),
        #     image_paths=self._get_marine_images(),
        #     initial_direction='right'
        # )

        self.fixed_distance = 100
        self.zergling_velocity_x = 0
        self.zergling_velocity_y = 0

    def _setup_timer(self):
        self.timer = NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
            0.01, self, 'movePet:', None, True
        )

    def _get_zergling_images(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        return {
            'right': os.path.join(script_dir, "Image_Zergling_Chase", "zergling_run_small_right.gif"),
            'left': os.path.join(script_dir, "Image_Zergling_Chase", "zergling_run_small.gif")
        }

    # def _get_marine_images(self):
    #     script_dir = os.path.dirname(os.path.abspath(__file__))
    #     return {
    #         'left': os.path.join(script_dir, "Image_Zergling_Chase", "marine_left_small.gif"),
    #         'right': os.path.join(script_dir, "Image_Zergling_Chase", "marine_small.gif")
    #     }

    def movePet_(self, timer):
        self.movement_state.update()

        if self.movement_state.is_following_mouse:
            self._update_zergling_position_follow_mouse()
        else:
            self._update_zergling_position_target_based()

        # self._update_marine_position()

    def _update_zergling_position_follow_mouse(self):
        mouse_location = NSEvent.mouseLocation()
        mouse_x = mouse_location.x - 50
        mouse_y = mouse_location.y - 50

        zergling_direction_x = mouse_x - self.x
        zergling_direction_y = mouse_y - self.y
        zergling_distance = math.hypot(zergling_direction_x, zergling_direction_y)

        # 防止出现狗粘在鼠标上
        if zergling_distance < self.min_mouse_distance:
            # 如果太近了就挪一点
            if zergling_distance > 0:
                scale = (self.min_mouse_distance - zergling_distance) / zergling_distance
                zergling_direction_x *= -scale
                zergling_direction_y *= -scale
            else:
                angle = random.uniform(0, 2 * math.pi)
                zergling_direction_x = math.cos(angle) * self.min_mouse_distance
                zergling_direction_y = math.sin(angle) * self.min_mouse_distance

        self._calculate_zergling_movement(zergling_direction_x, zergling_direction_y, zergling_distance)
        self._apply_zergling_movement()

    def _update_zergling_position_target_based(self):
        if self.movement_state.should_update_target(self.x, self.y):
            self.movement_state.generate_new_target()

        target_x, target_y = self.movement_state.current_target

        direction_x = target_x - self.x
        direction_y = target_y - self.y
        distance = math.hypot(direction_x, direction_y)

        if distance > 0:
            # 加入一点随机性
            wobble_amount = 0.2
            direction_x += random.uniform(-wobble_amount, wobble_amount)
            direction_y += random.uniform(-wobble_amount, wobble_amount)

            # 速度变化量（根据距离所定）
            speed_scale = min(distance / 200.0, 1.0)

            self._calculate_zergling_movement(
                direction_x,
                direction_y,
                distance,
                speed_modifier=speed_scale
            )
            self._apply_zergling_movement()

    def _calculate_zergling_movement(self, direction_x, direction_y, distance, speed_modifier=1.0):
        if distance > 0:
            direction_x /= distance
            direction_y /= distance

        acceleration = 0.4 * speed_modifier

        target_velocity_x = direction_x * 5.0 * speed_modifier
        target_velocity_y = direction_y * 5.0 * speed_modifier

        self.zergling_velocity_x += (target_velocity_x - self.zergling_velocity_x) * acceleration
        self.zergling_velocity_y += (target_velocity_y - self.zergling_velocity_y) * acceleration

        damping_factor = 0.98
        self.zergling_velocity_x *= damping_factor
        self.zergling_velocity_y *= damping_factor

    def _apply_zergling_movement(self):
        jitter = 0.05
        self.zergling_velocity_x += random.uniform(-jitter, jitter)
        self.zergling_velocity_y += random.uniform(-jitter, jitter)

        max_velocity = 10.0
        velocity_magnitude = math.hypot(self.zergling_velocity_x, self.zergling_velocity_y)
        if velocity_magnitude > max_velocity:
            scale = max_velocity / velocity_magnitude
            self.zergling_velocity_x *= scale
            self.zergling_velocity_y *= scale

        self.x += self.zergling_velocity_x
        self.y += self.zergling_velocity_y

        self.x = max(0, min(self.x, self.screenWidth - self.windowWidth))
        self.y = max(0, min(self.y, self.screenHeight - self.windowHeight))

        self.zergling.window.setFrameOrigin_((self.x, self.y))

        if math.hypot(self.zergling_velocity_x, self.zergling_velocity_y) > 1:
            self.zergling.update_direction(self.zergling_velocity_x, self.zergling_velocity_y)


    # def _update_marine_position(self):
    #     direction_marine_x = self.x - self.marine.x
    #     direction_marine_y = self.y - self.marine.y
    #     distance_marine = math.hypot(direction_marine_x, direction_marine_y)
    #
    #     if distance_marine != 0:
    #         self._calculate_marine_movement(direction_marine_x, direction_marine_y, distance_marine)
    #         self._apply_marine_movement()
    #
    # def _calculate_marine_movement(self, direction_x, direction_y, distance):
    #     if distance != self.fixed_distance:
    #         direction_x /= distance
    #         direction_y /= distance
    #
    #         target_x = self.x - direction_x * self.fixed_distance
    #         target_y = self.y - direction_y * self.fixed_distance
    #
    #         move_speed = 0.1
    #         self.marine.x += (target_x - self.marine.x) * move_speed
    #         self.marine.y += (target_y - self.marine.y) * move_speed
    #
    #         self.marine.x = max(0, min(self.marine.x, self.screenWidth - self.windowWidth))
    #         self.marine.y = max(0, min(self.marine.y, self.screenHeight - self.windowHeight))
    #
    # def _apply_marine_movement(self):
    #     self.marine.window.setFrameOrigin_((self.marine.x, self.marine.y))
    #     self.marine.update_direction(self.marine.x - self.x, self.marine.y - self.y)

    def applicationWillTerminate_(self, notification):
        if hasattr(self, 'click_monitor'):
            NSEvent.removeMonitor_(self.click_monitor)
        print("Application terminating, monitor removed")
