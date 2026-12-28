#!/bin/sh
# Records the 80x24 catalog preview, asciiverse/thepit.cast (hub/RECORDING.md):
# a new fighter signs up, goes shopping and enters the Arena, played by
# asciiverse/drive.py. asciinema records a tmux pane (own socket, no status
# line, no user config) that drive.py reads and plays into. The fights are
# random, so take the best of a few. Needs asciinema 3 and tmux.
#   asciiverse/record-preview.sh out [out.cast]      (out/ is from build.sh)
set -eu
game=$(cd "$1" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
out=${2:-$here/thepit.cast}
home=$(mktemp -d)
sock=avrec$$
trap 'tmux -L $sock kill-server 2>/dev/null; rm -rf "$home"' EXIT
cp -r "$game" "$home/thepit"
cd "$home"  # nothing in the recording names a local path
export HOME="$home" XDG_STATE_HOME="$home/state" PATH="$home/thepit:$PATH" \
  USER=player LOGNAME=player TERM=xterm-256color COLORTERM=truecolor LANG=C.UTF-8
tmux -L "$sock" -f /dev/null new-session -d -s rec -x 80 -y 24 "sleep 1; thepit" \; set -g status off
python3 -I "$here/drive.py" "$sock" rec 48 &
drive=$!
asciinema rec --headless --overwrite -q --window-size 80x24 --idle-time-limit 2 \
  --capture-env "TERM,COLORTERM,LANG" --title "The PIT" \
  --command "tmux -L $sock attach -t rec" "$home/raw.cast"
wait "$drive"
python3 -I "$here/castend.py" "$home/raw.cast" "$out" 20 60
