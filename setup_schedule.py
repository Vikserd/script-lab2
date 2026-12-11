"""Create a five-minute task using the current Python interpreter on Windows."""
from pathlib import Path
import subprocess
import sys


def main():
    if sys.platform != 'win32':
        print('Эта команда предназначена только для Windows.')
        return 1
    script = Path(__file__).resolve().parent / 'folder_size.py'
    action = subprocess.list2cmdline([sys.executable, str(script), 'Входящие'])
    return subprocess.call(['schtasks.exe', '/create', '/tn', 'ScriptLab2',
                            '/sc', 'minute', '/mo', '5', '/tr', action, '/it', '/f'])


if __name__ == '__main__':
    sys.exit(main())
