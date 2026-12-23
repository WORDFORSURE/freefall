import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from keyboard_guard import KeyboardDestinationGuard
from freefall.act.windows import WindowsBackend, INPUT_KEYBOARD, INPUT_MOUSE, KEYEVENTF_UNICODE, KEYEVENTF_KEYUP

VK_RETURN = 0x0D
guard = KeyboardDestinationGuard()

class GuardedBackend(WindowsBackend):
    def _dispatch(self, inputs):
        if not inputs:
            return
        if all(inp.type == INPUT_MOUSE for inp in inputs):
            guard.require()
            super()._dispatch(inputs)
            return
        if len(inputs) != 2:
            raise RuntimeError("Unexpected input count")
        down, up = inputs
        if down.type != INPUT_KEYBOARD or up.type != INPUT_KEYBOARD:
            raise RuntimeError("Non-keyboard input blocked")

        # Allow standard Enter key (VK_RETURN)
        is_enter = (
            down.ki.wVk == VK_RETURN
            and up.ki.wVk == VK_RETURN
            and down.ki.dwFlags == 0
            and up.ki.dwFlags == KEYEVENTF_KEYUP
        )

        # Allow printable ASCII unicode characters
        is_ascii = (
            down.ki.dwFlags == KEYEVENTF_UNICODE
            and up.ki.dwFlags == (KEYEVENTF_UNICODE | KEYEVENTF_KEYUP)
            and down.ki.wVk == 0
            and up.ki.wVk == 0
            and down.ki.wScan == up.ki.wScan
            and 32 <= down.ki.wScan <= 126
        )

        if not (is_enter or is_ascii):
            raise RuntimeError("Non-plain-text input blocked")

        guard.require()
        super()._dispatch(inputs)
