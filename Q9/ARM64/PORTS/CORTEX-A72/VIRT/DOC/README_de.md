# Q9 ARM64 in QEMU (VIRT)

English version: [README.md](README.md)

Q9 ist ein kleines Echtzeit-Multitasking-System. Diese Distribution startet
Q9 ARM64 in QEMU auf einem Mac- oder Linux-Rechner; `/dd` ist dabei
ein gewöhnlicher Ordner auf diesem Rechner.

## Inhalt

| Teil | Dateien |
|---|---|
| Boot | `q9boot.elf` (Lader, Kernel und Systemmodule) |
| Start | `run.sh` |
| Schicht MIN | `init.mod`, `CMDS` (Befehle), `SCRIPTS` (Prozeduren) |
| Prüfung | `SHA256SUMS`, `BUILD.txt` (Version und Commits der Quellen) |

Die entpackte ZIP-Datei ist selbst `/dd`. Die Schicht `DEV`
(`q9-arm64-dev-<version>.zip`: Compiler, Bibliotheken, Header) und die
Schicht `SDK` (`q9-sdk-<version>.zip`: Quellen) werden in denselben Ordner
entpackt.

## Was man braucht

Das Zusatzpaket `q9-flux-<host>-<version>.zip` für den eigenen Rechner: QEMU
mit dem Q9-Gerät für Host-Ordner und den Starter `flux-q9-arm64`. Einem QEMU
aus der Paketverwaltung fehlt dieses Gerät.

Installation und Start: [INSTALL_de.md](INSTALL_de.md).

## Quellcode

Das SDK klonen (`git clone --recurse-submodules` des Repos `Q9SDK`) oder die
Schicht `SDK` in diesen Ordner entpacken.
