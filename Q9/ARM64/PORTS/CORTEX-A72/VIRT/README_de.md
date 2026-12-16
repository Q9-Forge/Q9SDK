# BSP VIRT (ARM64, Cortex-A72, Emulator-Port)

English version: [README.md](README.md)

Board Support Package der QEMU-Maschine `virt` (siehe `DOC/05_ports_de.md`).
Es enthält keinen Quellcode: Das `q9makefile` beschreibt den Rechner
(`PORT_*`) und baut die Distribution aus `SRC/Q9-OS` (`kernel/ports/arm64`
mit `Q9A_DHF=1`) und `SRC/Q9-Tools`. `RUN/run.sh` ist das Startskript der
Distribution.

`/dd` ist ein Verzeichnis auf dem Host, erreichbar über das Q9-Gerät
`q9-dhf`. Dieses Gerät hat nur das QEMU aus dem Zusatzpaket `flux`
(`Q9-Flux/Q9-Flux-PI400`), nicht ein QEMU aus der Paketverwaltung.

## Bauen und starten

```sh
cd $Q9SDK/Q9/ARM64/PORTS/CORTEX-A72/VIRT
qmake                      # Übersicht der Ziele
qmake all                  # Distribution und ZIP-Datei
Q9_FLUX=/pfad/zu/Q9-Flux $Q9SDK/../Q9-Dist/ARM64/VIRT/RUN/run.sh
```

Die Variablen `Q9_OS`, `Q9_TOOLS`, `Q9_DIST` und `VERSION` gelten wie im BSP
`PI400`.

## Ziele

| Ziel | Ergebnis |
|---|---|
| `help` (ohne Ziel) | Übersicht |
| `boot` | baut Lader, Kernel und Systemmodule; `q9boot.elf` nach `BOOT/` |
| `min` | Schicht MIN nach `MEDIA/MIN/` (`init.mod`, `CMDS`, `SCRIPTS`) |
| `dist` | dazu `RUN/run.sh`, README, INSTALL, `SHA256SUMS`, `BUILD.txt` |
| `zip` / `all` | ZIP-Datei; ihre Wurzel ist `/dd` mit `q9boot.elf` und `run.sh` |
| `start` | startet die Distribution im Emulator, direkt am Terminal (braucht qmake 0.31) |
| `test` | startet eine Kopie der Distribution ohne Bediener und prüft Prompt, `dir`, `mdir`, `echo` (`tests/boot_dist.py`) |
| `clean` | löscht Arbeitsordner, Distribution und ZIP-Datei |

## Startskript

`run.sh` läuft im entpackten ZIP (das Verzeichnis selbst ist `/dd`) und im
Ordner der Distribution (`RUN/` neben `BOOT/` und `MEDIA/MIN/`). Es sucht den
Starter `flux-q9-arm64` in dieser Reihenfolge: `EMU/` neben der Distribution,
`$Q9SDK/DEVTOOLS/<host>/BIN`, `$Q9_FLUX/Q9-Flux-PI400/bin`, `PATH`. Weitere
Argumente gehen an den Starter, etwa `--memory 512M` oder `--readonly`.

## Ausgabe

```
$(Q9_DIST)/ARM64/VIRT/
├── BOOT/          q9boot.elf
├── MEDIA/MIN/     init.mod, CMDS, SCRIPTS
├── RUN/           run.sh
├── README*.md, INSTALL*.md (aus DOC/), SHA256SUMS, BUILD.txt
$(Q9_DIST)/ZIP/q9-arm64-virt-min-<version>.zip   /dd-Wurzel mit q9boot.elf und run.sh
```
