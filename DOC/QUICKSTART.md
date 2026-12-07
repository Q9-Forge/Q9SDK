# Q9 SDK Quickstart

German version: [QUICKSTART_de.md](QUICKSTART_de.md)

Get a working Q9 development environment on macOS or Linux and boot Q9 on all three CPU architectures (x86, ARM64, 68k).

## 1. Prerequisites

### macOS (Apple Silicon / Intel)
```sh
xcode-select --install
brew install llvm lld qemu python3 expect
```

### Linux (Debian / Ubuntu)
```sh
sudo apt-get update
sudo apt-get install build-essential clang lld llvm python3 git qemu-system-x86 qemu-system-arm expect
```

## 2. Load the SDK Environment and Run Doctor

```sh
cd Q9SDK
. ./q9env.sh
./q9doctor.sh
```

If your Q9 repositories (`Q9-OS`, `Q9-QCC`, `Q9-Tools`, `Q9-Flux`) live in a shared sibling directory instead of `Q9SDK/SRC/`, pass `--repos-dir`:

```sh
./q9doctor.sh --repos-dir /path/to/Q9-Forge
```

## 3. Build Host DEVTOOLS

Preview all build steps first with `--dry-run`, then build `qmake`, the `Q9-QCC` 68k and ARM64 host toolchains (including `qirarm64`, `qoarm64`, `qrarm64`, `qlarm64`), and host utilities (`iso2kr`, `kr2iso`, `xiz`) into `$Q9SDK/DEVTOOLS/$Q9_HOSTDIR/BIN/`:

```sh
./q9setup.sh --dry-run devtools
./q9setup.sh devtools
```

## 4. Build and Boot Q9 on All Three CPUs

### x86 (100% pure Q9 image in QEMU, zero third-party binaries)
```sh
# Build kernel_x86 + 23 Q9 boot modules + 2 MiB RBF IDE disk.img into $Q9SDK/DIST/x86/
./q9setup.sh x86

# Boot interactively in qemu-system-i386 (exit QEMU with Ctrl-A X)
./q9setup.sh run-x86

# Or run the automated 42-check QEMU smoke test
./q9setup.sh test-x86
```

### ARM64 (QEMU virt / Raspberry Pi 400)
```sh
# Boot the ARM64 Q9 image read-only with Q9-Flux-PI400
Q9_FLUX_PI400=/path/to/Q9-Flux/Q9-Flux-PI400 \
  "$Q9_FLUX_PI400/bin/flux-q9-arm64" \
  --root "$Q9SDK/DIST/ARM64/Pi400/DD" \
  --image "$Q9SDK/DIST/ARM64/Pi400/q9boot.elf" \
  --readonly
```

### 68k (Q9-Flux-68k emulator + cross-build)
```sh
# Cross-build a 68k tool using qmake profile AQQ (macOS ARM64) or LQQ (Linux x86_64)
. ./q9env.sh AQQ
cd /path/to/Q9-Tools/SYSTEM/echo
qmake -P "$Q9_CONFIG" all

# Run the automated Q9-Tools test suite (host, 68k, ARM64)
cd /path/to/Q9-Tools
sh tools/tests/run_tool_tests.sh --target all
```

## 5. Run SDK Quick Checks

```sh
./q9setup.sh test
```
