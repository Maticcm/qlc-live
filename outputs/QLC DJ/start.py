"""Start the installed QLC+ DJ workspace and its local control surface helper."""

import argparse
import socket
import subprocess
import sys
from pathlib import Path

from local_qlc import APP, DECK_PORT, HERE, STATE, WEB_PORT, initialize


def listening(port):
    with socket.socket() as test:
        test.settimeout(0.3)
        return test.connect_ex(("127.0.0.1", port)) == 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", type=Path)
    options = parser.parse_args()
    show = options.show or HERE / "DJ Lighting.qxw"
    auth = initialize()
    executable = APP / "qlcplus5.exe"
    if not executable.is_file() or not (APP / "Plugins" / "soundswitch.dll").is_file():
        raise SystemExit("Install the matched QLC+ and SoundSwitch plug-in first. See README.md.")
    if not show.is_file():
        raise SystemExit(f"Workspace file missing: {show}")
    running = listening(WEB_PORT)
    if running and options.show:
        raise SystemExit("Close the current QLC+ DJ window before launching another workspace.")
    if not running:
        subprocess.Popen([str(executable), "--web-port", str(WEB_PORT), "--web-auth",
                          "--web-auth-file", str(auth), str(show.resolve())],
                         cwd=APP)
    if not listening(DECK_PORT):
        with (STATE / "controllers.log").open("a", encoding="utf-8") as log:
            subprocess.Popen([sys.executable, "-u", str(HERE / "controllers.py")],
                             stdout=log, stderr=subprocess.STDOUT,
                             creationflags=subprocess.CREATE_NO_WINDOW)


if __name__ == "__main__":
    main()
