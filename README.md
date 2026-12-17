# Q9SDK

Umbrella repository of the Q9 SDK. It holds the manual (`DOC/`) and brings
the parts of the SDK together at their places in the tree. See
[DOC/README.md](DOC/README.md).

The parts are Git submodules under `SRC/`:

| Submodule | Content |
|-----------|---------|
| `SRC/Q9-OS` | the operating system |
| `SRC/Q9-QCC` | the compiler |
| `SRC/Q9-Tools` | tools |
| `SRC/Q9-Flux` | Flux |
| `SRC/Q9-Games` | games, interpreters and packaging tools for the Raspberry Pi Zero, Pi 400 and x86 PCs |
| `SRC/DriveWire` | DriveWire host (server for DriveWire drives), fork of DrPitre/DriveWire by Boisy Pitre |
| `SRC/Q9-Boot` | boot ROMs (start code of the CB030 boot ROM) |

Clone with `git clone --recurse-submodules`; in an existing clone run
`git submodule update --init`.

Set up a shell for the SDK with `. ./q9env.sh` (macOS, Linux) or `.\q9env.ps1` (Windows); see
[DOC/03_building_qmake.md](DOC/03_building_qmake.md).

New to Q9? Start with [DOC/QUICKSTART.md](DOC/QUICKSTART.md) ([Deutsch](DOC/QUICKSTART_de.md)),
check your machine with `./q9doctor.sh`, and build host tools or the pure Q9 x86 image with
`./q9setup.sh`.
