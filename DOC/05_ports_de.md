# 5 Ports und Auslieferungsschichten

English version: [05_ports.md](05_ports.md)

Dieses Kapitel legt fest, wie das SDK Rechner beschreibt (Ports), aus welchen
Schichten ein Q9-System ausgeliefert wird und mit welchen Makefiles das alles
gebaut wird.
**Stand: Entwurf zur Durchsicht; noch ist kein Port-Ordner angelegt.**

## 5.1 Begriffe

Ein Q9-System läuft immer auf einem bestimmten Rechner. Damit die vielen
Rechner nicht durcheinandergeraten, gibt es drei Ebenen:

| Ebene | Bedeutung | Beispiele |
|---|---|---|
| Architektur (ARCH) | Befehlssatzfamilie, ein Ordner unter `Q9/` | `68K`, `X86`, `ARM64`, `ARM32`, `RV64`, `RV32`, `XTENSA` |
| Prozessortyp | der richtige Name des Prozessorkerns | `68030`, `386`, `CORTEX-A72`, `ARM1176JZF-S`, `LX6` |
| Port | ein bestimmter Rechner mit diesem Prozessortyp | `CB030`, `PC`, `PI400` |

Die Architektur richtet sich nach dem **Befehlssatz**, nicht nach dem Chip.
Deshalb heißt die bisherige Architektur „ESP32“ künftig `XTENSA`: Die
klassischen ESP32 haben einen Xtensa-Kern, neuere Chips der Familie (C3, C6,
P4) dagegen einen RISC-V-Kern und gehören zu `RV32`.

Ein **Emulator**, der einen echten Rechner nachbildet, benutzt dessen Port:
Q9-Flux startet den Port `CB030`. Einen eigenen **Emulator-Port** bekommt nur
ein Rechner, den es allein als Emulatormodell gibt, etwa die Maschine `virt`
von QEMU. Emulator-Ports heißen `VIRT`, so wie die Maschine in QEMU und
Q9-Flux heißt; unter diesem Namen findet man sie dort in der Doku. Ein Port, der eigens auf einen Emulator zugeschnitten ist, bleibt
möglich; im Normalfall wird aber ein echter Port benutzt.

## 5.2 Der Baum

```
Q9SDK/Q9/<ARCH>/PORTS/<Prozessortyp>/<PORT>/
    q9makefile          Beschreibung, Verweise und Ziele (siehe 5.3 und 5.7)
    README.md, README_de.md
```

Regeln:

1. **Kein Quellcode im Port.** Das `q9makefile` nennt Kernel, Manager,
   Treiber und Deskriptoren in `SRC/` und die Kenndaten des Rechners. Auch Code,
   den nur ein Rechner braucht (Startcode, Takt, Uhr, Boot-HAL), liegt in
   `SRC/`, zum Beispiel unter `SRC/Q9-OS/kernel/ports/<arch>/`. Das ersetzt
   die Ausnahme für boardeigenen Code aus Abschnitt 2.5.
2. **Namen.** Ordner werden wie alle SDK-Ordner großgeschrieben. Der
   Prozessortyp trägt den richtigen Namen des Kerns; der Port benennt den
   Rechner ohne Herstellernamen.
3. **Ein Port je Rechner.** Varianten desselben Rechners, etwa ein anderes
   Bootlaufwerk (DriveWire statt SD-Karte), sind Optionen des Ports, keine
   neuen Ports.

## 5.3 Beschreibung im q9makefile

Die Beschreibung steht in festen Variablen am Anfang des `q9makefile`. Ein
eigenes Dateiformat ist vorerst nicht nötig.

| Variable | Inhalt |
|---|---|
| `PORT_ARCH`, `PORT_CPU`, `PORT_NAME` | Platz im Baum |
| `PORT_KIND` | `board` (echter Rechner) oder `emulator` |
| `PORT_BOOT` | Bootweg und das Bootabbild, das dabei entsteht |
| `PORT_CONSOLE` | Konsolgerät |
| `PORT_DRIVE` | Standardlaufwerk hinter `/dd`, sein Medium und Abbildformat |
| `PORT_MODULES` | Kernel, Manager, Treiber, Deskriptoren (Pfade in `SRC/`) |
| `PORT_OPTIONS` | erlaubte Varianten, z. B. `DRIVE=dw0` |

## 5.4 Schichten

Jeder Port wird in bis zu drei Schichten ausgeliefert. Man lädt nur, was man
braucht: zum Ausprobieren `MIN`, zum Übersetzen auf dem Zielsystem dazu `DEV`,
für die Arbeit am System selbst dazu `SDK`.

| Schicht | hängt ab von | Inhalt | ZIP-Datei |
|---|---|---|---|
| `MIN` | ARCH und Port | Bootabbild; `/dd` mit `SYS`, `CMDS` (die üblichen Werkzeuge, ohne Compiler), Startdateien; Port-Header in `/dd/DEFS/PORT` | `q9-<arch>-<port>-min-<version>.zip` |
| `DEV` | ARCH | `qcc` mit seinen Stufen, `qmake`, `DEFS`, `LIBS`, `SYS/qcc.conf`: alles zum Übersetzen | `q9-<arch>-dev-<version>.zip` |
| `SDK` | nichts | die Quellen aller Repos, `DOC`, Beispiele | `q9-sdk-<version>.zip` |

Regeln:

1. **Jede Datei gehört zu genau einer Schicht.** Entpackt man die ZIP-Dateien
   in der Reihenfolge `MIN`, `DEV`, `SDK` in dasselbe Verzeichnis, entsteht der
   vollständige `/dd`-Baum. Landet ein Name in zwei Schichten, bricht der Bau
   ab (wie Regel 3 in Abschnitt 2.4).
2. **Port-Header gehören zu `MIN`.** Wer auf dem Zielsystem einen Treiber für
   seinen Rechner übersetzt, braucht dessen Kenndaten (Adressen,
   Speicherkarte). Sie liegen in `/dd/DEFS/PORT`, damit `DEV` nur von der
   Architektur abhängt.
3. **Nur `MIN`** gibt es für `ARM32`, `RV32` und `XTENSA`. `X86` und `RV64`
   bekommen `DEV`, sobald ihr nativer Compiler fertig ist.
4. **Verzeichnis oder Abbild.** Ist `/dd` ein Verzeichnis (SD-Karte des Pi,
   DriveWire, Host-Verzeichnis), werden die Schichten so benutzt, wie sie
   sind. Hat der Port ein Platten- oder Flash-Abbild (`PC`, `CB030`,
   `XTENSA`), schreibt das Ziel `image` die entpackten Schichten in dieses
   Abbild.

## 5.5 Ausgabe

Gebaute Dateien landen **nie** im Baum des `Q9SDK`: Die Schicht `SDK` packt
genau diesen Baum ein, eine Ausgabe darin würde sich selbst mitnehmen. Die
Wurzel der Ausgabe ist `Q9_DIST`, voreingestellt `$Q9SDK/../Q9-Dist`, also
neben dem SDK auf der Ebene der Repos:

```
Q9-Dist/
├── <ARCH>/<PORT>/BOOT/     Bootabbild des Ports
├── <ARCH>/<PORT>/MIN/      /dd-Baum der Schicht MIN
├── <ARCH>/DEV/             /dd-Baum der Schicht DEV
├── SDK/                    /dd-Baum der Schicht SDK
└── ZIP/                    fertige ZIP-Dateien, SHA256SUMS, Bauprotokoll
```

`Q9-Dist` kann ein eigenes Repo werden, um die ZIP-Dateien anzubieten; es ist
nie ein Submodul des `Q9SDK`.

## 5.6 Versionen und Bauprotokoll

Das Ziel `release` schreibt neben die ZIP-Dateien ein Bauprotokoll: Version,
Datum, der Commit jedes Repos, die Werkzeugkette und die Prüfsummen. So lässt
sich jede ausgelieferte Datei genau einem Stand der Quellen zuordnen.

## 5.7 Makefiles und Ziele

Alles wird mit `qmake` gebaut. **`qmake` ohne Ziel führt das erste Ziel aus**;
in jedem Makefile dieses Kapitels ist das `help`. Es zeigt, was man an dieser
Stelle bauen kann, so dass man sich auf jeder Ebene schnell zurechtfindet.

| Ebene | Makefile | Ziele |
|---|---|---|
| Port | `Q9/<ARCH>/PORTS/<CPU>/<PORT>/q9makefile` | `help` `boot` `min` `image` `zip` `all` `clean` |
| Architektur | `Q9/<ARCH>/q9makefile` | `help` `ports` (alle Ports der Architektur) `dev` `all` `clean` |
| Zielbaum | `Q9/q9makefile` | `help` `all` `sdk` `release` |
| Entwicklungssysteme | `DEVTOOLS/q9makefile` | `help` und je Systemordner ein Ziel |

Die oberen Ebenen rufen die unteren über `SUBDIRS` auf und bauen nichts
selbst. Die Port-Makefiles rufen die vorhandenen Bauwerkzeuge auf
(`SRC/Q9-OS/tools/image/…`, `q9tree.py`) und schreiben sie nicht neu.

Beispiel im Port `PI400`:

```
$ qmake
Port ARM64/CORTEX-A72/PI400 (board)
  qmake boot     Bootabbild (q9boot.elf, Firmware, config.txt)
  qmake min      Schicht MIN
  qmake zip      q9-arm64-pi400-min-<version>.zip
  qmake all      boot + min + zip
  qmake clean
Ausgabe: $(Q9_DIST)/ARM64/PI400/
```

Auch die Werkzeuge der Entwicklungssysteme (`DEVTOOLS/`) werden so gebaut;
heute erledigt das noch `q9setup.sh`.

## 5.8 Ports

| ARCH | Prozessortyp | Port | Art | Schichten | Stand |
|---|---|---|---|---|---|
| `68K` | `68030` | `CB030` | Board (auch Q9-Flux) | MIN, DEV | Abbild vorhanden |
| `68K` | ? | `ATARI` | Board | MIN, DEV | geplant, Modell offen |
| `68K` | `68030` | `MVME147` | Board | MIN, DEV | geplant |
| `X86` | `386` | `PC` | Board (PC mit Legacy-BIOS, auch QEMU `pc`) | MIN | Abbild vorhanden |
| `X86` | `N100` | `RJ44` | Board (Mini-PC mit UEFI, serielle Konsole an RJ45) | MIN | geplant |
| `ARM64` | `CORTEX-A72` | `PI400` | Board | MIN, DEV | Abbild vorhanden |
| `ARM64` | `CORTEX-A72` | `VIRT` | Emulator | MIN, DEV | Abbild vorhanden |
| `ARM32` | `ARM1176JZF-S` | `PIZERO` | Board | MIN | Kernel-Port vorhanden |
| `RV64` | `RV64IMA` | `VIRT` | Emulator | MIN | Abbild vorhanden |
| `RV32` | ? | ? | Board (z. B. ESP32-C6, Board mit 7"-Display) | MIN | geplant |
| `XTENSA` | `LX6` | `ESP32` | Board (auch QEMU) | MIN | Abbild vorhanden |

Der Prozessortyp `386` des Ports `PC` ist die Mindestanforderung: Der
x86-Kernel wird für den 80386 übersetzt und läuft damit auf jedem x86. Der
Prozessortyp von `RV64/VIRT` ist der Befehlssatz, für den übersetzt wird.

## 5.9 Offen

- Umbenennung `ESP32` → `XTENSA` in `qmake.conf` (der Buchstabe `E` bleibt);
  eigene Änderung im SDK und in der Vorlage in Q9-QCC.
- Auslieferung der ZIP-Dateien: als Release-Dateien oder als Repo.
- Weitere Rechner: zweiter x86-Mini-PC, RV32-Board, Atari-Modell.
- Erste Schritte: Port `PI400` mit `boot` und `min`, danach `DEV`, `SDK`,
  die übrigen Ports und `DEVTOOLS`.
