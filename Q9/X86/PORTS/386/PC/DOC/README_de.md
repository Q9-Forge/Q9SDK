# Q9 für PCs (X86 PC)

English version: [README.md](README.md)

Q9 ist ein kleines Echtzeit-Multitasking-System. Diese Distribution startet Q9
auf einem PC mit Legacy-BIOS und einem x86-Prozessor ab dem 80386; vorerst
wird sie in QEMU (Maschine `pc`) auf einem Mac- oder Linux-Rechner gestartet.

| Teil | Dateien |
|---|---|
| Boot | `q9boot.elf` (Multiboot-Lader), `q9boot` (Kernel und Boot-Module) |
| Platte | `disk.img` (RBF-Platte mit `q9boot` und der Schicht MIN, 16 MiB) |
| Start | `run.sh` |
| Schicht MIN | `CMDS` (Befehle), `SYS` (startup, password, motd) |
| Prüfung | `SHA256SUMS`, `BUILD.txt` (Version und Commits der Quellen) |

`CMDS` und `SYS` liegen zusätzlich als Dateien bei. So lassen sich spätere
Schichten dazulegen und mit dem Werkzeug `rbf` aus Q9-Tools eine neue
`disk.img` schreiben. Für Q9 x86 gibt es noch keinen Compiler und damit keine
Schicht `DEV`.

## Was man braucht

`qemu-system-i386` (z. B. `brew install qemu`, `apt install qemu-system-x86`).

Installation und Start: [INSTALL_de.md](INSTALL_de.md). Quellcode: das Repo
`Q9SDK` mit `git clone --recurse-submodules` klonen.
