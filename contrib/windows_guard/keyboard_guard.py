from windows_adapter import WindowsFocusAdapter


class KeyboardDestinationGuard:

    def __init__(self):
        self.front = WindowsFocusAdapter()
        self.target = None

    def arm(self, target):
        self.target = None

        if self.front.bundle_id(target) != "windows.notepad":
            return False

        if not self.front.verified(target):
            return False

        self.target = target
        return True

    def permitted(self):
        if self.target is None:
            return False

        if self.front.bundle_id(self.target) != "windows.notepad":
            return False

        return self.front.verified(self.target)

    def require(self):
        if not self.permitted():
            self.disarm()
            raise RuntimeError("Keyboard dispatch blocked: destination changed")

    def disarm(self):
        self.target = None


if __name__ == "__main__":
    import time

    guard = KeyboardDestinationGuard()

    print("Unarmed guard blocks:", not guard.permitted())
    print("Terminal rejected:", not guard.arm(guard.front.foreground()))

    print("Switch to Notepad now...", flush=True)
    time.sleep(5)

    print("Notepad armed:", guard.arm(guard.front.foreground()))
    print("Destination permitted:", guard.permitted())

    print("Return to PowerShell now...", flush=True)
    time.sleep(5)

    try:
        guard.require()
        print("ERROR: Unexpected permission")
    except RuntimeError as error:
        print(error)

    print("Guard disarmed:", guard.target is None)
    print("No keyboard input was sent.")
