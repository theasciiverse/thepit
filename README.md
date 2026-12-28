# The PIT

James R. Berry's arena combat game from the bulletin boards of 1990, in Stephen Hurd's modern port. Buy a sword, walk into King Hornbluff's Arena and fight your way from Thugs to the Norse gods.

This is the Asciiverse edition: it starts a game for you alone, in your own terminal, with one command. [PATCHES.md](PATCHES.md) lists what it changes. The game is upstream's: https://github.com/RealDeuce/ThePIT

## Get The PIT

    av install thepit
    av play thepit

or build it (below) and start `thepit`. The `data` folder has to stay beside the program.

It needs a terminal of 80x24 or more, with UTF-8.

## Play

Type a name. A new name makes a new fighter; the same name brings the old one back. Several people can share a machine and fight each other's gladiators with **C**hallenge.

- Letters, digits and signs in `<angle brackets>` choose from every menu
- `W` weapon shop, `*` healer, `T` tavern, `M` magic shop, `G` gambling, `A` arena
- In the arena: arrows or `1` to `9` move, `A` and a direction attacks, `F` and a direction fires, `U` uses an item, `B` begs for mercy, `Space` passes
- `I` opens the instructions, `R` retires your fighter and starts over, `X` saves and leaves

The full manual is [PLAYER.DOC](data/DOCS/PLAYER.DOC).

## Your files

Fighters, the log of battles and unfinished fights are in `$XDG_STATE_HOME/thepit` (default `~/.local/state/thepit`, on Windows `%LOCALAPPDATA%\thepit`). On Linux and macOS, a fight waits for you if the window closes in the middle of it. On Windows the fight is lost, the fighter is not: leave with `X`.

`LOG_LEVEL=info thepit 2>thepit.log` writes a session log; `debug` adds keys.

## Running it on a BBS

With any argument the program is the door it always was: `thepit /NODE=1`, `/LOCAL`, `/STDIO` and the rest. For a BBS, take [upstream's edition](https://github.com/RealDeuce/ThePIT), which has the sysop tools, the graphics and the installation guide.

## History

James R. Berry released The PIT through Midas Touch Software in 1990, and new versions followed until 4.17 in 1995. He died in 1999. Doug Rhea recovered the source from old development disks, Chris Johnson made version 3.6 from it, and in 2026 Stephen Hurd finished the port that runs here, true to 4.17 and its data files. [More about it](https://breakintochat.com/wiki/The_Pit)

## License

GPL-2.0-or-later: [COPYING](COPYING), [LICENSE.DOC](data/LICENSE.DOC). OpenDoors and xpdev are LGPL; see [THIRDPAR.TXT](THIRDPAR.TXT).

## Build

CMake 3.20 or newer and a C compiler. OpenDoors 6.40 is downloaded and checked while configuring.

    cmake -S . -B build/native -DOPENDOORS_BUILD_LOCAL_DISPLAY=OFF
    cmake --build build/native
    ctest --test-dir build/native --output-on-failure
    build/native/pit

`asciiverse/build.sh` makes the release archive's contents in `out/`.
