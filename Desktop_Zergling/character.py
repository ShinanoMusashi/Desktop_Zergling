import math
from Cocoa import NSImageView, NSImage


class Character:
    def __init__(self, window, image_paths, initial_direction):
        self.window = window
        self.x = window.frame().origin.x
        self.y = window.frame().origin.y
        self.current_direction = initial_direction

        self.images = {
            direction: NSImage.alloc().initWithContentsOfFile_(path)
            for direction, path in image_paths.items()
        }

        for direction, image in self.images.items():
            if image is None:
                print(f"未检索到图片'{direction}'")

        self.current_image = self.images[initial_direction]

        frame = window.contentView().frame()
        self.image_view = NSImageView.alloc().initWithFrame_(frame)
        self.image_view.setImage_(self.current_image)
        self.image_view.setAnimates_(True)
        window.contentView().addSubview_(self.image_view)

    def update_direction(self, velocity_x, velocity_y):
        angle = math.atan2(velocity_y, velocity_x)
        angle = angle % (2 * math.pi)

        new_direction = 'right' if (0 <= angle < math.pi / 2) or (3 * math.pi / 2 <= angle < 2 * math.pi) else 'left'

        if new_direction != self.current_direction:
            self.current_direction = new_direction
            self.current_image = self.images[self.current_direction]
            self.image_view.setImage_(self.current_image)