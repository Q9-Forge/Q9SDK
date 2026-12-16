# BSP VIRT (RV64, RV64IMA, Emulator-Port)

English version: [README.md](README.md)

Board Support Package der QEMU-Maschine `virt` mit 64-Bit-RISC-V-Prozessor
(siehe `DOC/05_ports_de.md`). Es enthält keinen Quellcode: Das `q9makefile`
beschreibt den Rechner (`PORT_*`) und baut die Distribution aus `SRC/Q9-OS`
(`kernel/ports/riscv64`) und `SRC/Q9-Tools`. `RUN/run.sh` ist das Startskript
der Distribution: Es stellt `/dd` über einen DriveWire-Server bereit
(Zusatzpaket `drivewire`) und startet ein gewöhnliches `qemu-system-riscv64`.

```sh
cd $Q9SDK/Q9/RV64/PORTS/RV64IMA/VIRT
qmake                      # Übersicht der Ziele
qmake all                  # Distribution und ZIP-Datei
qmake test                 # Kopie in QEMU starten und prüfen
qmake start                # am Terminal starten
```

## Ziele

| Ziel | Ergebnis |
|---|---|
| `help` (ohne Ziel) | Übersicht |
| `boot` | baut Kernel und Boot-Module; `q9riscv64.elf` nach `BOOT/` |
| `min` | Schicht MIN nach `MEDIA/MIN/` (`CMDS`) |
| `dist` | dazu `RUN/run.sh`, README, INSTALL, `SHA256SUMS`, `BUILD.txt` |
| `zip` / `all` | ZIP-Datei; ihre Wurzel ist `/dd` mit `q9riscv64.elf` und `run.sh` |
| `start` | startet die Distribution in QEMU, direkt am Terminal |
| `test` | startet eine Kopie ohne Bediener und prüft Prompt, `dir`, `mdir`, `echo` |
| `clean` | löscht Arbeitsordner, Distribution und ZIP-Datei |

## Werkzeuge

Gebaut wird mit `riscv64-elf-gcc` und den binutils aus Homebrew sowie
`ld.lld`. Dem Homebrew-Compiler fehlen die newlib-Header; der Bau legt deshalb
eine Kopie der freistehenden Header von Q9-Tools hinter alle anderen
Include-Verzeichnisse. Eine Kopie muss es sein: Gibt man das Verzeichnis selbst
mit `-idirafter` an, ignoriert GCC das gleichlautende `-I` des Baus, und
`<process.h>` aus Q9-OS verdeckt das aus Q9-Tools.

## Startskript

`run.sh` läuft im entpackten ZIP (das Verzeichnis selbst ist `/dd`) und im
Ordner der Distribution. Es legt einen vorübergehenden RFM-Ordner an, dessen
`DD` auf `/dd` verweist, startet den DriveWire-Server darauf und danach QEMU.
`qemu-system-riscv64` und `drivewire-server` sucht es in `EMU/`, in
`$Q9SDK/DEVTOOLS/<host>/BIN` und im `PATH`, den Server zusätzlich in
`$Q9_DRIVEWIRE` (Arbeitskopie von DriveWire mit Release-Build). Der Server
kommt aus dem Zusatzpaket `drivewire` (`qmake drivewire` und `qmake install`
in `$Q9SDK/DEVTOOLS`).
