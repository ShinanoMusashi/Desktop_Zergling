from Cocoa import (
    NSWindow, NSWindowStyleMaskBorderless, NSBackingStoreBuffered, NSMakeRect,
    NSColor, NSFloatingWindowLevel
)

def create_window(x, y, width, height):
    window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
        NSMakeRect(x, y, width, height),
        NSWindowStyleMaskBorderless,
        NSBackingStoreBuffered,
        False
    )
    window.setLevel_(NSFloatingWindowLevel)
    window.setOpaque_(False)
    window.setBackgroundColor_(NSColor.clearColor())
    window.setIgnoresMouseEvents_(True)
    window.setHasShadow_(False)
    window.orderFrontRegardless()
    return window
