# Q9 RV64 in QEMU (VIRT)

English version: [README.md](README.md)

Q9 ist ein kleines Echtzeit-Multitasking-System. Diese Distribution startet Q9
auf einem 64-Bit-RISC-V-Rechner in QEMU, auf einem Mac- oder Linux-Rechner;
`/dd` ist ein gewöhnlicher Ordner auf diesem Rechner, den ein DriveWire-Server
bereitstellt.

| Teil | Dateien |
|---|---|
| Boot | `q9riscv64.elf` (Lader, Kernel und Boot-Module) |
| Start | `run.sh` |
| Schicht MIN | `CMDS` (Befehle) |
| Prüfung | `SHA256SUMS`, `BUILD.txt` (Version und Commits der Quellen) |

Die entpackte ZIP-Datei ist selbst `/dd`; spätere Schichten (`SDK`) werden in
denselben Ordner entpackt. Für Q9 RV64 gibt es noch keinen Compiler und damit
keine Schicht `DEV`.

## Was man braucht

- `qemu-system-riscv64` (z. B. `brew install qemu`, `apt install qemu-system-misc`)
- das Zusatzpaket `q9-drivewire-<host>-<version>.zip` (DriveWire-Server)

Installation und Start: [INSTALL_de.md](INSTALL_de.md). Quellcode: das Repo
`Q9SDK` mit `git clone --recurse-submodules` klonen.
