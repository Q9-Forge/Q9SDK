# BSP PI400 (ARM64, Cortex-A72)

English version: [README.md](README.md)

Board Support Package des Raspberry Pi 400 (siehe `DOC/05_ports_de.md`). Es
enthält keinen Quellcode: Das `q9makefile` beschreibt den Rechner (`PORT_*`)
und baut die Distribution aus `SRC/Q9-OS` (Kernel, Lader, Treiber,
`kernel/ports/arm64` mit `Q9A_BOARD=pi400`) und `SRC/Q9-Tools` (Befehle).

## Bauen

```sh
. $Q9SDK/q9env.sh          # oder export Q9SDK=/pfad/zum/Q9SDK
cd $Q9SDK/Q9/ARM64/PORTS/CORTEX-A72/PI400
qmake                      # Übersicht der Ziele
qmake all                  # Distribution und ZIP-Datei
```

Gebraucht werden Clang, `ld.lld` und die LLVM-Werkzeuge (`llvm-objcopy` …),
`python3` und `zip`.

| Variable | Voreinstellung | Bedeutung |
|---|---|---|
| `Q9_OS` | `$(Q9SDK)/SRC/Q9-OS` | Arbeitskopie von Q9-OS |
| `Q9_TOOLS` | `$(Q9SDK)/SRC/Q9-Tools` | Arbeitskopie von Q9-Tools |
| `Q9_DIST` | `$(Q9SDK)/../Q9-Dist` | Wurzel der Ausgabe, nie im SDK |
| `VERSION` | `dev` | Version im ZIP-Namen und in `BUILD.txt` |

Beispiel mit Arbeitskopien neben dem SDK:
`qmake -DQ9_OS=/pfad/zu/Q9-OS -DVERSION=0.1 all`. Pfade relativ zu diesem
Ordner funktionieren nicht; bitte absolute Pfade angeben.

## Ziele

| Ziel | Ergebnis |
|---|---|
| `help` (ohne Ziel) | Übersicht |
| `boot` | baut Lader, Kernel und Bootfile und legt die Boot-Dateien nach `BOOT/` |
| `min` | Schicht MIN nach `MEDIA/MIN/`; prüft, dass kein Name in BOOT und MIN zugleich vorkommt |
| `dist` | dazu README, INSTALL, `SHA256SUMS` und `BUILD.txt` (Commit von Q9-OS, Q9-Tools, Q9SDK) |
| `zip` / `all` | ZIP-Datei mit BOOT und MIN als Wurzel der SD-Karte |
| `start`, `test` | für diesen Port gibt es noch keinen Emulator; `test` wird übersprungen |
| `clean` | löscht Arbeitsordner, Distribution und ZIP-Datei |

## Ausgabe

```
$(Q9_DIST)/ARM64/PI400/
├── BOOT/          q9pi400.img, q9boot, tryboot.txt, install-tryboot.sh
├── MEDIA/MIN/     startup, CMDS, SCRIPTS, SYS
├── README*.md, INSTALL*.md (aus DOC/), SHA256SUMS, BUILD.txt
$(Q9_DIST)/ZIP/q9-arm64-pi400-min-<version>.zip   BOOT + MIN als Wurzel der SD-Karte
```

Der Arbeitsordner des Baus ist `$(Q9_DIST)/.work/ARM64/PI400`.

Die SD-Karte ist ein FAT32-Verzeichnis; der Port braucht deshalb kein Ziel
`media`. Die Texte der Distribution stehen in `DOC/`.
