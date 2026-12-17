# BSP PIZERO (ARM32, ARM1176)

Englische Fassung: [README.md](README.md)

Board Support Package des originalen Raspberry Pi Zero und Zero W (siehe
`DOC/05_ports_de.md`). Es enthält keinen Quellcode: `q9makefile` beschreibt den
Rechner (`PORT_*`) und baut die Distribution aus `SRC/Q9-OS` (`kernel/ports/arm32`,
der ARM32-Port von Boisy Pitre) und `SRC/Q9-Tools` (Befehle, `fat`).

## Bauen

```sh
. $Q9SDK/q9env.sh          # oder export Q9SDK=/pfad/zum/Q9SDK
cd $Q9SDK/Q9/ARM32/PORTS/ARM1176/PIZERO
qmake                      # Liste der Ziele
qmake all                  # Distribution und ZIP-Datei
```

Gebraucht werden die Arm GNU Toolchain (`arm-none-eabi-gcc` mit newlib:
`brew install --cask gcc-arm-embedded`; der Homebrew-Formel `arm-none-eabi-gcc`
fehlt newlib), `python3` und `zip`. Der erste Bau holt TinyUSB in der Revision aus
`driver/usb/bcm/tinyusb.rev` (Netz nötig).

| Variable | Voreinstellung | Bedeutung |
|---|---|---|
| `Q9_OS` | `$(Q9SDK)/SRC/Q9-OS` | Arbeitskopie von Q9-OS |
| `Q9_TOOLS` | `$(Q9SDK)/SRC/Q9-Tools` | Arbeitskopie von Q9-Tools (Befehle, `fat` für das SD-Abbild) |
| `Q9_DIST` | `$(Q9SDK)/../Q9-Dist` | Wurzel der Ausgabe, nie im SDK |
| `VERSION` | `dev` | Version im ZIP-Namen und in `BUILD.txt` |
| `SD_SIZE` | `4G` | Größe von `sd.img`; Q9 braucht SDHC (QEMU: größer als 2G, Zweierpotenz) |

## Ziele

| Ziel | Ergebnis |
|---|---|
| `help` (ohne Ziel) | Übersicht |
| `boot` | baut mit `kernel/ports/arm32/build.sh` und legt `q9zero.img`, `q9boot` und `config.txt` nach `BOOT/` |
| `min` | Schicht MIN nach `MEDIA/MIN/`; prüft, dass kein Name in BOOT und MIN zugleich vorkommt |
| `media` | SD-Karten-Abbild `MEDIA/sd.img` (FAT32, sparse) mit BOOT und MIN, gebaut mit Q9-Tools `fat` |
| `dist` | dazu `RUN/run.sh`, README, INSTALL, `SHA256SUMS` und `BUILD.txt` (Commits und Compiler) |
| `zip` / `all` | ZIP-Datei mit BOOT und MIN als Wurzel der SD-Karte und `run.sh` (ohne `sd.img`) |
| `start` | startet die Distribution im Pi-Zero-Modell von Q9-Flux (Shell im Terminal) |
| `test` | bootet ohne Fenster und prüft `mdir`, `dir /dd` und `devs`; übersprungen ohne installiertes `flux-pizero` |
| `clean` | löscht Arbeitsordner, Distribution und ZIP-Datei |

Die echte SD-Karte braucht neben diesen Dateien die Raspberry-Pi-Firmware
(`DOC/INSTALL_de.md`). `config.txt` kommt aus `SD/` dieses Ordners (nicht `BOOT/`: auf einem Dateisystem
ohne Unterscheidung der Groß-/Kleinschreibung hielte qmake den Ordner für das Ziel `boot`).

## Emulator

`flux-pizero` aus Q9-Flux (Zusatzpaket `flux`) führt die Distribution in QEMU
`raspi0` aus: `q9zero.img` wie von der Firmware roh nach `0x8000` geladen, die
SD-Karte, ein USB-Hub mit Tastatur und Maus. Die Shell läuft im Terminal
(serielle Konsole), WinMan in einem Fenster. `qmake start` oder `RUN/run.sh`
startet es; im entpackten ZIP baut `run.sh` mit `fat` ein vorläufiges SD-Abbild.
`qmake test` bootet ohne Fenster und prüft `mdir`, `dir /dd` und `devs`
(`tests/boot_dist.py`); ohne installiertes `flux-pizero` wird der Test
übersprungen. Die vollständige Testsuite des Ports ist `kernel/ports/arm32/test.py`
in Q9-OS.
