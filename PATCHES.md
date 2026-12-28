# Changes from upstream

This is the Asciiverse packaging of
[The PIT](https://github.com/RealDeuce/ThePIT), James R. Berry's BBS door game
in Stephen Hurd's port (GPL-2.0-or-later, `COPYING`). Upstream is the
`upstream` remote; this build is `main` at 615a661 (December 28, 2026), one
commit after v4.21. The `asciiverse` branch carries the changes below, so
that updates merge easily. Rules, prices, fighters, screens and layout are
upstream's.

## Texts

- **Taunts** (`data/GAME/DEFAULT.PIT`): 41 of the lines that enemies call out
  are replaced by new ones in the same voice. The old ones were sexual, crude
  about the body, swearing, demeaning towards women or foreigners, or, in one
  case, creepy towards children. The fields are cleared to the end, so nothing
  of old lines is left behind them.
  The first Trainee is called Squire now (also in `docs/leveling-guide.md`).
  All other names, the weapons and the numbers are the same.
- **Retire** (`data/PIT.MNU`, `PIT.TLF`, `PIT.RLF`, `INSTRUCT.TLF`, `PIT.GLF`,
  `INSTRUCT.GLF`, `data/DOCS/PLAYER.DOC`, `src/pit/session.c`): the choice that
  starts a player over is called Retire, on key `R`, in the menu, its window,
  the instructions and the manual. `S` still works for old graphics terminals.
- **A tavern hint** (`data/PIT.MNU`) about the weapon shop's owner loses a
  coarse word.

## Code

- **Local game** (`src/pit/home.c`, new; `src/pit/session.c`, `data.c`):
  without arguments the program starts a text game in the terminal, with no
  drop file, no setup, no time limit and no idle limit. With any argument it is
  upstream's door. The opening screen for callers, the time left and the
  question about BBS music are left out of a local game.
- **State folder** (`src/pit/home.c`, `data.c`): players, logs and battles are
  in `$XDG_STATE_HOME/thepit` (default `~/.local/state/thepit`; Windows
  `%LOCALAPPDATA%\thepit`). Stock files are read from `data` beside the
  program.
- **Terminal** (`src/pit/home.c`, `session.c`): alternate screen, redraw after a
  resize, a clear message when the terminal is smaller than 80x24, arrow keys
  that are not taken for other keys in menus.
- **Pace** (`src/pit/arena.c`, `gambling.c`, `tavern.c`): swings, shots, the
  reels, the roulette ball and the thief's bar run at the speed of a local
  game, not at that of a modem line.
- **Card suits and arrows** (`cmake/opendoors-glyphs.cmake`, new;
  `CMakeLists.txt`): OpenDoors sent CP437's characters 1 to 31 as control
  codes in its UTF-8 output, so suits vanished from the cards and moved the
  rest of the line. They are pictures now.
- **Log date** (`src/pit/log.c`): the year has two digits again (26, not 126).
- **Session log** (`src/pit/home.c`, `log.c`, `arena.c`): `LOG_LEVEL=info`
  writes events and combat to stderr; `debug` adds keys.
- `--help` works as `/HELP` does.

## Packaging

- Upstream's workflow is removed on this branch (it starts on tags like ours).
- `.github/workflows/asciiverse-release.yml`, `asciiverse/build.sh` (new): av
  archives for Linux (static), macOS and Windows, on x86-64 and ARM64, plus
  SHA256SUMS, on a `*-av.*` tag. They hold the text game and its data, not the
  graphics and the sysop tools.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py`,
  `asciiverse/play-check.py` (new): hub's smoke test against this repo's own
  release, and a short game played on each system.
- `asciiverse/record-preview.sh`, `asciiverse/drive.py`,
  `asciiverse/castend.py` (new): the catalog preview.
- `README.md` is about this edition.
