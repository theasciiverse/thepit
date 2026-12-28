# The PIT (Asciiverse packaging)

James R. Berry's BBS door game from 1990 in Stephen Hurd's port (C, CMake,
OpenDoors, GPL-2.0-or-later), packaged for the Asciiverse catalog (id
`thepit`, kind `game`, genre `rpg`). Not our code: keep our changes small and
separate, and list every one in PATCHES.md. Upstream's own notes are in
AGENTS.md.

- `upstream` is github.com/RealDeuce/ThePIT (branch `main`, tags `v*`, which we
  never push); ours is branch `asciiverse`, `origin`
  github.com/theasciiverse/thepit.
- Build: `cmake -S . -B build/native -DOPENDOORS_BUILD_LOCAL_DISPLAY=OFF`, then
  `cmake --build build/native`; test: `ctest --test-dir build/native`.
  `asciiverse/build.sh` lays out the archive in `out/`.
- No arguments: our local game (`pit417_home`, `src/pit/home.c`). Any argument:
  upstream's door, which its tests use. Keep it that way.
- Release: tag `v<version>+<date of upstream's last commit>-av.<n>`, push it,
  then run `asciiverse-smoke.yml` with that tag.
- State is in `$XDG_STATE_HOME/thepit`. Scripted runs set a scratch `HOME` and
  `XDG_STATE_HOME` in the same command.
- After an upstream merge, read the taunts in `data/GAME/DEFAULT.PIT` again (139
  bytes per enemy from 41606; attack line at 58, losing line at 94, 36 bytes
  each). The screens (`*.TLF`) are XORed with 0xA0, so `strings` can't see them.
- Preview: `asciiverse/record-preview.sh out`.
- Catalog drafts: `asciiverse/thepit.toml` and `.md`, copied to hub.
