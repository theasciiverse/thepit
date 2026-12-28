#!/bin/sh
# Builds The PIT for the Asciiverse catalog and lays out the archive in out/:
# thepit (thepit.exe), data/ with what a local text game reads, and licenses.
#   Linux:   docker run --rm -v "$PWD":/src -w /src alpine:3.22 sh asciiverse/build.sh
#            (fully static)
#   macOS:   sh asciiverse/build.sh
#   Windows: sh asciiverse/build.sh x86_64-w64-mingw32    (or aarch64-, from
#            Linux: MinGW-w64 or llvm-mingw)
# CMake downloads OpenDoors 6.40 and checks its SHA-256.
set -eu
build=build/asciiverse
exe=
rm -rf "$build" out
set -- "${1:-}"
if [ -n "$1" ]; then
  exe=.exe
  set -- -DCMAKE_SYSTEM_NAME=Windows -DCMAKE_C_COMPILER="$1-gcc" \
    -DCMAKE_RC_COMPILER="$1-windres" "-DCMAKE_EXE_LINKER_FLAGS=-static -s"
elif [ -f /etc/alpine-release ]; then
  apk add --no-cache build-base cmake linux-headers >/dev/null
  set -- "-DCMAKE_EXE_LINKER_FLAGS=-static -s"
else
  set --
fi
cmake -S . -B "$build" -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF \
  -DOPENDOORS_BUILD_LOCAL_DISPLAY=OFF "$@"
cmake --build "$build" --target pit --parallel 4
mkdir -p out/data/CONFIG out/data/GAME out/licenses
cp "$build/pit$exe" "out/thepit$exe"
[ "$(uname)" != Darwin ] || strip "out/thepit"
for file in PIT.MNU PIT.TLF PIT.RLF INSTRUCT.TLF PITMSL.ADF ROULETTE.NDF PITNODE.LST \
  PITDAT.DAT CONFIG/DEFAULT.CFG GAME/DEFAULT.PIT; do
  cp "data/$file" "out/data/$file"
done
cp README.md PATCHES.md COPYING data/DOCS/PLAYER.DOC out/
cp data/LICENSE.DOC THIRDPAR.TXT out/licenses/
cp "$build/_deps/opendoors-src/LICENSE" out/licenses/OPENDOOR.TXT
cp src/xpdev/lgpl.txt out/licenses/XPDEV.TXT
