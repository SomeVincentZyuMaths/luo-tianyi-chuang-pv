"""Select a published video in Windows File Explorer."""
import argparse
import ctypes
import os
from pathlib import Path
import subprocess
import sys


def select_in_explorer(video):
    shell = ctypes.OleDLL("shell32")
    com = ctypes.WinDLL("ole32")
    ptr = ctypes.c_void_p
    shell.SHParseDisplayName.argtypes = (ctypes.c_wchar_p, ptr, ctypes.POINTER(ptr), ctypes.c_uint32, ptr)
    shell.SHOpenFolderAndSelectItems.argtypes = (ptr, ctypes.c_uint, ptr, ctypes.c_uint32)
    com.CoInitialize.argtypes = (ptr,)
    com.CoInitialize.restype = ctypes.HRESULT
    com.CoTaskMemFree.argtypes = (ptr,)
    com.CoTaskMemFree.restype = None
    com.CoUninitialize.argtypes = ()
    com.CoUninitialize.restype = None
    item = ptr()
    com.CoInitialize(None)
    try:
        shell.SHParseDisplayName(str(video), None, ctypes.byref(item), 0, None)
        # With zero children the absolute item ID identifies the file to select.
        shell.SHOpenFolderAndSelectItems(item, 0, None, 0)
    finally:
        com.CoTaskMemFree(item)
        com.CoUninitialize()


def confirm_selection(video):
    # A newly opened Windows 11 folder can focus the first item while leaving the selection empty.
    # Select it in that same view once the asynchronous navigation has completed.
    script = r"""
$file = Get-Item -LiteralPath $env:RENDERED_VIDEO_TO_SELECT
$shellApp = New-Object -ComObject Shell.Application
$steady = 0
for ($attempt = 0; $attempt -lt 30; $attempt++) {
    $selected = $false
    foreach ($window in $shellApp.Windows()) {
        $view = $window.Document
        if ($window.Busy -or $view.Folder.Self.Path -ne $file.DirectoryName) { continue }
        $item = $view.Folder.ParseName($file.Name)
        if ($null -eq $item) { continue }
        $selected = $view.SelectedItems().Item(0).Path -eq $file.FullName
        if (-not $selected) { $view.SelectItem($item, 29) } # select, deselect others, ensure visible, focus
        break
    }
    if ($selected) { $steady++ } else { $steady = 0 }
    if ($steady -ge 7) { exit 0 }
    Start-Sleep -Milliseconds 150
}
exit 1
"""
    try:
        result = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-STA', '-Command', script],
                                env={**os.environ, 'RENDERED_VIDEO_TO_SELECT': str(video)},
                                creationflags=subprocess.CREATE_NO_WINDOW, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    args = parser.parse_args()
    video = args.video.resolve()
    if not video.is_file():
        parser.error(f"找不到视频文件 {video}")

    try:
        select_in_explorer(video)
    except OSError:
        explorer = Path(os.environ["SystemRoot"]) / "explorer.exe"
        try:
            os.startfile(explorer, arguments=f'/select,"{video}"')
        except OSError as exc:
            print(f"视频已保存到 {video}。资源管理器打开失败（{exc}）。", file=sys.stderr)
            raise SystemExit(1)
    if not confirm_selection(video):
        print(f"视频已保存到 {video}。请在资源管理器中确认文件的选中状态。", file=sys.stderr)


if __name__ == "__main__":
    main()
