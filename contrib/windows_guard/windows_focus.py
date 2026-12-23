import ctypes
from ctypes import wintypes


class WindowsFrontApp:
    def __init__(self):
        self.user32 = ctypes.WinDLL("user32", use_last_error=True)

        self.user32.GetForegroundWindow.restype = wintypes.HWND

        self.user32.IsWindow.argtypes = [wintypes.HWND]
        self.user32.IsWindow.restype = wintypes.BOOL

        self.user32.SetForegroundWindow.argtypes = [wintypes.HWND]
        self.user32.SetForegroundWindow.restype = wintypes.BOOL

        self.user32.GetWindowThreadProcessId.argtypes = [
            wintypes.HWND,
            ctypes.POINTER(wintypes.DWORD),
        ]
        self.user32.GetWindowThreadProcessId.restype = wintypes.DWORD

        self.user32.GetWindowTextW.argtypes = [
            wintypes.HWND,
            wintypes.LPWSTR,
            ctypes.c_int,
        ]
        self.user32.GetWindowTextW.restype = ctypes.c_int

    def identity(self, hwnd):
        if not hwnd or not self.user32.IsWindow(hwnd):
            return None

        pid = wintypes.DWORD()
        tid = self.user32.GetWindowThreadProcessId(
            hwnd, ctypes.byref(pid)
        )

        if not tid or not pid.value:
            return None

        return (int(hwnd), pid.value, tid)

    def foreground(self):
        return self.identity(
            self.user32.GetForegroundWindow()
        )

    def app_name(self, target):
        if not target or self.identity(target[0]) != target:
            return None

        buf = ctypes.create_unicode_buffer(512)
        self.user32.GetWindowTextW(target[0], buf, 512)

        return "".join(
            ch for ch in buf.value if ch.isprintable()
        )[:60].strip() or None

    def activate(self, target):
        if not target or self.identity(target[0]) != target:
            return False

        if self.foreground() == target:
            return True

        return bool(
            self.user32.SetForegroundWindow(target[0])
        )

    def verified(self, target):
        return target is not None and self.foreground() == target


if __name__ == "__main__":
    front = WindowsFrontApp()
    target = front.foreground()

    print("Windows module loaded successfully")
    print("Window identity:", target)
    print("Window title:", front.app_name(target))
    print("Foreground verified:", front.verified(target))
    print("Invalid target rejected:", not front.activate(None))
