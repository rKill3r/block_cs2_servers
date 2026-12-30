"""Build dist/CS2 Server Blocker.exe, which runs on a PC without Python.

Needs: pip install "customtkinter>=6,<7" pillow certifi pyinstaller
Run with: python build_exe.py
"""
import tempfile
from pathlib import Path

import PyInstaller.__main__

from block_cs2_servers import ICON, picture

here = Path(__file__).parent
with tempfile.TemporaryDirectory() as temp:
    icon = Path(temp, "icon.ico")
    picture(ICON).save(icon, sizes=[(size, size) for size in (16, 24, 32, 48, 64, 128, 256)])
    PyInstaller.__main__.run([
        str(here / "block_cs2_servers.py"), "--name=CS2 Server Blocker", f"--icon={icon}",
        "--onefile", "--windowed", "--uac-admin", "--collect-data=customtkinter", "--noconfirm",
        f"--distpath={here / 'dist'}", f"--workpath={temp}", f"--specpath={temp}"])
