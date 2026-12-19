# Q9 installer – concept (draft)

German version: [07_installer_de.md](07_installer_de.md)

Status: 2026-12-17. Step 1 (menu, profiles, summary) and the start script `q9get.sh`
are built: `q9install.sh`,
`installer/`; everything else is planning.

## 1. Goal

One guided way to Q9 for everyone:

- **Try:** ready-made images and emulators, without a compiler and without Homebrew.
- **Develop:** tools, sources, building the images yourself.
- **Mixed:** decided per target – e.g. CB030 as a ready-made image, Pi 400 built yourself.

The choice is made once in a wizard, one question per page (section 4a; every
setting in the menu `menuconfig`, section 4). After that the installer does the rest:
installing packages (`brew`, `apt`), fetching repositories (`git clone`), building images
(`qmake`) or downloading ready-made ones, setting up emulators.

## 2. Flow

```
q9get.sh  (start script, the only file one downloads; needs curl or wget)
  │  fetches Q9SDK as an archive from GitHub (no Git) into ~/Q9/Q9SDK, starts q9install.sh
  ▼
q9install.sh
  │  1. detect the host (macOS arm64/x86_64, Linux x86_64/arm64; Windows later)
  │  2. Python 3 with curses present? otherwise set it up after asking
  │     (apt-get, dnf, zypper, pacman, apk, brew; sudo when not root)
  ▼
q9install.sh  (wizard installer/q9wizard.py, one question per page; section 4a)
  │  writes .config after "Install now? Y"
  │  expert mode: q9 menu --expert = q9install.sh expert (menuconfig, every setting)
  ▼
q9install.sh env  (right after the wizard, without asking; built)
  │  enters q9env.sh into the start file of the shell (.zshrc; .bashrc, on the Mac
  │  .bash_profile; else .profile): every new shell has Q9SDK and the SDK tools in
  │  PATH. What follows from the choice (llvm of Homebrew, the Microware path
  │  MWOS_HOST, for XCC the EXT_* values) goes to ~/.config/q9/env.sh, read by q9env.sh.
  │  Both as a marked block; the rest of the files stays as it is.
  │  Plus the command q9 in <installation folder>/bin (default ~/Q9/bin), also put into
  │  PATH: q9 menu | summary | install | doctor | setup | emu | update | env | sdk | help –
  │  from any folder, without changing into the SDK. The launcher there runs installer/q9.sh
  │  of the SDK, so it is updated with the SDK.
  │  Take out: q9 env --remove (also: q9install.sh env --remove, q9setup.sh env)
  ▼
q9doctor.sh --config .config   (checks: what is missing for this choice?)
  │  list of missing packages, missing rights (sudo), missing repositories
  ▼
q9setup.sh apply              (carries out the .config)
  │  a) third-party packages: brew / apt / casks  (stops when a password is needed)
  │  b) sources: git clone or the submodules of the SDK
  │  c) DEVTOOLS: qmake, QCC, host tools (like q9setup.sh devtools today)
  │  d) emulators: flux / drivewire – downloaded ready-made or built
  │  e) per target: download the ready-made image OR qmake all in the BSP
  ▼
q9doctor.sh                    (final check) and a hint: q9emu ARCH/NAME
```

Every step can be repeated on its own; `menuconfig` can run again later, and `apply` then
only adds what was newly chosen.

## 3. Two basic ways – and what already exists for them

| | Ready-made images (no tools) | Building yourself |
|---|---|---|
| Source | GitHub release of Q9SDK (`qmake release`) | `git clone --recurse-submodules` Q9SDK |
| Content | ZIP per port, `flux` package, `drivewire` if wanted | SDK, SRC/ repositories, tool chains |
| Needs | `curl` or `wget`, `tar`, Python 3 (only for the menu) | Homebrew/apt, tool chains per target |
| Result | `Q9-Dist/<ARCH>/<PORT>` with `run.sh`, emulators in `EMU/` | the same, built from the sources |

Already there:

- `qmake release` builds and checks the ZIP files and creates a draft release on GitHub.
  There is, however, **no published release yet**.
- The `flux` package runs without Homebrew (own libraries in `lib/`) and contains QEMU for
  ARM64 and ARM32, Q9-Flux-68k, `fat` and the launchers.
- Every distribution brings its `run.sh`; `q9emu` lists and starts installed emulators.
- `q9doctor.sh` checks tools and repositories, `q9setup.sh` builds DEVTOOLS – both without
  downloads and without sudo. They are extended, not replaced.

## 4a. Wizard (the normal way)

Agreed with Andreas on 2026-12-18, page by page. One question per page, [Esc] goes back;
the whole menu tree (section 4) is the expert mode `q9 menu --expert`.

| Page | Question | for |
|---|---|---|
| 1 | What do you want? – Try Q9 / Develop / SDK (preselected: Try Q9) | all |
| 2 | Which computers should Q9 run on? – targets, CB030 and Pi 400 preselected; emulators come with them, without a question | Try, Develop (SDK: all) |
| 3 | Which computers do you develop on? – this computer on top and fixed, others to choose, none ticked; plus "Also on Q9 itself" (SDK: preselected). Cross compilers follow from the targets | Develop, SDK |
| 4 | Which Microware compilers do you own? – native cc and XCC, both can be ticked. The installation (MWOS) is looked for (MWOS_HOST, xcc in PATH, ~/MWOS, Wine, WSL); the folder is asked only when nothing is found | SDK |
| 5 | Extras – manual pages (preselected), games, DriveWire server (SDK: all) | all |
| 6 | Summary, "Install now? [Y/n]" – n goes back to page 1, the answers stay | all |

The installation folder and the release are in the expert mode only. The summary names, per
development computer, what it cannot get (e.g. "Windows: no X86, XTENSA compiler"), from the
table `PACKAGES` in `installer/q9config.py`; `q9config.py hosts` shows that table.

## 4. Menu (Kconfig, expert mode)

Agreed with Andreas on 2026-12-17: first the development computers (this one detected
and native, others by choice; changed on 2026-12-18), then
the level, the targets with their emulator, the cross systems – only those with a suitable
compiler on this host – and optionally the Microware compilers.

```
Q9 installation
├── Development computers (DEVTOOLS)
│     DEVTOOLS for this computer (native OS):     -*- detected, first, fixed
│     in addition, cross-development DEVTOOLS:    [ ] other computers, none ticked
│     ( ) macOS arm64  ( ) macOS x86_64  ( ) Linux x86_64  ( ) Linux arm64  ( ) Windows
│
├── Level
│     (1) Try            ready-made images, emulator; no compiler, no Homebrew
│     (2) Development    as (1), plus tools; images built from the sources
│     (3) SDK            everything: sources (git clone), all targets, all tools
│
├── Targets                                       (with 3 all of them)
│     [*] 68K CB030  [ ] ARM32 Pi Zero  [*] ARM64 Pi 400  [ ] ARM64 VIRT  [ ] X86 PC …
│     per target:  [*] install the emulator (Q9-Flux for the host system)
│
├── Cross systems        (from level 2; only what has a compiler on the host system)
│     [*] 68K     QCC
│     [*] ARM64   QCC / LLVM
│     [ ] ARM32   Arm GNU Toolchain
│     [ ] XTENSA  Espressif toolchain
│     …
│   [ ] Q9 native: compiler on the target itself (layer DEV in the image)
│
├── Microware compiler   (optional, 68K only; NOT installed, only entered)
│     ( ) path of the native Microware cc
│     ( ) path of the XCC cross compiler (Windows native, macOS/Linux with Wine)
│
└── Extras                                        (all levels)
      [ ] games (Q9-Games)  [ ] DriveWire  [ ] manual pages EN/DE
```

Which cross systems appear follows from a table "target × host → compiler, package source"
in the installer (e.g. ARM32 on macOS: cask `gcc-arm-embedded`; XTENSA: Espressif). The tool
chains follow from it (Kconfig `depends on`/`select`); the user chooses systems, not
compilers. Ready-made profiles through `defconfig` (e.g. `try_all`, `sdk`).

Microware compilers are not installed (proprietary; the user sets up Wine himself): the
installer only asks for the path of the existing copy and enters it into the compiler/qmake
configuration (e.g. `MWOS` in `qmake.conf` or `SYS/qcc.conf`).

The `.config` is a plain text file (`CONFIG_HOST_MACOS_ARM64=y`, `CONFIG_LEVEL_DEV=y`,
`CONFIG_TARGET_PI400=y`, `CONFIG_PI400_EMULATOR=y`, `CONFIG_CROSS_ARM64=y`,
`CONFIG_NATIVE_DEV=y`, `CONFIG_MICROWARE_XCC=y`, `CONFIG_MICROWARE_PATH="…"`); qmake reads it
like a variable file, the scripts with `grep`/`.`.

## 5. Delivery and folder structure

The installer's sources live in Q9SDK (`q9install.sh` in the root, Kconfig and Kconfiglib in
`installer/`): where the ports, BSPs, `q9doctor.sh`, `q9setup.sh` and `qmake release` live.
A new port changes BSP and menu in the same PR; an installer from release `vX` knows exactly
the targets of `vX`.

It is delivered without Git:

- **Release file:** `qmake release` adds `q9-installer-<version>.zip`
  (`q9install.sh`, Kconfig, Kconfiglib; about 100 KB).
- **One-liner (built):**
  `curl -fsSL https://raw.githubusercontent.com/Q9-Forge/Q9SDK/main/q9get.sh | sh`
  fetches Q9SDK as an archive into `~/Q9/Q9SDK` and starts `q9install.sh`. Without `curl`
  (e.g. a slim Debian, also in WSL) in one line:
  `sudo apt update && sudo apt install -y curl && curl -fsSL …/q9get.sh | sh`. Options after `sh -s --`:
  `--dir`, `--branch`, `--no-run`. A second run refreshes the SDK and keeps the `.config`;
  a foreign folder that is not empty is left alone. With the first release the one-liner
  points at the release file instead of `main`.

Only contributors need Git:

| Level | Sources | Git needed |
|---|---|---|
| (1) Try | none – images and `flux` from the release | no |
| (2) Development | `q9-sdk-<version>.zip` from the release (sources of the SDK and repositories) | no |
| (3) SDK | `git clone` of Q9SDK with the needed submodules | yes (installed then) |

```
<installation folder>/           e.g. ~/Q9
├── Q9SDK/                       from q9get.sh, level 2 (SDK ZIP) or 3 (git clone)
│   └── .config                  the choice from menuconfig (beside q9install.sh)
├── Q9-Dist/                     images per port (downloaded or built)
│   ├── 68K/CB030/ … ARM32/PIZERO/ … with RUN/run.sh
│   └── EMU/                     flux / drivewire, when installed without the SDK
```

Without the SDK, `run.sh` looks for the emulators in `EMU/` (it does so today).

## 6. Open points

1. **Start without the SDK:** settled – release file `q9-installer-<version>.zip` or a
   one-liner with `curl`; no Git and no clone for levels 1 and 2 (see 5).
2. **Python:** on Linux `q9install.sh` sets it up itself after asking (tested in Debian,
   Ubuntu, Fedora, Alpine, also as a user with sudo). On fresh Macs without Homebrew
   `xcode-select --install` remains. Open: a fallback without Python (questions with
   `read`) for "Try"?
3. **First release:** the "ready-made" way needs published releases
   (`qmake release -DRELEASE_MODE=draft`, then publish). Who publishes, how often?
4. **Q9-Boot is private:** only those with access can build the CB030 ROM. Everybody else
   takes "ready-made"; the installer has to report missing access cleanly instead of failing.
5. **Other hosts:** `flux` exists only for macOS on Apple silicon. For Linux, Intel Macs and
   Windows the emulators have to be built and published per host (GitHub Actions?). Until
   then: build the emulators there or use the system QEMU.
6. **Password/sudo:** casks like `gcc-arm-embedded` need a real terminal. The installer runs
   in the terminal and stops before such steps.
7. **Licenses:** third-party packages (QEMU, wolfSSL for SSH, Broadcom firmware, DriveWire)
   are not shipped but fetched while installing; the menu shows the license where it differs
   from MIT.
8. **Windows:** `q9env.ps1` exists; an installer for Windows is a separate later step.
9. **Development computers:** settled (2026-12-18) – multiple choice. This computer is
   detected, comes first as "native OS" and is fixed; below it, after a gap, the
   cross-development DEVTOOLS for other computers, none ticked at first (Andreas
   2026-12-18). Those get their Q9 tools in `DEVTOOLS/<computer>/BIN`, so that
   a shared SDK works there too. Packages, emulators and cross compilers are set up for
   this computer only; cross systems appear only with a compiler available here.
10. **Emulators in flux:** X86, RV64 and ESP32 run on the system QEMU today (Homebrew or
    Espressif). For "install the emulator" without Homebrew, add them to flux step by step.
11. **Microware:** settled – not installed; only the path (native cc or XCC) is asked for and
    entered into the compiler/qmake configuration. Open: which keys exactly (today `MWOS`
    for kernel_68k and the Microware comparison).

## 7. Proposed order

1. ✅ Menu (`installer/Kconfig`), `q9install.sh menuconfig | defconfig | summary`, profiles,
   table of packages per host (`installer/q9config.py`), tests (`installer/test_install.py`).
2. `q9doctor.sh --config`: checks exactly the choice.
3. `q9setup.sh apply` for macOS arm64 and the "build" way (everything for it exists).
4. The "ready-made" way: first release, download and unpack, `EMU/`.
5. ✅ Start script `q9get.sh` for users without the SDK; Python is set up when needed.
6. Linux, then further hosts (emulator packages per host).
