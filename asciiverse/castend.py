"""Ends a cast on the game instead of on the terminal it goes back to.

  python3 -I asciiverse/castend.py IN.cast OUT.cast MIN MAX

Drops everything from where the recorded program leaves the alternate screen.
Exits 1, writing nothing, when the rest is not MIN to MAX seconds long.
"""
import json
import sys

source, out, least, most = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
lines = open(source, encoding="utf-8").read().splitlines()
kept, length = [lines[0]], 0.0
for line in lines[1:]:
    if not line.startswith("["):
        continue
    wait, kind, data = json.loads(line)
    if kind == "x":
        break
    if kind == "o" and "\x1b[?1049l" in data:
        before = data.split("\x1b[?1049l")[0]
        if "\x1b[H\x1b[J" not in before and "\x1b[2J" not in before and before:
            kept.append(json.dumps([wait, kind, before], ensure_ascii=False))
        else:
            kept.append(json.dumps([wait, kind, ""]))
        length += wait
        break
    kept.append(line)
    length += wait
print(f"{length:.1f} s")
if not least <= length <= most:
    sys.exit(1)
with open(out, "w", encoding="utf-8") as file:
    file.write("\n".join(kept) + "\n")
