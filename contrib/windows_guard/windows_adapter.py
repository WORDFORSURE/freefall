from windows_focus import WindowsFrontApp
from windows_process import executable_path
from windows_policy import allowed_destination


class WindowsFocusAdapter(WindowsFrontApp):

    def front_pid(self):
        return self.foreground()

    def bundle_id(self, target):
        if not target or self.identity(target[0]) != target:
            return None

        if not allowed_destination(target[1]):
            return None

        return "windows.notepad"

    def activate(self, target):
        if self.bundle_id(target) is None:
            return False

        return super().activate(target)

    def open_app(self, target):
        return False


if __name__ == "__main__":
    import time

    front = WindowsFocusAdapter()

    terminal = front.front_pid()
    print("Terminal rejected:", front.bundle_id(terminal) is None)
    print("Terminal activation rejected:", not front.activate(terminal))
    print("Invalid target rejected:", not front.activate(None))

    print("Switch to Notepad now...", flush=True)
    time.sleep(5)

    target = front.front_pid()

    print("Window:", front.app_name(target))
    print("Identity:", target)
    print("Application ID:", front.bundle_id(target))
    print("Notepad authorized:", front.bundle_id(target) == "windows.notepad")
    print("Foreground verified:", front.verified(target))
    print("Launch fallback disabled:", not front.open_app(target))
