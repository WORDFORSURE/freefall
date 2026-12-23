import ctypes
from ctypes import wintypes


def executable_path(pid):
    k = ctypes.WinDLL("kernel32", use_last_error=True)

    k.OpenProcess.argtypes = [
        wintypes.DWORD, wintypes.BOOL, wintypes.DWORD
    ]
    k.OpenProcess.restype = wintypes.HANDLE

    k.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE, wintypes.DWORD,
        wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)
    ]
    k.QueryFullProcessImageNameW.restype = wintypes.BOOL

    k.CloseHandle.argtypes = [wintypes.HANDLE]
    k.CloseHandle.restype = wintypes.BOOL

    h = k.OpenProcess(0x1000, False, pid)
    if not h:
        return None

    try:
        buf = ctypes.create_unicode_buffer(32768)
        size = wintypes.DWORD(len(buf))

        if k.QueryFullProcessImageNameW(
            h, 0, buf, ctypes.byref(size)
        ):
            return buf.value
        return None
    finally:
        k.CloseHandle(h)


if __name__ == "__main__":
    print("Notepad:", executable_path(9504))
    print("Terminal:", executable_path(36452))
    print("Invalid process rejected:", executable_path(0) is None)
