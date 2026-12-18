# Workplan

## General

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ✅ | Fixed-width types in CODING_RULES | afoe | Q9SDK #17 |
| ✅ | No `long`, layout rules for external formats | afoe | Q9SDK #18 |
| ⬜ | Line ends in files: decide LF or CR | afoe | Q9SDK #42 (decision paper) |
| ✅ | C library: `assert.h`, `_os_setcrc`, `_os_gs_fdaddr`, `_os_getime`, `sethostname` | afoe | Q9-QCC #75 |
| ✅ | QCC: signed/unsigned `char` and `short` in the IR, all backends (bug 15; ARM64 bug 36) | afoe | Q9-QCC #67 |
| ✅ | QCC: `float` as a real 4-byte type (arithmetic stays `double`) | afoe | Q9-QCC #67 |
| ✅ | Coding-rules cleanup and ARM64 test fixtures | afoe | Q9-OS #76, Q9-Tools #22 |
| ✅ | Common kernel base (`kernel_common`, 13 components: base, endian, modcheck, string, arena, errno, module, initmod, moddir, ringbuf, date, bitmap, fmt) | afoe | Q9-OS tag `archive/common-Kernel-2026-12-07` (superseded by Q9-OS #86) |
| ✅ | Common kernel policy, trace, IRQ, lock & proc layer (`q9k_time`, `q9k_sched`, `q9k_event`, `q9k_sig`, `q9k_sema`, `q9k_alarm`, `q9k_trace`, `q9k_irqtab`, `q9k_lock`, `q9k_proc`), 120-config host tests & 3-CPU regression | afoe | Q9-OS tag `archive/common-Kernel-2026-12-07` (superseded by Q9-OS #86) |
| ✅ | Kernel architecture docs v0.2 (`kernel_architecture.md` / `_de.md`, 3-CPU state & ABI boundaries) | afoe | Q9-OS tag `archive/common-Kernel-2026-12-07` (superseded by Q9-OS #86) |
| ⏸ | Network: RPC client (phase E, deferred) |  |  |
| ✅ | Start and function test of all tools as a script in the repository | afoe | Q9-Tools #27 |
| ✅ | SDK onboarding & setup scripts (`q9doctor.sh`, `q9setup.sh` for all 16 host DEVTOOLS & pure x86 image, `QUICKSTART` EN/DE) | afoe | Q9SDK #52, #54 |
| ✅ | QCC C99 step 1a (frontend/headers): `inline`, `restrict`, `<inttypes.h>` | afoe | Q9-QCC #78 |
| ✅ | QCC C99 step 1b (frontend): `__func__` | afoe | Q9-QCC #79 |
| ✅ | QCC C99 step 1c (frontend/headers): `_Bool` and `<stdbool.h>` | afoe | Q9-QCC #80 |
| ✅ | QCC C99 step 1d (frontend): `for`-init declarations with loop-local scope | afoe | Q9-QCC #81 |
| ✅ | QCC C99 step 1e (frontend): flexible array members (`struct S { int n; char data[]; };`) | afoe | Q9-QCC #82 |
| ✅ | QCC C99 step 2a (`qcpp`): variadic macros (`...` / `__VA_ARGS__`, `#__VA_ARGS__`, `, ## __VA_ARGS__`) | afoe | Q9-QCC #83 |
| ✅ | QCC C99 step 2b (`qclib`): `snprintf` / `vsnprintf` (68k & ARM64) | afoe | Q9-QCC #84 |
| ✅ | QCC C99 step 3a-1 (frontend): array designated initializers (`[idx] = val`) and trailing comma | afoe | Q9-QCC #85 |
| ✅ | QCC C99 step 3a-2 (frontend): struct designated initializers (`.field = val`) | afoe | Q9-QCC #86 |
| ✅ | QCC C99 step 3b (frontend): compound literals (`(struct S){ ... }`, `(T[]){ ... }`, `&(T){ ... }`; run-time values in the items) | afoe | Q9-QCC #87, #94 |
| ✅ | QCC C99 (frontend + all 3 backends + qclib): `unsigned long long` / true `uint64_t` (bug 20) and `strtoll`/`strtoull` | afoe | Q9-QCC #88, #89 |
| ✅ | QCC C99 package 1: `qcpp -std=c99`, `_Pragma`, empty macro arguments, C99 headers, `llabs`, `va_copy`, `printf` length modifiers, x86 `vsnprintf` | afoe | Q9-QCC #88 |
| ✅ | QCC C99 package 3: constant-expression and address initializers, enums, arrays of structures, 64-bit integers on x86 | afoe | Q9-QCC #90 |
| ✅ | QCC: silent KNOWN_BUGS 1, 2, 3, 10, 18, 21 fixed; self-translation of the compiler runs again | afoe | Q9-QCC #91 |
| ✅ | QCC: `long long` and `double` passed and returned by value on 68k and x86 (bug 32) | afoe | Q9-QCC #92 |
| ✅ | QCC: float suffixes `f`/`l` and `.5`, string literals over 256 bytes, `u[i][j]` on arrays of pointers (bug 37), `unsigned int` <-> `double` without sign errors | afoe | Q9-QCC #94 |
| ✅ | QCC: pointers to arrays `T (*p)[N]` (global, partial index, rows of structures; bug 19) | afoe | Q9-QCC #95 |
| ✅ | QCC tools without fixed table limits: `qcir`, `qir68k`, `qr68`, `ql68` grow their tables on demand (only 255 structures/signatures stay) | afoe | Q9-QCC #95 |
| ✅ | QCC: dynamic tables also in the x86 back end, assembler and linker (`qirx86`, `qrx86`, `qlx86`); the ARM64 tools already grew on demand | afoe | Q9-QCC #97 |
| ✅ | qcir: initializer lists without fixed limits (formerly 256 values, 64 `double` values, 256 address constants) | afoe | Q9-QCC #98 |
| ⬜ | qcir: fast lookup of globals (4000 globals take about 4 minutes) | afoe |  |
| ⬜ | QCC: `-msoft-float` with an own floating-point library (all targets) | afoe |  |
| ⬜ | qclib: memory functions with `void *` instead of `char *` (bug 26) |  |  |

## ARM64

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ✅ | Shared relocatable ARM64 kernel (Pi 400 and QEMU byte-identical) and loader boot-environment contract | Boisy | Q9-OS #75 |
| ✅ | Raw `q9boot` bootfile format, Pi 400 SD/FAT32 bootstrap (`q9pi400.img`), disk commands in `/dd/CMDS` | Boisy | Q9-OS #75, Q9-Tools #21 |
| ✅ | Pi 400 native drivers: framebuffer, USB keyboard, SD/FAT32 (hardware validation pending) | Boisy | Q9-OS #75 |
| ✅ | Interactive ARM64 user-process debugger (hardware breakpoints, single-step, FP/SIMD state) | Boisy | Q9-OS #75, Q9-Tools #21 |
| ✅ | ARM64 tool runtime expansion, command manifest (`commands.json`), bootfile `ident` & memory reporting | Boisy | Q9-Tools #21 |
| ✅ | Bring the kernel branch `work/pi400-native` onto `main` (keep #70–#74) | Boisy | Q9-OS #75, Q9-Tools #21 |
| ⬜ | Kernel: link accounting | Boisy |  |
| ✅ | Kernel: exit does not release explicit links (after the common base) | Boisy | Q9-OS #78, Q9-Tools #24 |
| ✅ | `count`: read stdin when no file operands are supplied | Boisy | Q9-Tools #25 |
| ⬜ | PIPEMAN and concurrent shell pipelines | Boisy | Q9-OS #79 (open) |
| ✅ | Packager: accept 128-bit literal loads (reloc 299) | Boisy | Q9-OS #75 |
| ✅ | Check `MODULE_FORMAT.md`/`ABI.md` against the loader and the linkers | Boisy | Q9-OS #75 |
| ✅ | Q9-Flux and `q9boot.elf` supply memory ranges for the new kernel | afoe | Q9-OS #77, Q9-Flux #8 |
| ✅ | Mixed QCC/clang ABI test (baseline 5 of 38) | afoe | Q9-QCC #58 |
| ✅ | QCC sources: fixed-width types instead of `long` (before LP64) | afoe | Q9-QCC #59 |
| ✅ | QCC: data model per target, qcir in LP64 mode for ARM64 only | afoe | Q9-QCC #67 |
| ✅ | QCC: `long` = 8 bytes, structure layout (bugs 24, 27) | afoe | Q9-QCC #67 |
| ✅ | QCC: `long long`/`double` in registers (bugs 27, 32) | afoe | Q9-QCC #67 |
| ✅ | QCC: extend narrow parameters, signed `char`/`short` (bugs 15, 36) | afoe | Q9-QCC #67 |
| ✅ | QCC: structures by value in calls and returns (AAPCS64) | afoe | Q9-QCC #67 |
| ✅ | QCC: structure assignment through a pointer or an index, all backends (bug 22, silent) | afoe | Q9-QCC #66 |
| ✅ | QCC: variadic calls (bug 33) | afoe | Q9-QCC #67 |
| ✅ | QCC: initialized pointers (bugs 34, 35) | afoe | Q9-QCC #67 |
| ✅ | `size_t`, `ptrdiff_t`, `intptr_t` with 64 bits on ARM64 (Q9-DEFS) | afoe | Q9-QCC #67 |
| ✅ | qclib arm64: `vfprintf`, `vprintf`, `vsprintf`; `printf` `%l` with 64 bits | afoe | Q9-QCC #67 |
| ✅ | QCC: initializer lists with addresses (arrays, structures; bug 34) | afoe | Q9-QCC #90 |
| ✅ | Rebuild the library and the native compiler image | afoe | Q9-QCC #67, #75 |
| ⬜ | Link the clang tools against the library, remove the port runtime |  |  |
| ⬜ | `qirarm64`: remove the workaround for bug 19 (flat argument buffer), QCC handles 2D parameters now | afoe |  |

## 68K

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ✅ | qir68k: IR table in blocks, no line limit (10.8 MB → 0.8 MB) | afoe | Q9-QCC #60 |
| ✅ | qir68k: stream per function (two passes, arena reset per function) | afoe | Q9-QCC #61 |
| ✅ | qir68k: fixed-width types instead of `long` (missed in Q9-QCC #59; after the streaming) | afoe | Q9-QCC #65 |
| ✅ | qr68k: stream sources, output blocks (42.1 MB → 6.1 MB) | afoe | Q9-QCC #62 |
| ✅ | ql68k: input/output in blocks (7.6 MB → 1.7 MB) | afoe | Q9-QCC #63 |
| ✅ | qcpp: source/pool in 8 KiB blocks (4.1 MB → 1.6 MB) | afoe | Q9-QCC #64 |
| ✅ | Memory use of the tools: verify full chain on the Q9 target (16 MiB 68030: `ql68.c` byte-identical) | afoe | Q9-QCC #60–#64 |
| ✅ | Decide the open calling-convention questions (`tc_` prefix, `static`, fallback mode) | afoe | Q9-QCC #68 |
| ✅ | One calling convention, remove the adapters | afoe | Q9-QCC #68–#74, #76, Q9-Flux #10 |
| ✅ | Tools red/yellow: `events`, `mdir`/`devs`/`procs`, `mbr`, `ident`, MEDIA `-?` | afoe | Q9-Tools #23, #26, Q9-Flux #9 |
| ✅ | Q9-Flux 68k: fix Musashi `FMOVEM` EA evaluation & predecrement order | afoe | Q9-Flux #10 |
| ✅ | 68k I/O manager, managers, drivers & cmds: replace obsolete `qir68k -os9` with `-native` | afoe | Q9-OS #80 |
| ✅ | Rebuild local 68k SDK (`Q9-Flux-68k`, adapter-free `qclib`/QCC, native `CMDS_QCC`, 68 `Q9-Tools`) | afoe | local SDK (Q9-QCC #75, #76, Q9-Flux #10) |
| ✅ | `qost`: remove C99 `strtoll`/`strtoull`/`uint64_t` dependency so `[ACA]` (`-std=c89`) and 68k cross-build succeed | afoe | Q9-QCC #77 |
| ✅ | Parsec port runs on the 68030 again (PMMU fault, lexer table 2048 rows); generated parser identical to the host | afoe | Q9-QCC #93 |

## x86

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ✅ | Pure Q9 x86 boot image (0 external binaries: `kernel_x86`, `init`, `ioman_x86`, `scf`/`sc16550`/`null`, `sysgo`, `q9sh`, `echo`/`mdir`/`mfree`/`procs` + QEMU smoke test) | afoe | Q9-OS #81 |
| ✅ | Pure Q9 x86 image step 2: `pipe_x86`, `rbf_x86`, `ata_x86` + bootable `/dd` disk image & file commands (`dir`/`list`/`copy`/`del`/`makdir`/`chd`, `Q$Load`, 32/32 QEMU checks) | afoe | Q9-OS #82 |
| ✅ | Pure Q9 x86 image step 3: `/dd/SYS/startup` boot execution + disk-resident `/dd/CMDS` utilities (`ident`, `date`, `tmode`, `login`, `tsmon`, 42/42 QEMU checks) | afoe | Q9-OS #83 |
| ✅ | x86 Q9-QCLIB: build `qclib.r` and `runtime-candidate`; add the missing `src/format_adapters.sx86`, `src/q9_trap.sx86` and `tests/external_pair.sx86` (experimental, target service bridge still to validate) | afoe | Q9-QCC #96 |
| ⬜ | x86 Q9-DEFS: add the required `module.h`, `process.h`, `setsys.h`, `sg_codes.h`, `UNIX/stat.h`, `RPC/rpc.h`, `SPF/BSD/netdb.h` and `SPF/BSD/netinet/in.h` interfaces | afoe |  |
| ⬜ | x86 C library: complete `math`, `env`, `errno` and `dir`; add floating-point `printf`, append mode and timezone support | afoe |  |
| ⬜ | x86 startup and ABI: implement startup, process-local data addressing, relocations and loader support; replace the single-image prototype with a linkable executable/module path | afoe |  |
| ⬜ | x86 system services: confirm trap and parameter-block layouts on a guest; complete file, process, module and event bindings, including append, link/unlink, `F$CpyMem` and process/module directory blocks | afoe |  |
| ⬜ | x86 filesystem ABI: use the native 64-byte RBF directory records with 44-byte names and PCF DOS records; make directory traversal file-manager-aware | afoe |  |
| ⬜ | x86 networking: implement socket and netdb bindings; RPC transport remains deferred (common memory XDR is already implemented) | afoe |  |
| ⬜ | x86 Q9-Tools: turn the object inventory and diagnostic links into fully linked native commands; port available sources, implement missing command sources, then add x86 build/start/function status | afoe |  |
| ⬜ | x86 SDK integration: install the native library and command set in the pure x86 image and validate the full build/link/boot path | afoe |  |
| ⬜ | QCC x86 backend: address initializers in data (`&v`, `&t[i]`, structure fields; bug 34 on x86) |  |  |
| ⬜ | x86 CLib: validate internal variadic calling convention and formatting adapters; add floating-point arithmetic support | afoe | Q9-QCC #96 |
| ✅ | SYSTEM: compile x86 `free` with integer arithmetic and fix x86 `procs` structure name | afoe | Q9-Tools #29 |
| ⬜ | `free`: implement and validate x86 `_os9_gs_free` / file-manager status support | afoe | |
| ⬜ | `pwd`: determine and implement a verified x86 current-directory query | afoe | |
| ⬜ | Rebuild and validate affected tools on 68k and ARM64, including target execution | afoe | |

## Repository cleanup (agreed with Boisy, 2026-12-11)

Before further QCC work the repositories get clear responsibilities without duplicate
implementations: Q9-OS holds the system (kernel, managers, drivers), Q9-Tools every command,
Q9-Flux every emulator.

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ✅ | `REPO-1` Q9-OS: one common kernel. Decided: Boisy's common kernel of #86 on `main` (with ESP32 and RV64). The branch `common-Kernel` was checked against `main`: its 30 commits rewire 68k, x86 and ARM64 onto shared helpers without new functions, its four fixes concern only its own new helpers, so nothing of it is missing on `main`; archived as a tag, branch removed | afoe | Q9-OS #86, tag `archive/common-Kernel-2026-12-07` |
| ⬜ | `REPO-4` Host tests for the shared kernel of `main` (`kernel_common` has two tests); the test suite of the archived `common-Kernel` serves as a model | afoe |  |
| ✅ | `REPO-5` USB host: Boisy's branch `feature/usb-host` checked. Its xHCI stack, bus core and HID keyboard are on `main` since #75 (Pi 400 driver `usbhost`); its missing host tests are taken over. Its QEMU USB console uses the old driver model and is not taken over | afoe | Q9-OS #75, #87 |
| ⬜ | `REPO-6` QEMU `virt` USB keyboard as a driver in the current model (descriptor bindings, driver instances, like `usbhost` on the Pi 400), so that USB input can be tested without hardware | Boisy, afoe |  |
| ⬜ | `REPO-2` All system commands in Q9-Tools with shared sources across the architectures: merge the shared ports (`ports/common`, `esp32`, `riscv64`, `x86`), then move the commands of Q9-OS `cmds/` that are ordinary commands | Boisy, afoe | Q9-Tools #32 (open) |
| ⬜ | `REPO-3` Emulator code into Q9-Flux: inventory first (Q9-OS has QEMU/Musashi start scripts and emulator tests, e.g. `kernel/kernel_x86/run_qemu_*.sh`, `ioman/tests/q9ioman_68k_emutest.*`, `tools/image/x86/run_x86_qemu.sh`), then move what belongs to the emulators | afoe |  |

## New target systems and compilers

qmake names a configuration with three letters: build workstation, compiler, target system
(Q9-Make README). The workstations stay as they are. New target systems: `E` = Q9 XTENSA (Xtensa
LX6), `Y` = Q9 RV64; the existing `V` (`Q9 RISCV`, in fact RISC-V 32) is renamed Q9 RV32. The
compiler letters stay generic (`G` = GCC, `C` = Clang, `Q` = QCC); the target block selects the
program, for example `[target: GCC Q9 XTENSA]` the Espressif `xtensa-esp32-elf-gcc`. Resulting
configurations, for example `AGE`, `AGY`, `ACY`, `AGV`, `AQV`, `ACP`, `ACM`; the other
workstations follow from the blocks. Teensy 4.1 (Cortex-M7) is left out until an emulator exists.

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ⬜ | `TGT-1` Merge Q9-Tools #32: Q9-OS `main` already builds ESP32 and RV64 commands from `Q9-Tools/ports/esp32`, `ports/riscv64` and `ports/common`, which exist only in that PR (same task as `REPO-2`) | Boisy, afoe | Q9-Tools #32 (open) |
| ⬜ | `TGT-2` qmake: system letters `E` = Q9 XTENSA (renamed from Q9 ESP32, Q9-QCC #110), `Y` = Q9 RV64, `V` renamed Q9 RV32 (`qmake.conf`, `qmake.blocks.conf`, README tables, `tests/blocks_test.sh`); the block form is now `qmake.conf` | afoe | Q9-QCC #100, Q9SDK #67 (open) |
| ⬜ | `TGT-3` qmake: target blocks `[target: GCC Q9 XTENSA]`, `[target: GCC Q9 RV64]`, `[target: GCC Q9 RV32]` (`riscv64-elf-gcc` serves both), `[target: Clang Q9 X86]`, `[target: Clang Q9 ARM64]`, `[target: Clang Q9 RV64]`; tool paths from the local configuration, not from the repository | afoe |  |
| ⬜ | `TGT-4` qmake: pattern sections in q9makefiles (for example `[target: * Q9 *]`), then collapse the identical per-configuration sections of the 110 Q9-Tools q9makefiles (`SYSTEM/free` has 16). Done for QCC: 84 files, 1520 → 790 sections, 68k build byte-identical; NATIVE/CROSS and 22 files with different sections stay explicit | afoe | Q9-QCC #100, Q9-Tools #33, Q9SDK #67 (open) |
| ⬜ | `TGT-5` Compiler wrapper per target with the command line of `qcc` (`-o module`, `-I`, `-c`, `--stack`): compile with the port runtime, link, package the ELF file as a Q9 module (from `kernel_riscv64/build_modules.py` and `kernel_esp32/modules.py`); placed beside the ports in Q9-Tools | afoe |  |
| ⬜ | `TGT-6` Stack and data sizes from `ports/*/commands.json` into the q9makefiles, then remove the manifests | afoe |  |
| ⬜ | `TGT-7` Q9-OS: the ESP32, RV64 and x86 image builds take the commands from the qmake output of Q9-Tools instead of compiling them | afoe, Boisy |  |
| ⬜ | `TGT-8` Port scripts: one naming scheme for the tool variables (today `Q9X_CC`, `Q9R_CC`, `Q9E_CC`, `Q9A_…`), one place for the DriveWire server (ARM64 and RV64 look in different directories), RV64 accepts the Homebrew name `riscv64-elf-gcc` | afoe |  |
| ✅ | Installer step 1: menu (Kconfig/Kconfiglib) with host system, level (try/development/SDK), targets with emulator, cross systems by host, Q9 native, Microware path, extras; `q9install.sh menuconfig/defconfig/summary`, profiles, package table per host, tests; concept `DOC/07_installer.md`; start script `q9get.sh` (one-liner with curl, no Git), Python 3 set up after asking (apt-get/dnf/zypper/pacman/apk/brew) | afoe | Q9SDK #96 |
| ✅ | Installer environment: `q9install.sh env` (also `q9setup.sh env`, run after the menu) enters `q9env.sh` into the shell start file and the settings of the choice (Homebrew llvm, Microware `MWOS_HOST`/XCC) into `~/.config/q9/env.sh`, each as a marked block, `--remove`; `q9env.sh` 0.11 `Q9ENV_QUIET` | afoe | Q9SDK #97 |
| ✅ | Installer menu explained: help text on every line (`?`), a sentence atop every section, key hints in plain words (`installer/q9menu.py`), a note before the menu; one-liner with `apt update` first | afoe | Q9SDK #98 |
| ✅ | Installer: development computers as multiple choice – this computer native (always included), others "prepared for" (Q9 tools in `DEVTOOLS/<computer>/BIN`); summary "This computer … (native)", "Prepared for"; plan step `prepare` | afoe | Q9SDK #99 |
| ✅ | Installer: "Development computers (DEVTOOLS)" – this computer first as native OS, fixed (-*-); after a gap the cross-development DEVTOOLS for other computers, none ticked; menu without "(NEW)" marks | afoe | Q9SDK (this PR) |
| ✅ | The command `q9` (`installer/q9.sh`; launcher in `<installation folder>/bin`, entered into PATH by `env`): menu, summary, install, doctor, setup, emu, update, env, sdk, help | afoe | Q9SDK (this PR) |
| ⬜ | Installer steps 2–6: `q9doctor.sh --config`, `q9setup.sh apply`, ready-made way (first release, download, `EMU/`), start script for users without the SDK, further hosts (`DOC/07_installer.md`, 7) | afoe |  |
| ⬜ | `TGT-9` Workstation setup: Espressif toolchain, Espressif QEMU (`-M esp32`; Homebrew QEMU has none), `esptool`, `riscv64-elf-gcc`, DriveWire server; checked by `q9doctor.sh`, installed by `q9setup.sh` | afoe |  |
| ⬜ | `TGT-10` RV32 kernel port: 32-bit kernel family (`kernel_common` like x86 and ESP32), CPU adapter after the RV64 port, QEMU `virt` (`qemu-system-riscv32`) | afoe |  |
| ⬜ | `TGT-11` Q9-Tools for RV32 with GCC and with QCC (`AGV`/`AQV`) as a cross-check of the QCC RV32 back end | afoe |  |
| ⬜ | `TGT-12` One tool chain: clang and `ld.lld` (one LLVM serves ARM, AArch64, RISC-V 32/64, x86) for every port except 68K (QCC) and the classic ESP32 (Xtensa: Espressif GCC, no Xtensa in LLVM); goal set on 2026-12-16 | afoe |  |
| ⬜ | `TGT-13` ARM32 (Pi Zero) to clang: clang lacks GCC's `-msingle-pic-base -mpic-register=r9`; the module format moves from the r9 GOT (`R_ARM_GOT_BREL`) to RWPI (`-frwpi`, r9 static base, `R_ARM_SBREL32`) in `pack_module.py` and the program packers; own `__aeabi_*` division helpers instead of `-lgcc`; llvm-objcopy/nm/size; test in QEMU `raspi0` and on a Pi Zero; agree with Boisy. Until then the BSP `ARM32/PIZERO` builds with the Arm GNU Toolchain (GCC); clang targets ARM1176 and `-frwpi` gives `R_ARM_SBREL32` (checked) | Boisy, afoe |  |
| ⬜ | `TGT-14` RV64 to clang (`--target=riscv64`, `ld.lld` already used); then `riscv64-elf-gcc` is no longer needed | afoe |  |

## Distributions (DOC/05_ports.md)

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ✅ | Chapter 5: ports, BSP, distributions, layers MIN/DEV/SDK, output in `Q9_DIST` | afoe | Q9SDK #69 |
| ✅ | BSPs `ARM64/PI400`, `ARM64/VIRT`, levels above the ports, `start`/`test` (qmake 0.31 `INTERACTIVE`) | afoe | Q9SDK #70–#73, Q9-QCC #109 |
| ✅ | BSPs `RV64/VIRT`, `X86/PC` (first with `media`), `XTENSA/ESP32` | afoe | Q9SDK #74, #75, Q9-OS #112 |
| ✅ | Layer `DEV` (compiler, libraries, headers): ARM64, then 68K (`qmake dev` in `Q9/68K`, test compiles natively on CB030) | afoe | Q9SDK (this PR) |
| ⬜ | Layer `SDK` (sources) | afoe |  |
| ✅ | `DEVTOOLS/q9makefile` with the add-on package `flux` (QEMU with Q9 devices, ARM64 launchers, Q9-Flux-68k), `install` into `DEVTOOLS/<host>/BIN` | afoe | Q9SDK (this PR), Q9-Flux #11 |
| ✅ | Add-on package `drivewire` (DriveWire server for RV64 and DriveWire drives), built from the submodule `SRC/DriveWire` (fork Q9-Forge/DriveWire of Boisy Pitre's DrPitre/DriveWire); licence file still to be agreed with Boisy | afoe | Q9SDK #82, #86 |
| ✅ | Self-contained `flux`: every library the programs load (46, recursively, plus SDL3 for `sdl2-compat`) in `lib/` with rewritten load paths (`DEVTOOLS/q9bundle.py`), signed ad hoc; no Homebrew needed to run it | afoe | Q9SDK (this PR) |
| ✅ | Slimmer `flux`: QEMU configured with only what flux uses (cocoa, pixman, capstone, slirp); 46 → 9 libraries, `lib/` 39 → 12 MB, ZIP 21 → 9 MB; reconfigured when `QEMU_OPTIONS` change | afoe | Q9SDK (this PR) |
| ⬜ | `Q9-Flux-PI400/tests/flux_q9_arm64_test.py` waits for the old prompt `q9> ` (now `q9$ `) and fails before its RAM checks | afoe |  |
| ✅ | `q9emu`: one launcher for all emulators; lists the installed emulators without arguments | afoe | Q9SDK #83, Q9-Flux #13 (`--q9-info`) |
| ✅ | `qmake release -DVERSION=x.y.z`: checks the ZIP files of `qmake all` against the version and the checkout, writes `RELEASE/<version>` (SHA256SUMS, NOTES.md); `-DRELEASE_MODE=draft` tags and creates a draft GitHub release in Q9SDK | afoe | Q9SDK (this PR) |
| ✅ | BSP `68K/CB030`: own start-up code (Q9-Boot) instead of the Microware ROM, built with qr68k/ql68k `-r=FE000000` (q9sh 68k build, raw ROM output above `$80000000`, memory map); MIN layer, `media`, `run.sh`, `test` in Q9-Flux-68k | afoe | Q9-QCC #111, #112, #114, Q9-OS #114, #117, Q9-Boot #1, #2, Q9SDK (this PR) |
| ✅ | `68K/CB030`: kernel_68k built with QCC instead of the Microware tool chain (`boot` without Wine/MWOS); full kernel regression 21/21 | afoe | Q9-QCC #115, #116, Q9-OS #119, Q9SDK (this PR) |
| ✅ | `68K/CB030`: RAM size detection (1 to 256 MB, kernel above 16 MB), boot from CF (boot file in LSN 0, `rbf create --boot`), map output in `ql68k`, kernel build without the reference tool chain | afoe | Q9-QCC #117, Q9-OS #120, #121, Q9-Boot #3, Q9-Tools #51 |
| ✅ | `68K/CB030`: the image carries `/dd/OS9Boot` as boot file, `media` enters it, `test` checks the boot from CF (`boot_dist.py --boot-text`) | afoe | Q9-OS (image boot file), Q9SDK (this PR) |
| ⬜ | `68K/CB030`: test on the real board (baud rate, missing RAM, CF in 8-bit mode) | afoe |  |
| ✅ | `ARM64/PI400` in the emulator: Q9-Flux Pi 400 model (QEMU `raspi4b,pi400=on`: SD card in EMMC2, firmware GPIO properties, PCIe root complex with VL805 xHCI and keyboard, device tree), `fat` SD image tool, BSP `media` (`sd.img`), `run.sh`, `start`, `test` | afoe | Q9-Flux #15, Q9-Tools #52, Q9SDK (this PR) |
| ✅ | BSP `ARM32/ARM1176/PIZERO` with Boisy's GCC build (Arm GNU Toolchain 16.2.Rel1; `iso2kr` needs `-Wno-old-style-definition`): boot, min, media, dist, zip, `run.sh`, start, test in the Pi Zero model of Q9-Flux (`flux-pizero`, QEMU raspi0, `qemu-system-arm` in flux); Boisy's suite `kernel/ports/arm32/test.py` passes in both layouts | afoe | Q9-OS #113, Q9-Tools #53, Q9-Flux #17, Q9SDK (this PR) |
| ⬜ | Planned ports: `68K/68EN360/VINCULUM`, `68K/68000/TINY68K`, RV32 board, `X86/N100/RJ44` | afoe |  |

## Object inspection and libraries (all architectures)

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ✅ | `ident`: ELF32/ELF64 class, byte order, type and machine identification; x64, RISC-V 32/64 and other machine names | afoe | Q9-Tools #29 |
| ✅ | Shared ROF member reader and initial `rdump`: list concatenated members and section sizes, with malformed-input checks | afoe | Q9-Tools #29 |
| ⬜ | `ident`: support additional OS-9 module variants (including ColdFire and H8) using verified specifications or sample files | afoe | |
| ⬜ | `ident` and `rdump`: verify all three target builds and execution; validate ARM64 ROF inspection on target | afoe | Q9-Tools #29 |
| ⬜ | `rdump`: display symbols, references and relocations; support indexed LIB-GEN archives and additional verified ROF variants | afoe | |
| ⬜ | Library manager: list, create, add, replace, extract and remove members; define and validate indexed-library support | afoe | |
| ⬜ | Q9SDK: update Q9-QCC and Q9-Tools submodule references to include merged work and verify SDK build | afoe | Q9-QCC #96, Q9-Tools #29 |

## C conformance (from the QCC review of 2026-12-09)

Source: `QCC_REVIEW_261209.md` (static review of `qcir`/`qcpp`). The claims were checked
against `qcir` at Q9-QCC 4bdfc38. Corrections to the review: bit-fields are implemented
(`BFLOAD`/`BFSTORE` in the IR), `p->n->v`, `a.b->c`, `a.b.c` and `s->m[i][j]` are generated
correctly, flexible array members are already checked, and
`_Generic` and `u"..."`/`U"..."` belong to C11, not C99. Bug numbers refer to
`docs/KNOWN_BUGS.md` in Q9-QCC. The annotated review with links to these task IDs is
`docs/QCC_REVIEW_261209.md` in Q9-QCC. Priority: **H** high, **M** medium, **L** low.

### QCC (tool chain, diagnostics, back ends)

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ⬜ | `QCC-1` **H** C89/C99 conformance suite: one feature test per language clause plus negative tests with the expected message, run on 68k, x86 and ARM64 |  |  |
| ⬜ | `QCC-2` **H** Silent `FAIL`: syntax errors name the construct or the expected token, not only the place (bug 12 and the review checks below) |  |  |
| ⬜ | `QCC-3` **H** Cross-back-end ABI test: function pointers, structure returns, 64-bit parameters and results on 68k, x86 and ARM64 |  |  |
| ⬜ | `QCC-4` **M** Pointer cast to `long long` on 68k and x86 (bug 31; ARM64 has P2Q/Q2P) |  |  |
| ⬜ | `QCC-5` **M** Remaining fixed limits: 255 structures/signatures, identifier and literal lengths, array dimensions, `qcpp` macro and argument nesting |  |  |
| ⬜ | `QCC-6` **M** `qcpp`: `-Dx=a+b` without a second lexer pass, prescan beyond the argument boundary, line numbers across some include combinations |  |  |
| ⬜ | `QCC-7` **L** Warnings in the generated `qcc_p.c` (incompatible `realloc` declaration, pointer plus string) fixed in the generator |  |  |

### C89

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ⬜ | `C89-1` **H** Non-ASCII bytes in string and character literals: `char *s = "ä";` ends with a silent `FAIL` (found while checking the review) |  |  |
| ⬜ | `C89-2` **H** Static locals: an own internal name per function (bug 8), structures as static locals (bug 6), initializer expressions such as `static int x = 5 + 3;` (bug 12, silent) |  |  |
| ⬜ | `C89-3` **H** Indexed member chains: `o->syms[i].name`, `strcmp(o->syms[i].name, n)`, `&objs[i].syms[k]` (message), `&a[i].m[k]` (`FAIL`) (bug 29) |  |  |
| ⬜ | `C89-4` **H** Memory functions with `void *` (bug 26; same task as in "General", announce before starting) |  |  |
| ⬜ | `C89-5` **M** Structure tags: `typedef struct V V;` before the definition (bug 9), self-reference `typedef struct N { struct N *next; } N;` (bug 23) |  |  |
| ⬜ | `C89-6` **M** `++`/`--` on an indexed element of every scalar type (bug 7), `sizeof(p[i++])` (bug 11) |  |  |
| ⬜ | `C89-7` **M** Bit-fields: verify layout, signed fields and initializers on all three back ends, document the result |  |  |
| ⬜ | `C89-8` **M** Wide literals `L'a'` and `L"..."` with `wchar_t` (C89 already has them; both end with a syntax error today) |  |  |
| ⬜ | `C89-9` **L** Trigraphs in `qcpp` (for `-std=c89`/`-std=c99`; `??>` is a syntax error today) |  |  |
| ⬜ | `C89-10` **L** C89 library conformance tests (`errno`, boundary behaviour of `stdio`, `stdlib`, `string`) |  |  |
| ⬜ | `C89-11` **M** Missing C89 headers `<float.h>` and `<setjmp.h>` (`setjmp`/`longjmp` exist in the 68k library; x86 and ARM64 still to check) |  |  |

### C99

| ✓ | Task | Who | PR |
|:-:|---|---|---|
| ⬜ | `C99-1` **H** Variable-length arrays: implement (`int a[n]`, `sizeof`, `[*]` parameters, typedefs) or reject them with one clear message; today four follow-up errors appear |  |  |
| ⬜ | `C99-2` **M** Nested designated initializers, nested braces together with repeated designators |  |  |
| ⬜ | `C99-3` **M** Compound literals: nested literals, lifetime and scope, `&` in every allowed context |  |  |
| ⬜ | `C99-4` **L** Flexible array members: initialization and allocation cases (rejection in unions and before other members and `sizeof` already work) |  |  |
| ⬜ | `C99-5` **M** `inline`: C99 linkage rules (`inline` vs. `extern inline` across translation units) |  |  |
| ⬜ | `C99-6` **M** `qcpp`: `#if` arithmetic in `intmax_t` (64 bits) as C99 requires |  |  |
| ⬜ | `C99-7` **M** Library: complete `<inttypes.h>` (`strtoimax`, `imaxabs`, all `PRI`/`SCN` macros), `least`/`fast` types in `<stdint.h>`, `<iso646.h>` |  |  |
| ⬜ | `C99-8` **L** Hexadecimal floating-point literals (`0x1p-2`) in `qcir` and `printf` `%a` |  |  |
| ⬜ | `C99-9` **L** Universal character names `\uXXXX` and `\UXXXXXXXX` (after the non-ASCII task in C89) |  |  |
| ⬜ | `C99-10` **L** `restrict`: document as syntax only (the standard allows ignoring it) |  |  |
| ⬜ | `C99-11` **L** `<wchar.h>` and `<wctype.h>` (after the wide literals) |  |  |
| ⬜ | `C99-12` **L** `_Complex`, `_Imaginary`, `<complex.h>`, `<tgmath.h>` (needs the soft-float task or FPU support on every target) |  |  |
| ⏸ | C11 (`_Generic`, `_Static_assert`, `_Alignas`, `_Alignof`, `_Atomic`, `_Noreturn`, `u"..."`): only after the C99 baseline |  |  |
