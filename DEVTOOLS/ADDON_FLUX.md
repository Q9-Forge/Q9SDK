# Add-on package flux

German version: [ADDON_FLUX_de.md](ADDON_FLUX_de.md)

The emulators the Q9 project builds itself, for one development system (host):

| File | Purpose |
|---|---|
| `qemu-system-aarch64` | QEMU with the Q9 device models (e.g. `q9-dhf`: `/dd` as a host folder) and the Pi 400 model (`-machine raspi4b,pi400=on`: SD card in EMMC2, PCIe/VL805 keyboard) |
| `flux-q9-arm64` | launcher for the port `ARM64/VIRT`; uses the QEMU beside it |
| `flux-pi400` | launcher for QEMU's Raspberry Pi 4B machine; `--q9 sd.img` runs Q9 on the Pi 400 (port `ARM64/PI400`, screen in a window) |
| `qemu-system-arm` | QEMU for 32-bit Arm: `raspi0` (Raspberry Pi Zero) |
| `flux-pizero` | launcher for Q9 on the Pi Zero (port `ARM32/PIZERO`, shell on the terminal, WinMan in a window) |
| `fat` | SD card image tool (FAT32, Python 3), used by `run.sh` of `ARM64/PI400` |
| `q9.exe` | Q9-Flux-68k, emulator of the 68030 board CB030 |
| `lib/` | the libraries the programs load (taken over from Homebrew) |
| `REQUIRES.txt` | note: no Homebrew packages needed |
| `BUILD.txt`, `SHA256SUMS` | version, sources, checksums |

## Install

Either unpack the ZIP file into the folder `EMU` of a distribution, or install it for the
whole SDK with `qmake install` in `$Q9SDK/DEVTOOLS` (copies the programs and `lib/` to
`$Q9SDK/DEVTOOLS/<host>/BIN`). The start scripts `run.sh` of the distributions look in
both places.

The package is self-contained: the programs are built for one host (e.g. macOS on Apple
silicon) and load their libraries from `lib/` beside them (`@executable_path/lib`);
Homebrew is not needed to run them. `lib/` must stay beside the programs.

Build: `qmake flux` in `$Q9SDK/DEVTOOLS`. It builds QEMU from `SRC/Q9-Flux` with the DHF and
Pi 400 overlays if the existing build lacks either of them or was configured with other
`QEMU_OPTIONS` (kept in `build/q9-qemu-options.txt`). QEMU is configured slim: only what
flux uses (the cocoa window, pixman, capstone, slirp), without SDL and its image codecs,
TLS, VNC, curl, ssh, libusb, curses, GTK, OpenGL or Spice. It also builds
`q9.exe`, then `q9bundle.py` copies every library outside the system (recursively) into
`lib/`, rewrites the load commands to `@executable_path/lib` and `@loader_path` and signs
again (ad hoc); if a program links SDL2 (`sdl2-compat`), SDL3, which it loads only at run
time, is added as `lib/libSDL3.dylib`. Afterwards no program may load anything from `/opt/homebrew`
(checked with `DYLD_PRINT_LIBRARIES`). Building still needs the Homebrew packages QEMU
and `q9.exe` link against; only the finished package works without them.
