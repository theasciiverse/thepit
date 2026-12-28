"""Plays The PIT in a pseudo-terminal of any system: signs up, buys a sword,
fights a few rounds, leaves, comes back. Prints the screens and fails when one
is not what it should be. For the smoke workflow.

    python play-check.py PATH/TO/thepit        (pip install pyte; pywinpty too on Windows)
"""
import os
import re
import sys
import tempfile
import threading
import time

import pyte

WINDOWS = sys.platform == "win32"
program = os.path.abspath(sys.argv[1])
state = tempfile.mkdtemp()
env = dict(os.environ, HOME=state, XDG_STATE_HOME=state, TERM="xterm-256color")


class Game:
    def __init__(self, columns=80, rows=24):
        self.screen = pyte.Screen(columns, rows)
        self.stream = pyte.Stream(self.screen)
        if WINDOWS:
            from winpty import PtyProcess
            self.pty = PtyProcess.spawn(f'"{program}"', dimensions=(rows, columns), env=env)
        else:
            from ptyprocess import PtyProcessUnicode
            self.pty = PtyProcessUnicode.spawn([program], dimensions=(rows, columns), env=env)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        while True:
            try:
                text = self.pty.read(4096)
            except Exception:
                return
            if "\x1b[6n" in text:
                self.pty.write("\x1b[1;1R")
            if "\x1b[c" in text:
                self.pty.write("\x1b[?62;22c")
            self.stream.feed(re.sub(r"\x1b\[[?>=][0-9;]*[a-zA-Z]", "", text))

    def text(self):
        return "\n".join(self.screen.display)

    def wait(self, *words, seconds=15):
        end = time.time() + seconds
        while time.time() < end:
            if all(word in self.text() for word in words):
                time.sleep(0.3)
                return
            time.sleep(0.05)
        self.show(f"MISSING {words}")
        sys.exit(1)

    def keys(self, text, pause=0.25):
        for key in text:
            self.pty.write(key)
            time.sleep(pause)

    def show(self, title):
        print(f"--- {title}\n{self.text()}", flush=True)

    def ended(self, seconds=15):
        end = time.time() + seconds
        while self.pty.isalive() and time.time() < end:
            time.sleep(0.1)
        if self.pty.isalive():
            self.show("DOES NOT EXIT")
            sys.exit(1)
        print("exit status", self.pty.exitstatus)
        if self.pty.exitstatus:
            sys.exit(1)


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
game = Game()
game.wait("enter the name")
game.keys("Robin\r", 0.1)
game.wait("COLOR MONITOR")
game.keys("y")
game.wait("MENU display type")
game.keys("e\r")
game.keys("Have at thee!\r", 0.05)
game.keys("Only a scratch.\r", 0.05)
time.sleep(0.5)
game.keys(" ")
game.wait("PASSWORD") if "PASSWORD" in game.text() else None
if "FAST LOGON" in game.text():
    game.keys("y")
game.wait("MAIN MENU", "<R>etire", "EXIT - THE PIT", "█", "LEVEL 1")
game.show("main menu")
game.keys("wh222b", 0.5)
game.wait("Long Sword")
game.keys("qq", 0.5)
game.wait("MAIN MENU", "HAND WEAPON Long Sword")
game.keys("gb", 0.6)
game.wait("BLACK JACK MENU")
game.keys("c5\rp", 0.5)
time.sleep(1.5)
game.show("blackjack")
if not re.search("[♥♦♣♠]", game.text()):
    sys.exit("no card suits")
for _ in range(12):
    if "GAMBLE MENU" in game.text():
        break
    game.keys("s q", 0.5)
game.wait("GAMBLE MENU")
game.keys("q", 0.5)
game.wait("MAIN MENU")
game.keys("aa", 0.8)
game.wait("OPPONENT", "ENEMY")
game.show("arena")
game.keys("7", 0.5)
game.keys("\x1b[B", 0.02)  # the down arrow, as a terminal sends it
time.sleep(1)
game.show("arena, two moves later")
game.pty.terminate(force=True) if WINDOWS else game.pty.kill(1)
time.sleep(2)
print("state:", sorted(os.listdir(os.path.join(state, "thepit"))))
game = Game()
game.wait("enter the name")
game.keys("Robin\r", 0.1)
game.wait("FAST LOGON")
game.keys("y")
time.sleep(2)
game.show("back again")
for _ in range(80):
    text = game.text()
    if not game.pty.isalive() or "MAIN MENU" in text and "<X> EXIT" in text and "OPPONENT" not in text:
        break
    game.keys("a" if "[*] <A>" in text else " ", 0.1)
    game.keys("5", 0.1)
if game.pty.isalive():
    game.keys("x")
game.ended()
print("ok")
