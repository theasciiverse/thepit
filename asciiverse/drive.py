"""Plays The PIT in a tmux pane: for the catalog preview
(asciiverse/record-preview.sh) and for long test runs.

    python3 -I drive.py <tmux socket> <session> [seconds] [pace] [name]

Reads the pane, signs up, buys what the purse allows, fights in the Arena,
heals, and drinks a beer now and then. Exits (X) when the time is up.
"""
import re
import subprocess
import sys
import time

SOCK, SESS = sys.argv[1:3]
LENGTH = float(sys.argv[3]) if len(sys.argv) > 3 else 55
PACE = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
NAME = sys.argv[5] if len(sys.argv) > 5 else "Brave Sir Robin"
T0 = time.time()
GROUPS = [(1, "a"), (5, "b"), (12, "c")]
seen = {}


def tmux(*args):
    return subprocess.run(["tmux", "-L", SOCK, *args], capture_output=True,
                          text=True).stdout


def pane():
    return tmux("capture-pane", "-p", "-e", "-t", SESS)


def plain(text):
    return re.sub(r"\x1b\[[0-9;]*m|[\x0e\x0f]", "", text)


def key(k, wait=0.35):
    tmux("send-keys", "-t", SESS, k)
    time.sleep(max(wait * PACE, 0.05))


def typed(text, wait=0.07):
    for c in text:
        tmux("send-keys", "-t", SESS, "-l", c)
        time.sleep(wait * PACE)


def fighters(text):
    """[(row, column, is the player)] of the figures on the sand."""
    out = []
    for y, line in enumerate(text.split("\n")[3:11]):
        x, fg = 0, ""
        for esc, c in re.findall(r"\x1b\[([0-9;]*)m|([^\x1b])", line):
            if not c:
                for code in esc.split(";"):
                    if code in ("", "0") or code.startswith("3"):
                        fg = code
                continue
            if 45 <= x <= 74 and c == "Ω":
                out.append((y, x, fg == "33"))
            x += 1
    return out


def toward(a, b):
    dy = (b[0] > a[0]) - (b[0] < a[0])
    dx = (b[1] > a[1]) - (b[1] < a[1])
    return "5" if not (dy or dx) else {(1, -1): "1", (1, 0): "2", (1, 1): "3", (0, -1): "4",
        (0, 1): "6", (-1, -1): "7", (-1, 0): "8", (-1, 1): "9"}[dy, dx]


def fight(text):
    who = fighters(text)
    me = next((w for w in who if w[2]), None)
    foes = [w for w in who if not w[2]]
    if not me or not foes:
        key("Space", 0.2)
        return
    foe = min(foes, key=lambda f: max(abs(f[0] - me[0]), abs(f[1] - me[1])))
    dy, dx = abs(foe[0] - me[0]), abs(foe[1] - me[1])
    way = toward(me, foe)
    text = plain(text)
    if max(dy, dx) <= 1 and "[*] <A>" not in text:
        key("Space", 0.25)
    elif max(dy, dx) <= 1:
        key("a", 0.12)
        key(way, 0.35)
    elif "[*] <F>" in text and (dy == 0 or dx == 0 or dy == dx) and max(dy, dx) < 12:
        key("f", 0.12)
        key(way, 0.5)
    else:
        key(way, 0.18)


def stat(text, pattern, default=0):
    m = re.search(pattern, text)
    return int(m[1]) if m else default


armed = {"melee": 0, "armor": 0}
MELEE = [10, 25, 50, 100, 200, 400, 800]
ARMOR = [10, 25, 50, 250, 500, 1500, 2500]


def buy(kind, prices, budget):
    best = max((i for i, p in enumerate(prices) if p <= budget), default=-1)
    if best < armed[kind]:
        return 0
    key("h" if kind == "melee" else "a", 0.8)
    for _ in range(best):
        key("Down", 0.12)
    key("b", 0.8)
    if "ny Key" in plain(pane()) or "ANY KEY" in plain(pane()):
        key("Space", 0.4)
    key("q", 0.4)
    armed[kind] = best + 1
    return prices[best]


def shop(gold):
    key("w", 0.9)
    gold -= buy("melee", MELEE, gold * 2 // 3)
    buy("armor", ARMOR, gold - 20)
    key("q", 0.5)


beer = 0
while time.time() - T0 < LENGTH:
    raw = pane()
    text = plain(raw)
    if not text.strip():
        time.sleep(0.2)
        continue
    if "EXIT" in text.split("\n")[0]:
        break
    for name in re.findall(r"█ {2,}(\S.*?\S) {2,}█", "\n".join(text.split("\n")[8:9])):
        seen[name] = seen.get(name, 0) + 1
    title = re.search(r"\[ ([A-Z /]+?) \]■", text)
    title = title[1] if title else ""
    level, health = stat(text, r"LEVEL (\d+)", 1), stat(text, r"HEALTH (-?\d+)")
    most = stat(text, r"HEALTH -?\d+\[(\d+)\]", 1)
    gold = stat(text, r"POCKET MONEY (\d+)")
    if "enter the name" in text:
        typed(NAME), key("Enter", 0.8)
    elif "COLOR MONITOR" in text:
        key("y", 0.8)
    elif "MENU display type" in text and "PRESS ANY KEY" not in text:
        key("e", 0.6), key("Enter", 0.5)
        typed("Have at thee!"), key("Enter", 0.5)
        typed("'Tis but a scratch."), key("Enter", 0.6)
    elif "FAST LOGON" in text:
        key("y", 0.8)
    elif "Comment to Beaten" in text:
        key("Enter", 0.4)
    elif re.search(r"<T>rade|<T>ake|<L>eave", text):
        time.sleep(0.6 * PACE)
        key("t" if "gold" in text.lower() else "l", 0.5)
    elif re.search(r"any key", text, re.I):
        if "Hit Key Here" in text and "Press" not in text:
            continue
        time.sleep(0.9 * PACE)
        key("Space", 0.4)
    elif title == "ARENA MENU" and "OPPONENT" in text:
        fight(raw)
    elif title == "ARENA MENU":
        if health * 10 < most * 7 or gold > 150 and armed["melee"] < 5:
            key("q", 0.5)
        else:
            key([g for l, g in GROUPS if level >= l][-1], 1.0)
    elif title == "MAIN MENU":
        if health * 10 < most * 7 and gold >= 2 * level:
            key("*", 0.9)
            key("a", 1.0)
            key("q", 0.4)
        elif gold >= 35 and armed["melee"] < 7 and gold > MELEE[min(armed["melee"], 6)] * 3 // 2:
            shop(gold)
        elif gold > 40 and beer < 2:
            beer += 1
            key("t", 0.9), key("1", 0.8)
        else:
            key("a", 0.8)
    elif title == "TAVERN MENU":
        key("t", 0.9) if gold and beer == 1 else key("q", 0.5)
        beer = 2
    elif "<Q>uit" in text or "<Q> " in text:
        key("q", 0.4)
    else:
        key("Escape", 0.4)
for _ in range(60):
    text = plain(pane())
    if not tmux("list-sessions").strip() or "EXIT" in text.split("\n")[0]:
        break
    if "MAIN MENU" in text and "<X> EXIT" in text and "RETIRE?" not in text:
        key("x", 5)
    elif "OPPONENT" in text and not re.search("any key|<L>eave", text, re.I):
        fight(pane())
    elif re.search("<L>eave", text):
        key("l", 0.4)
    elif re.search("any key", text, re.I):
        key("Space", 0.4)
    else:
        key("q", 0.5)
if len(sys.argv) > 6:
    print(sorted(seen.items()))
