# 2 Q9 SDK structure

German version (detailed): [02_sdk_structure_de.md](02_sdk_structure_de.md)

Status: agreed draft; the repositories are not rebuilt yet.

## Tree

```
Q9SDK/                          root, known through the environment variable Q9SDK
├── DOC/                        this manual
├── SRC/                        all sources, one directory per repository
│   ├── Q9-OS/                  kernel/ ioman/ manager/ driver/ include/ …
│   ├── Q9-QCC/                 compiler and qmake
│   ├── Q9-Tools/               Q9 programs for the target
│   ├── Q9-Boot/                QBOOT boot code with HAL
│   └── Q9-Flux/                emulator
├── Q9/                         everything for the target system
│   ├── DEFS/ SYS/ ETC/ LIB/    common to all CPUs
│   ├── SRC/                    special sources only (board-specific chips, descriptors)
│   ├── 68K/                    CPU family; X86/ has the same layout
│   │   ├── CMDS/ CMDS/BOOTOBJS/  CMDS_BY/<config>/
│   │   ├── DEFS/ SYS/ LIB/ ASSETS/
│   │   └── PORTS/<cpu type>/<board>/   e.g. PORTS/68030/CB030/
│   └── X86/
└── DEVTOOLS/<system>/          host tools: BIN/ (hosts) or CMDS/ (Q9), DEFS/ LIB/ ETC/
                                MACOS_ARM64 MACOS_X86_64 WINDOWS_X86_64 LINUX_X86_64
                                LINUX_ARM64 Q9_68K Q9_X86
```

## Rules

1. Nothing is copied to be found: tools use `$Q9SDK` and the target CPU
   (`Q9/<CPU>/DEFS`, then `Q9/DEFS`; same for LIB).
2. A file name exists only once across the levels that are merged. A
   variant for a CPU type gets a new name and its header names the file
   that must not be included with it.
3. The image build merges common + CPU directory into `/dd/CMDS`,
   `/dd/SYS`, `/dd/DEFS`, `/dd/LIB`, `/dd/ETC`; a duplicate name stops it.
   One image profile: every image also gets the Q9 tools from
   `DEVTOOLS/Q9_<CPU>` (QCC, qmake …).
4. Never in an image: `CMDS_BY`, host tools (`DEVTOOLS/` except
   `Q9_<CPU>`), output of the other compilers (cross compiler `X`, native compiler `M`).
   `Q9/<CPU>/CMDS` holds system programs, `DEVTOOLS/Q9_<CPU>/CMDS` the
   development tools.
5. Ports hold makefiles that build from `SRC/` and no source code; even
   board-specific code (start-up, tick, clock, QBOOT HAL) lives in `SRC/`
   (chapter 5). Chips usable by many systems
   (e.g. 16450) belong in `SRC/Q9-OS/driver/`; `Q9/SRC/` is for special cases.
6. QBOOT (`SRC/Q9-Boot/`): universal boot code over a small HAL; CPU part
   per family, HAL implementation per board in the port.
   No QBOOT for x86 yet (GRUB/QEMU).

## Development systems and qmake

qmake configuration name: `<system><compiler><target>`. Systems: `A` macOS
arm64, `I` macOS x86_64, `W` Windows 11, `L` Linux Debian x86_64, `R` Linux
Raspberry OS arm64, `Q` Q9/68k, `P` Q9/x86. Example: `AQP` = macOS arm64,
QCC, target Q9/x86. One configuration file for all: `Q9/SYS/qmake.conf`
(hosts via `$Q9SDK`, Q9 systems as `/dd/SYS/qmake.conf`).

Every producer writes to `Q9/<CPU>/CMDS_BY/<config>/`; all QCC results must
be equal except date, edition, IDs, parity and CRC. Comparisons with
the other compilers (cross compiler `X` and native compiler `M`, 68k only) run
locally; their results never enter the repository or this tree. Their
configurations are in `qmake.conf`, the tool locations come from the
environment (chapter 3).

## Repositories

The umbrella repository `Q9SDK` holds `DOC/`, `Q9/`, `DEVTOOLS/` and
`SRC/`. Every repository gets its own directory under `SRC/`, named like
the repository (`Q9-OS`, `Q9-QCC`, `Q9-Tools`, `Q9-Boot`, `Q9-Flux`); no
repository lies inside another, and the directories are empty in the
umbrella. More repositories (e.g. a later `Q9-Driver`) are added the same
way. The repositories are submodules, so every umbrella commit pins an
exact combination; an agreed state gets a tag and a GitHub release.
`Q9-OS`, `Q9-QCC`, `Q9-Tools` and `Q9-Flux` are set up; they follow `main`
of their repositories: the workflow `.github/workflows/update-submodules.yml`
moves them every hour (or on demand) and commits only when one moved. Set up
once with `git clone`, `git submodule update --init` and
`git config submodule.recurse true`; after that `git pull` and `git checkout`
take the submodules along (see `SRC/README.md`).
Committed: sources, `Q9/` target files, image recipes. Built: `DEVTOOLS/`.
Images and SDK packages per development system are release assets.

## Open

Need for `Q9/<CPU>/SYS`; qmake search rule and
letter `P`; move interface headers to `Q9/<CPU>/DEFS` without the `_x86`
suffix.
