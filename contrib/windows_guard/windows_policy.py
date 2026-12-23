import os
from windows_process import executable_path


def allowed_destination(pid):
    path = executable_path(pid)

    if not path:
        return False

    expected = os.path.join(
        os.environ["ProgramFiles"],
        "WindowsApps",
        "Microsoft.WindowsNotepad_11.2609.11.0_x64__8wekyb3d8bbwe",
        "Notepad",
        "Notepad.exe"
    )

    return os.path.normcase(path) == os.path.normcase(expected)


if __name__ == "__main__":
    print("Notepad allowed:", allowed_destination(9504))
    print("Terminal rejected:", not allowed_destination(36452))
    print("Unknown process rejected:", not allowed_destination(0))
