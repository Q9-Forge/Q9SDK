# 5 Ports, BSP and distributions

German version (detailed): [05_ports_de.md](05_ports_de.md)

Status: draft for review; no port directory is built yet.

## Terms

| Term | Meaning | Examples |
|---|---|---|
| Architecture (ARCH) | instruction set family, a folder under `Q9/` | `68K`, `X86`, `ARM64`, `ARM32`, `RV64`, `RV32`, `XTENSA` |
| CPU type | the real name of the processor core | `68030`, `386`, `CORTEX-A72`, `ARM1176JZF-S`, `LX6` |
| Port | one concrete machine with that CPU type | `CB030`, `PC`, `PI400` |
| BSP (board support package) | the port folder in the SDK: description, references to the sources, documentation; it builds the distribution | `Q9/ARM64/PORTS/CORTEX-A72/PI400/` |
| Distribution | what a user downloads for a port: boot or ROM image, media in layers, instructions | `Q9-Dist/ARM64/PI400/` |

An emulator that models a real machine runs that machine's port (Q9-Flux runs
`CB030`). Only a machine that exists solely as an emulator model gets an
*emulator port* of its own. Emulator ports are called `VIRT`, the name the
machine has in QEMU and Q9-Flux.

## BSP

```
Q9SDK/Q9/<ARCH>/PORTS/<CPU type>/<PORT>/
    q9makefile          description, references, targets
    README.md, README_de.md
    DOC/                texts for the distribution (README, INSTALL)
```

Rules:

1. A BSP holds **no source code**. Its `q9makefile` names the kernel, managers,
   drivers and descriptors in `SRC/` and the parameters of the machine. Code that
   only one machine needs (start-up, tick, clock, boot HAL) lives in `SRC/` as
   well, e.g. under `SRC/Q9-OS/kernel/ports/<arch>/`.
2. Folder names are upper case like all SDK folders. CPU types use the real core
   name; ports name the machine without vendor names.
3. No folder of a BSP is named like a target, in any case: on case-insensitive
   file systems qmake takes a folder `DIST` for the target `dist`.
4. One port per machine. Variants of the same machine (another boot drive such as
   DriveWire instead of SD) are options of the port, not new ports.

Description variables at the top of the `q9makefile`:

| Variable | Content |
|---|---|
| `PORT_ARCH`, `PORT_CPU`, `PORT_NAME` | position in the tree |
| `PORT_KIND` | `board` or `emulator` |
| `PORT_BOOT` | boot method and the boot or ROM image it produces |
| `PORT_CONSOLE` | console device |
| `PORT_DRIVE` | default drive behind `/dd`, its medium and format |
| `PORT_MODULES` | kernel, managers, drivers, descriptors (paths in `SRC/`) |
| `PORT_OPTIONS` | allowed variants, e.g. `DRIVE=dw0` |
| `PORT_EMULATOR`, `PORT_EMULATOR_ARGS` | emulator that runs the port (`none` for none) and its arguments |
| `PORT_ADDONS` | add-on packages the port needs, e.g. `flux drivewire` |
| `PORT_REQUIRES` | third-party programs, e.g. `qemu-system-aarch64 >= 9.0` |

## Distribution

```
Q9-Dist/<ARCH>/<PORT>/
├── BOOT/           boot or ROM image (q9boot.elf + firmware, q9rom.bin, flash image)
├── MEDIA/MIN/      /dd tree of the MIN layer
├── RUN/            start scripts for the emulator (run.sh, run.ps1), if the port has one
├── README.md       what it is, what is needed, short guide
├── INSTALL.md      write the media or the ROM, first start, first commands,
│                   deriving a port of one's own
└── SHA256SUMS, BUILD.txt
```

### Media layers

| Layer | Depends on | Content | ZIP |
|---|---|---|---|
| `MIN` | ARCH + port | `/dd` with `SYS`, `CMDS` (usual tools, no compiler), start-up files, port headers in `/dd/DEFS/PORT` | `q9-<arch>-<port>-min-<version>.zip` |
| `DEV` | ARCH | `qcc` and its stages, `qmake`, `DEFS`, `LIBS`, `SYS/qcc.conf` | `q9-<arch>-dev-<version>.zip` |
| `SDK` | nothing | sources of all repositories, `DOC`, examples | `q9-sdk-<version>.zip` |

1. Each file belongs to exactly one layer; unpacking `MIN`, `DEV`, `SDK` in this
   order into one directory gives the full `/dd` tree. A name in two layers stops
   the build.
2. `DEV` is built once per architecture, `SDK` once in total; the distributions
   of the ports refer to them.
3. `ARM32`, `RV32` and `XTENSA` get `MIN` only. `ARM64` and `68K` have `DEV`
   (`qmake dev` in `Q9/<ARCH>`; on 68K it is taken from the image build of
   `CB030`). `X86` and `RV64` get `DEV` once their native compiler exists.
4. Where `/dd` is a directory (Pi SD card, DriveWire, host directory) the layers
   are used as they are. Ports with a disk or flash medium (`PC`, `CB030`,
   `XTENSA`) get the target `media`, which writes the unpacked layers into it.

### Emulators and add-on packages

A distribution does not depend on the development system (host). Programs that
run on the host are separate **add-on packages**, one per host, built by
`DEVTOOLS/q9makefile` and named after the `DEVTOOLS` folders:
`q9-<addon>-<host>-<version>.zip`, e.g. `q9-flux-macos_arm64-0.1.zip`.

| Add-on | Content |
|---|---|
| `flux` | own emulators: Q9-Flux-68k, QEMU built from the pinned source with the Q9 device models of `Q9-Flux-Devices` |
| `drivewire` | DriveWire server for ports with a DriveWire drive |

`qmake flux` in `DEVTOOLS/` builds `flux` (texts: `DEVTOOLS/ADDON_FLUX.md`); `qmake install`
copies the programs to `DEVTOOLS/<host>/BIN`. The package is self-contained: the libraries
the programs load are in its `lib/` (`REQUIRES.txt` says what the system must have).

The Mac builds `flux` for every development computer (`DEVTOOLS/q9host.sh`):

```sh
qmake flux                      # this computer
qmake -DHOST=LINUX_X86_64 flux  # Linux x86_64 / LINUX_ARM64: in Docker (DEVTOOLS/q9host-linux.Dockerfile)
qmake -DHOST=MACOS_X86_64 flux  # Intel Mac: under Rosetta, with the Intel Homebrew in /usr/local
qmake flux-all                  # all of them; qmake devtools / devtools-all likewise for QCC & co.
```

The Linux packages are built on Debian 12 (glibc 2.36) and run without further packages, e.g.
in WSL; the window uses X11 or Wayland. Windows follows.

1. A stock QEMU is not shipped; `PORT_REQUIRES` names it and `INSTALL.md` says
   how to install it (package manager). Only what we build ourselves goes into
   an add-on.
2. `RUN/` holds the start scripts. They are text, the same for every host, and
   look for the emulator in `EMU/` next to the distribution, in
   `$Q9SDK/DEVTOOLS/<host>/BIN`, then in `PATH`.
3. On request, `qmake zip HOST=<host>` puts the add-ons of the port into `EMU/`
   of the ZIP file, named `q9-<arch>-<port>-min-<version>-<host>.zip`. The
   default ZIP file stays host-independent.

### Source code

A distribution carries no extra sources. The source code is the `SDK` layer:

- on the host: clone the SDK, `git clone --recurse-submodules` of `Q9SDK`;
- on the target: add the `SDK` layer to the distribution; the sources are then
  on the Q9 system and, with `DEV`, can be built there natively.

## Output

Built files never go into the `Q9SDK` tree (the `SDK` layer packs that tree).
The output root is `Q9_DIST`, by default `$Q9SDK/../Q9-Dist`:

```
Q9-Dist/<ARCH>/<PORT>/   Q9-Dist/<ARCH>/DEV/   Q9-Dist/SDK/   Q9-Dist/ZIP/
```

`Q9-Dist` is never a submodule of `Q9SDK`. Every ZIP file holds a build record
(`BUILD.txt`, `DEV-BUILD.txt`, `SDK-BUILD.txt`: version, date, commit of every
repository, tool chain).

Releases are GitHub releases of `Q9SDK`; the ZIP files are their assets, not files
in a repository:

```sh
cd $Q9SDK/Q9
qmake all -DVERSION=0.1.0 && qmake test -DVERSION=0.1.0
qmake release -DVERSION=0.1.0                        # check, Q9-Dist/RELEASE/0.1.0
qmake release -DVERSION=0.1.0 -DRELEASE_MODE=draft   # tag v0.1.0, draft release
```

`release` (`DEVTOOLS/q9release.sh`) accepts the ZIP files only if the checkout is
clean and in `origin/main`, every ZIP file of the version names that commit and
every port and the SDK layer has one. It writes `SHA256SUMS` and `NOTES.md`
beside them; a person publishes the draft. The add-on packages are not part of it.

## Targets

`qmake` without a target runs the first target. **Every q9makefile of this chapter
has `help` as its first target**: it says what the makefile does and lists what
can be built there.

`start` runs the distribution in its emulator on the terminal; the BSP lists it in
`INTERACTIVE`, which needs qmake 0.31. `test` boots a copy without a user and checks
it with `tests/boot_dist.py` (`--boot-text`: text the boot output must contain, e.g.
where the boot ROM loaded the system from); ports without an emulator skip it, so `qmake test`
in `Q9/` tests every port that can be tested.

| Level | Makefile | Targets |
|---|---|---|
| Port (BSP) | `Q9/<ARCH>/PORTS/<CPU>/<PORT>/q9makefile` | `help` `boot` `min` `media` `dist` `zip` `all` `start` `test` `clean` |
| Architecture | `Q9/<ARCH>/q9makefile`, `PORTS/`, `PORTS/<CPU>/` | `help` (lists the ports below), `dev` (DEV layer, in `Q9/<ARCH>/q9makefile`; `all` and `test` include it); any port target runs in every port below |
| Target tree | `Q9/q9makefile` | `help` (lists all ports), `sdk` (SDK layer as `/dd/Q9SDK`; `all` and `test` include it), `release`; any port target runs in every port |
| Development systems | `DEVTOOLS/q9makefile` | `help`, one target per system folder, add-on packages (`flux`, `drivewire`) |

Example:

```
$ qmake
Port ARM64/CORTEX-A72/PI400 (board)
  qmake boot     boot image (q9boot.elf, firmware, config.txt)
  qmake min      MIN layer
  qmake dist     distribution: boot + MIN + README, INSTALL
  qmake zip      q9-arm64-pi400-min-<version>.zip
  qmake all      dist + zip
  qmake clean
Output: $(Q9_DIST)/ARM64/PI400/
```

## Tool chains

Goal (`TGT-12` in `WORKPLAN.md`): clang and `ld.lld` for every port except 68K (QCC) and
the classic ESP32 (Espressif GCC, no Xtensa in LLVM). Today RV64 and the Pi Zero still use
GNU GCC; the Pi Zero BSP waits for the move of its module format to clang (`TGT-13`).

## Ports

| ARCH | CPU type | Port | Kind | Layers | Status |
|---|---|---|---|---|---|
| `68K` | `68030` | `CB030` | board (also Q9-Flux) | MIN, DEV | BSP (MIN), DEV layer of 68K, tested in Q9-Flux-68k (native qcc); own boot ROM (Q9-Boot), boots the boot file `/dd/OS9Boot` from the CompactFlash; kernel built with QCC |
| `68K` | ? | `ATARI` | board | MIN, DEV | planned, model open |
| `68K` | `68030` | `MVME147` | board | MIN, DEV | planned |
| `X86` | `386` | `PC` | board (legacy BIOS PC, also QEMU `pc`) | MIN | BSP, tested in QEMU |
| `X86` | `N100` | `RJ44` | board (UEFI mini PC, serial console) | MIN | planned |
| `ARM32` | `ARM1176` | `PIZERO` | board (also Q9-Flux) | MIN | BSP (port of Boisy Pitre, built with the Arm GNU Toolchain), tested in the Pi Zero model of Q9-Flux (QEMU raspi0) |
| `ARM64` | `CORTEX-A72` | `PI400` | board (also Q9-Flux) | MIN, DEV | BSP (not tested on hardware), tested in the Pi 400 model of Q9-Flux (SD card, screen, keyboard) |
| `ARM64` | `CORTEX-A72` | `VIRT` | emulator | MIN, DEV | BSP, tested in QEMU |
| `ARM32` | `ARM1176JZF-S` | `PIZERO` | board | MIN | kernel port exists; BSP waits for `TGT-13` |
| `RV64` | `RV64IMA` | `VIRT` | emulator | MIN | BSP, tested in QEMU |
| `RV32` | ? | ? | board (e.g. ESP32-C6, board with 7" display) | MIN | planned |
| `XTENSA` | `LX6` | `ESP32` | board (also Espressif QEMU) | MIN | BSP, tested in QEMU |

## Open

- `ESP32` becomes `XTENSA` in `qmake.conf` (letter `E` stays): separate change.
- Which QEMU devices of `Q9-Flux-Devices` each port needs, and so which ports need `flux`.
- One launcher for all emulators (planned): a host tool that reads the emulator
  description of a distribution (`RUN/`) and starts the right emulator with the same
  options everywhere (memory, console, read-only media, debugger). The scripts in
  `RUN/` then only call it. Without arguments it lists the emulators it finds
  installed and the ports they run.
- First steps: BSP `PI400` with `boot` and `min`, then `dist`, `DEV`, `SDK`, the
  other ports, `DEVTOOLS`.
