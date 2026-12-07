# Q9-SDK Schnellstart (Quickstart)

English version: [QUICKSTART.md](QUICKSTART.md)

Diese Anleitung führt Schritt für Schritt von einem frischen macOS- oder Linux-Rechner zu einer geprüften Q9-Entwicklungsumgebung und einem laufenden Q9-System auf allen drei CPU-Architekturen (**x86**, **ARM64** und **68k**).

## 1. Voraussetzungen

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

## 2. Umgebung laden & Rechner prüfen

```sh
cd Q9SDK
. ./q9env.sh
./q9doctor.sh
```

`q9doctor.sh` meldet übersichtlich mit `[OK]`, `[WARN]` und `[MISS]` die erkannte Host-Plattform, vorhandene Build-/Emulationswerkzeuge, Repositories, Host-DEVTOOLS und bootfähige Ziel-Images.

Liegen die Q9-Repositories (`Q9-OS`, `Q9-QCC`, `Q9-Tools`, `Q9-Flux`) nebeneinander statt unter `Q9SDK/SRC/`, kann das Elternverzeichnis explizit angegeben werden:

```sh
./q9doctor.sh --repos-dir /pfad/zu/Q9-Forge
```

## 3. Host-DEVTOOLS bauen

Alle Befehle lassen sich zuerst risikofrei mit `--dry-run` anzeigen. Danach baut `q9setup.sh devtools` `qmake`, die `Q9-QCC`-68k- und ARM64-Host-Toolchains (inkl. `qirarm64`, `qoarm64`, `qrarm64`, `qlarm64`) sowie die Host-Werkzeuge (`iso2kr`, `kr2iso`, `xiz`) nach `$Q9SDK/DEVTOOLS/$Q9_HOSTDIR/BIN/`:

```sh
./q9setup.sh --dry-run devtools
./q9setup.sh devtools
```

## 4. Erstes Q9-System starten & testen (alle 3 CPUs)

### x86 (sofort 100 % eigenständig in QEMU, 0 Fremd-Binaries)
```sh
# Baut kernel_x86 + 23 Q9-Bootmodule + 2-MiB-RBF-IDE-Disk nach $Q9SDK/DIST/x86/
./q9setup.sh x86

# Interaktiv in qemu-system-i386 booten (QEMU beenden mit Strg-A X)
./q9setup.sh run-x86

# Automatisierter 42-Punkte-QEMU-Smoke-Test (Startup, q9sh, Pipes, RBF-Disk, login/tsmon)
./q9setup.sh test-x86
```

### ARM64 (QEMU virt / Raspberry Pi 400)
```sh
# ARM64-Q9-Image nur lesend mit Q9-Flux-PI400 starten
Q9_FLUX_PI400=/pfad/zu/Q9-Flux/Q9-Flux-PI400 \
  "$Q9_FLUX_PI400/bin/flux-q9-arm64" \
  --root "$Q9SDK/DIST/ARM64/Pi400/DD" \
  --image "$Q9SDK/DIST/ARM64/Pi400/q9boot.elf" \
  --readonly
```

### 68k (Q9-Flux-68k-Emulator & Cross-Build)
```sh
# 68k-Werkzeug mit qmake-Profil AQQ (macOS ARM64) oder LQQ (Linux x86_64) bauen
. ./q9env.sh AQQ
cd /pfad/zu/Q9-Tools/SYSTEM/echo
qmake -P "$Q9_CONFIG" all

# Automatisierte Q9-Tools-Test-Suite über alle verfügbaren Ziele (Host, 68k, ARM64)
cd /pfad/zu/Q9-Tools
sh tools/tests/run_tool_tests.sh --target all
```

## 5. SDK-Schnelltests ausführen

```sh
./q9setup.sh test
```
