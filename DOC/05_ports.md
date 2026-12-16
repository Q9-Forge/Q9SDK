# 5 Ports and distribution layers

German version (detailed): [05_ports_de.md](05_ports_de.md)

Status: draft for review; no port directory is built yet.

## Terms

| Term | Meaning | Examples |
|---|---|---|
| Architecture (ARCH) | instruction set family, a folder under `Q9/` | `68K`, `X86`, `ARM64`, `ARM32`, `RV64`, `RV32`, `XTENSA` |
| CPU type | the real name of the processor core | `68030`, `386`, `CORTEX-A72`, `ARM1176JZF-S`, `LX6` |
| Port | one concrete machine with that CPU type | `CB030`, `PC`, `PI400` |

An emulator that models a real machine runs that machine's port (Q9-Flux runs
`CB030`). Only a machine that exists solely as an emulator model (QEMU `virt`)
gets an *emulator port* of its own. Emulator ports are called `VIRT`, the name
the machine has in QEMU and Q9-Flux.

## Tree

```
Q9SDK/Q9/<ARCH>/PORTS/<CPU type>/<PORT>/
    q9makefile          description and references, targets (see below)
    README.md, README_de.md
```

Rules:

1. A port holds **no source code**. Its `q9makefile` names the kernel, managers,
   drivers and descriptors in `SRC/` and the parameters of the machine. Code that
   only one machine needs (start-up, tick, clock, boot HAL) lives in `SRC/` as
   well, e.g. under `SRC/Q9-OS/kernel/ports/<arch>/`.
2. Folder names are upper case like all SDK folders. CPU types use the real core
   name; ports name the machine without vendor names.
3. One port per machine. Variants of the same machine (another boot drive such as
   DriveWire instead of SD) are options of the port, not new ports.

## Description in the q9makefile

| Variable | Content |
|---|---|
| `PORT_ARCH`, `PORT_CPU`, `PORT_NAME` | position in the tree |
| `PORT_KIND` | `board` or `emulator` |
| `PORT_BOOT` | boot method and the boot image it produces |
| `PORT_CONSOLE` | console device |
| `PORT_DRIVE` | default drive behind `/dd`, its medium and image format |
| `PORT_MODULES` | kernel, managers, drivers, descriptors (paths in `SRC/`) |
| `PORT_OPTIONS` | allowed variants, e.g. `DRIVE=dw0` |

## Layers

Every port is delivered in up to three layers. Each file belongs to exactly one
layer; unpacking the ZIP files in this order into one directory gives the full
`/dd` tree. A build that puts a name into two layers stops.

| Layer | Depends on | Content | ZIP |
|---|---|---|---|
| `MIN` | ARCH + port | boot image, `/dd` with `SYS`, `CMDS` (usual tools), start-up files, port headers in `/dd/DEFS/PORT` | `q9-<arch>-<port>-min-<version>.zip` |
| `DEV` | ARCH | `qcc` and its stages, `qmake`, `DEFS`, `LIBS`, `SYS/qcc.conf` | `q9-<arch>-dev-<version>.zip` |
| `SDK` | nothing | sources of all repositories, `DOC`, examples | `q9-sdk-<version>.zip` |

`ARM32`, `RV32` and `XTENSA` get `MIN` only. `X86` and `RV64` get `DEV` once their
native compiler exists.

Ports whose `/dd` is a directory (Pi SD card, DriveWire, host directory) use the
layers as they are. Ports with a disk or flash image (`PC`, `CB030`, `XTENSA`)
get the target `image`, which writes the unpacked layers into that image.

## Output

Built files never go into the `Q9SDK` tree (the `SDK` layer packs that tree).
The output root is `Q9_DIST`, by default `$Q9SDK/../Q9-Dist`:

```
Q9-Dist/<ARCH>/<PORT>/BOOT/  MIN/     Q9-Dist/<ARCH>/DEV/     Q9-Dist/SDK/     Q9-Dist/ZIP/
```

`Q9-Dist` may become a repository of its own; it is never a submodule of `Q9SDK`.

## Targets

`qmake` without a target runs the first target; in every makefile of this chapter
that is `help`, which lists what can be built there.

| Level | Makefile | Targets |
|---|---|---|
| Port | `Q9/<ARCH>/PORTS/<CPU>/<PORT>/q9makefile` | `help` `boot` `min` `image` `zip` `all` `clean` |
| Architecture | `Q9/<ARCH>/q9makefile` | `help` `ports` (all ports) `dev` `all` `clean` |
| Target tree | `Q9/q9makefile` | `help` `all` `sdk` `release` (all ZIPs, `SHA256SUMS`, build record with the commit of every repository) |
| Development systems | `DEVTOOLS/q9makefile` | `help` and one target per system folder |

Example:

```
$ qmake
Port ARM64/CORTEX-A72/PI400 (board)
  qmake boot     boot image (q9boot.elf, firmware, config.txt)
  qmake min      MIN layer
  qmake zip      q9-arm64-pi400-min-<version>.zip
  qmake all      boot + min + zip
  qmake clean
Output: $(Q9_DIST)/ARM64/PI400/
```

## Ports

| ARCH | CPU type | Port | Kind | Layers | Status |
|---|---|---|---|---|---|
| `68K` | `68030` | `CB030` | board (also Q9-Flux) | MIN, DEV | image exists |
| `68K` | ? | `ATARI` | board | MIN, DEV | planned, model open |
| `68K` | `68030` | `MVME147` | board | MIN, DEV | planned |
| `X86` | `386` | `PC` | board (legacy BIOS PC, also QEMU `pc`) | MIN | image exists |
| `X86` | `N100` | `RJ44` | board (UEFI mini PC, serial console) | MIN | planned |
| `ARM64` | `CORTEX-A72` | `PI400` | board | MIN, DEV | image exists |
| `ARM64` | `CORTEX-A72` | `VIRT` | emulator | MIN, DEV | image exists |
| `ARM32` | `ARM1176JZF-S` | `PIZERO` | board | MIN | kernel port exists |
| `RV64` | `RV64IMA` | `VIRT` | emulator | MIN | image exists |
| `RV32` | ? | ? | board (e.g. ESP32-C6, board with 7" display) | MIN | planned |
| `XTENSA` | `LX6` | `ESP32` | board (also Espressif QEMU) | MIN | image exists |

## Open

- `ESP32` becomes `XTENSA` in `qmake.conf` (letter `E` stays): separate change.
- Publishing the ZIP files: release assets or a repository.
- First steps: port `PI400` with `boot` and `min`, then `DEV`, `SDK`, the other
  ports, `DEVTOOLS`.
