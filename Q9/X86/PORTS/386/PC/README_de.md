# BSP PC (X86, 386)

English version: [README.md](README.md)

Board Support Package eines PCs mit Legacy-BIOS und x86-Prozessor ab dem 80386
(siehe `DOC/05_ports_de.md`); QEMU bildet ihn mit der Maschine `pc` nach. Es
enthält keinen Quellcode: Das `q9makefile` beschreibt den Rechner (`PORT_*`)
und baut die Distribution aus `SRC/Q9-OS`
(`tools/image/x86/mk_x86_image.sh`) und `SRC/Q9-Tools`.

Es ist das erste BSP mit dem Ziel `media`: Die RBF-Platte `disk.img` entsteht
aus `q9boot` und der Schicht MIN mit dem Werkzeug `rbf` aus Q9-Tools (Variablen
`RBF` und `DISK_SIZE`, Voreinstellung 16M).

```sh
cd $Q9SDK/Q9/X86/PORTS/386/PC
qmake                      # Übersicht der Ziele
qmake all                  # Distribution und ZIP-Datei
qmake test                 # Kopie in QEMU starten und prüfen
qmake start                # am Terminal starten
```

## Ziele

| Ziel | Ergebnis |
|---|---|
| `help` (ohne Ziel) | Übersicht |
| `boot` | baut Lader, Kernel und Boot-Module; `q9boot.elf` und `q9boot` nach `BOOT/` |
| `min` | Schicht MIN nach `MEDIA/MIN/`: die Befehle aus `q9_commands` sowie `q9sh`, `login`, `tsmon`; `SYS/startup`, `password` und `motd` mit CR als Zeilenende |
| `media` | `MEDIA/disk.img` aus `q9boot` und MIN |
| `dist` | dazu `RUN/run.sh`, README, INSTALL, `SHA256SUMS`, `BUILD.txt` |
| `zip` / `all` | ZIP-Datei; ihre Wurzel ist `/dd` mit `q9boot.elf`, `disk.img` und `run.sh` |
| `start` | startet die Distribution in QEMU, direkt am Terminal |
| `test` | startet eine Kopie ohne Bediener und prüft Prompt, `dir`, `mdir`, `password`, `echo` |
| `clean` | löscht Arbeitsordner, Distribution und ZIP-Datei |

Gebaut wird mit Clang und `ld.lld`, gestartet mit `qemu-system-i386`.
Startmedien für echte PCs (USB-Stick) baut heute `tools/image/x86` in Q9-OS;
sie sind noch nicht Teil des BSP.
