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
| `Q9_TOOLS` | `$(Q9SDK)/SRC/Q9-Tools` | Arbeitskopie von Q9-Tools (Befehle, `fat` für das SD-Abbild) |
| `Q9_FLUX` | `$(Q9SDK)/SRC/Q9-Flux` | Arbeitskopie von Q9-Flux (Pi-400-Test) |
| `SD_SIZE` | `4G` | Größe von `sd.img`; Q9 braucht SDHC (QEMU: größer als 2G, Zweierpotenz) |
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
| `media` | SD-Karten-Abbild `MEDIA/sd.img` (FAT32, sparse) mit BOOT und MIN, gebaut mit Q9-Tools `fat` |
| `dist` | dazu `RUN/run.sh`, README, INSTALL, `SHA256SUMS` und `BUILD.txt` (Commit von Q9-OS, Q9-Tools, Q9SDK) |
| `zip` / `all` | ZIP-Datei mit BOOT und MIN als Wurzel der SD-Karte und `run.sh` (ohne `sd.img`) |
| `start` | startet die Distribution im Pi-400-Modell von Q9-Flux (Fenster) |
| `test` | bootet ohne Fenster und prüft Prompt und Tastatur; übersprungen, wenn dem installierten QEMU das Modell fehlt |
| `clean` | löscht Arbeitsordner, Distribution und ZIP-Datei |

## Ausgabe

```
$(Q9_DIST)/ARM64/PI400/
├── BOOT/          q9pi400.img, q9boot, tryboot.txt, install-tryboot.sh
├── MEDIA/MIN/     startup, CMDS, SCRIPTS, SYS
├── MEDIA/sd.img   SD-Karten-Abbild (FAT32, sparse) mit BOOT + MIN, für den Emulator
├── RUN/run.sh     startet das Pi-400-Modell von Q9-Flux
├── README*.md, INSTALL*.md (aus DOC/), SHA256SUMS, BUILD.txt
$(Q9_DIST)/ZIP/q9-arm64-pi400-min-<version>.zip   BOOT + MIN als Wurzel der SD-Karte, run.sh
```

Der Arbeitsordner des Baus ist `$(Q9_DIST)/.work/ARM64/PI400`.

Die echte SD-Karte ist ein FAT32-Verzeichnis; BOOT und MIN werden darauf kopiert.
`media` baut denselben Inhalt als `sd.img` (Q9-Tools `fat`, ohne mtools) für den
Emulator. Die Texte der Distribution stehen in `DOC/`.

## Emulator

Das Pi-400-Modell von Q9-Flux (Zusatzpaket `flux`, QEMU `raspi4b` mit `pi400=on`)
führt die Distribution unverändert aus: SD-Karte im EMMC2-Steckplatz, Bildschirm im
Fenster, eingebaute Tastatur hinter PCIe/VL805. `qmake start` oder `RUN/run.sh`
startet es; im entpackten ZIP baut `run.sh` mit `fat` ein vorläufiges SD-Abbild.
Meldungen des Laders erscheinen im Terminal. `qmake test` bootet ohne Fenster und
prüft den Shell-Prompt und `dir`, auf der Tastatur getippt
(`Q9-Flux-PI400/tests/flux_q9_pi400_test.py`); ohne das Modell im installierten QEMU
wird der Test übersprungen.
