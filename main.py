import os
from PyObjCTools import AppHelper
from Cocoa import NSApp, NSObject, NSApplication
from app_delegate import AppDelegate

def main():
    app = NSApplication.sharedApplication()
    delegate = AppDelegate.alloc().init()
    app.setDelegate_(delegate)
    AppHelper.runEventLoop()

if __name__ == '__main__':
    main()