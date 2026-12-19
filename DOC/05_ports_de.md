# 5 Ports, BSP und Distributionen

English version: [05_ports.md](05_ports.md)

Dieses Kapitel legt fest, wie das SDK Rechner beschreibt (Ports und ihre
BSP), was ein Benutzer für einen Rechner bekommt (Distribution) und mit
welchen Makefiles das alles gebaut wird.
**Stand: Entwurf zur Durchsicht; noch ist kein Port-Ordner angelegt.**

## 5.1 Begriffe

Ein Q9-System läuft immer auf einem bestimmten Rechner. Damit die vielen
Rechner nicht durcheinandergeraten, gibt es drei Ebenen:

| Ebene | Bedeutung | Beispiele |
|---|---|---|
| Architektur (ARCH) | Befehlssatzfamilie, ein Ordner unter `Q9/` | `68K`, `X86`, `ARM64`, `ARM32`, `RV64`, `RV32`, `XTENSA` |
| Prozessortyp | der richtige Name des Prozessorkerns | `68030`, `386`, `CORTEX-A72`, `ARM1176JZF-S`, `LX6` |
| Port | ein bestimmter Rechner mit diesem Prozessortyp | `CB030`, `PC`, `PI400` |

Dazu kommen zwei Begriffe für das, was zu einem Port gehört:

| Begriff | Bedeutung | Beispiel |
|---|---|---|
| **BSP** (Board Support Package) | der Port-Ordner im SDK: Beschreibung des Rechners, Verweise auf die Quellen, Doku; aus ihm wird die Distribution gebaut | `Q9/ARM64/PORTS/CORTEX-A72/PI400/` |
| **Distribution** | das, was ein Benutzer für einen Port herunterlädt: Boot- oder ROM-Abbild, Datenträger in Schichten, Anleitungen | `Q9-Dist/ARM64/PI400/` |

Das entspricht dem üblichen Sprachgebrauch: Ein BSP braucht, wer das System
für ein Board *baut oder anpasst*; eine Distribution braucht, wer es
*benutzt*.

Die Architektur richtet sich nach dem **Befehlssatz**, nicht nach dem Chip.
Deshalb heißt die bisherige Architektur „ESP32“ künftig `XTENSA`: Die
klassischen ESP32 haben einen Xtensa-Kern, neuere Chips der Familie (C3, C6,
P4) dagegen einen RISC-V-Kern und gehören zu `RV32`.

Ein **Emulator**, der einen echten Rechner nachbildet, benutzt dessen Port:
Q9-Flux startet den Port `CB030`. Einen eigenen **Emulator-Port** bekommt nur
ein Rechner, den es allein als Emulatormodell gibt. Emulator-Ports heißen
`VIRT`, so wie die Maschine in QEMU und Q9-Flux heißt; unter diesem Namen
findet man sie dort in der Doku. Ein Port, der eigens auf einen Emulator
zugeschnitten ist, bleibt möglich; im Normalfall wird aber ein echter Port
benutzt.

## 5.2 Das BSP

```
Q9SDK/Q9/<ARCH>/PORTS/<Prozessortyp>/<PORT>/
    q9makefile          Beschreibung, Verweise und Ziele (siehe 5.3 und 5.7)
    README.md, README_de.md
    DOC/                Texte für die Distribution (README, INSTALL)
```

Regeln:

1. **Kein Quellcode im BSP.** Das `q9makefile` nennt Kernel, Manager,
   Treiber und Deskriptoren in `SRC/` und die Kenndaten des Rechners. Auch Code,
   den nur ein Rechner braucht (Startcode, Takt, Uhr, Boot-HAL), liegt in
   `SRC/`, zum Beispiel unter `SRC/Q9-OS/kernel/ports/<arch>/`. Das ersetzt
   die Ausnahme für boardeigenen Code aus Abschnitt 2.5.
2. **Namen.** Ordner werden wie alle SDK-Ordner großgeschrieben. Der
   Prozessortyp trägt den richtigen Namen des Kerns; der Port benennt den
   Rechner ohne Herstellernamen.
3. **Kein Ordner heißt wie ein Ziel**, auch nicht in anderer Schreibweise:
   Auf Dateisystemen, die Groß- und Kleinschreibung nicht unterscheiden
   (macOS, Windows), hält qmake einen Ordner `DIST` für das Ziel `dist` und
   überspringt es.
4. **Ein Port je Rechner.** Varianten desselben Rechners, etwa ein anderes
   Bootlaufwerk (DriveWire statt SD-Karte), sind Optionen des Ports, keine
   neuen Ports.

## 5.3 Beschreibung im q9makefile

Die Beschreibung steht in festen Variablen am Anfang des `q9makefile`. Ein
eigenes Dateiformat ist vorerst nicht nötig.

| Variable | Inhalt |
|---|---|
| `PORT_ARCH`, `PORT_CPU`, `PORT_NAME` | Platz im Baum |
| `PORT_KIND` | `board` (echter Rechner) oder `emulator` |
| `PORT_BOOT` | Bootweg und das Boot- oder ROM-Abbild, das dabei entsteht |
| `PORT_CONSOLE` | Konsolgerät |
| `PORT_DRIVE` | Standardlaufwerk hinter `/dd`, sein Medium und Format |
| `PORT_MODULES` | Kernel, Manager, Treiber, Deskriptoren (Pfade in `SRC/`) |
| `PORT_OPTIONS` | erlaubte Varianten, z. B. `DRIVE=dw0` |
| `PORT_EMULATOR`, `PORT_EMULATOR_ARGS` | Emulator, der den Port startet (`none`, wenn es keinen gibt), und seine Argumente |
| `PORT_ADDONS` | Zusatzpakete, die der Port braucht, z. B. `flux drivewire` |
| `PORT_REQUIRES` | fremde Programme, z. B. `qemu-system-aarch64 >= 9.0` |

## 5.4 Die Distribution

Die Distribution eines Ports enthält alles, was man braucht, um Q9 auf diesem
Rechner zu betreiben:

```
Q9-Dist/<ARCH>/<PORT>/
├── BOOT/           Boot- oder ROM-Abbild (q9boot.elf mit Firmware, q9rom.bin, Flash-Abbild)
├── MEDIA/MIN/      /dd-Baum der Schicht MIN
├── RUN/            Startskripte für den Emulator (run.sh, run.ps1), wenn der Port einen hat
├── README.md       was das ist, was man braucht, Kurzanleitung
├── INSTALL.md      Datenträger schreiben bzw. ROM brennen, erster Start,
│                   erste Befehle, eigenen Port ableiten
└── SHA256SUMS, BUILD.txt   Prüfsummen, Bauprotokoll
```

Die Texte für `README.md` und `INSTALL.md` stehen im BSP unter `DOC/`.

### 5.4.1 Schichten des Datenträgers

Der Datenträger wird in bis zu drei Schichten ausgeliefert. Man lädt nur, was
man braucht: zum Ausprobieren `MIN`, zum Übersetzen auf dem Zielsystem dazu
`DEV`, für die Arbeit am System selbst dazu `SDK`.

| Schicht | hängt ab von | Inhalt | ZIP-Datei |
|---|---|---|---|
| `MIN` | ARCH und Port | `/dd` mit `SYS`, `CMDS` (die üblichen Werkzeuge, ohne Compiler), Startdateien; Port-Header in `/dd/DEFS/PORT` | `q9-<arch>-<port>-min-<version>.zip` |
| `DEV` | ARCH | `qcc` mit seinen Stufen, `qmake`, `DEFS`, `LIBS`, `SYS/qcc.conf`: alles zum Übersetzen | `q9-<arch>-dev-<version>.zip` |
| `SDK` | nichts | die Quellen aller Repos, `DOC`, Beispiele | `q9-sdk-<version>.zip` |

Regeln:

1. **Jede Datei gehört zu genau einer Schicht.** Entpackt man die ZIP-Dateien
   in der Reihenfolge `MIN`, `DEV`, `SDK` in dasselbe Verzeichnis, entsteht der
   vollständige `/dd`-Baum. Landet ein Name in zwei Schichten, bricht der Bau
   ab (wie Regel 3 in Abschnitt 2.4).
2. **`DEV` und `SDK` gibt es nur einmal.** `DEV` wird je Architektur gebaut,
   `SDK` einmal für alle; die Distributionen der Ports verweisen darauf.
3. **Port-Header gehören zu `MIN`.** Wer auf dem Zielsystem einen Treiber für
   seinen Rechner übersetzt, braucht dessen Kenndaten (Adressen,
   Speicherkarte). Sie liegen in `/dd/DEFS/PORT`, damit `DEV` nur von der
   Architektur abhängt.
4. **Nur `MIN`** gibt es für `ARM32`, `RV32` und `XTENSA`. `ARM64` und `68K`
   haben `DEV` (`qmake dev` in `Q9/<ARCH>`; bei 68K stammt sie aus dem Abbildbau
   von `CB030`). `X86` und `RV64` bekommen `DEV`, sobald ihr nativer Compiler
   fertig ist.
5. **Verzeichnis oder Datenträger-Abbild.** Ist `/dd` ein Verzeichnis
   (SD-Karte des Pi, DriveWire, Host-Verzeichnis), werden die Schichten so
   benutzt, wie sie sind. Hat der Port eine Platte oder einen Flash (`PC`,
   `CB030`, `XTENSA`), schreibt das Ziel `media` die entpackten Schichten in
   dessen Abbild.

### 5.4.2 Emulatoren und Zusatzpakete

Eine Distribution hängt nicht vom Entwicklungsrechner (Host) ab. Programme,
die auf dem Host laufen, kommen in eigene **Zusatzpakete**, je Host eines.
Sie werden von `DEVTOOLS/q9makefile` gebaut und tragen die Namen der
`DEVTOOLS`-Ordner: `q9-<zusatz>-<host>-<version>.zip`, zum Beispiel
`q9-flux-macos_arm64-0.1.zip`.

| Zusatzpaket | Inhalt |
|---|---|
| `flux` | eigene Emulatoren: Q9-Flux-68k (Musashi), QEMU aus dem festgelegten Quellstand mit den Q9-Gerätemodellen aus `Q9-Flux-Devices` |
| `drivewire` | DriveWire-Server für Ports mit DriveWire-Laufwerk |

`flux` baut `qmake flux` in `DEVTOOLS/` (Texte: `DEVTOOLS/ADDON_FLUX_de.md`);
`qmake install` legt die Programme nach `DEVTOOLS/<host>/BIN`. Das Paket ist
eigenständig: Die Bibliotheken der Programme liegen in seinem `lib/`
(`REQUIRES.txt` sagt, was das System haben muss).

Der Mac baut `flux` für alle Entwicklungsrechner (`DEVTOOLS/q9host.sh`):

```sh
qmake flux                      # dieser Rechner
qmake -DHOST=LINUX_X86_64 flux  # Linux x86_64 / LINUX_ARM64: in Docker (DEVTOOLS/q9host-linux.Dockerfile)
qmake -DHOST=MACOS_X86_64 flux  # Intel-Mac: unter Rosetta, mit dem Intel-Homebrew in /usr/local
qmake flux-all                  # alle; qmake devtools / devtools-all ebenso für QCC & Co.
```

Die Linux-Pakete entstehen auf Debian 12 (glibc 2.36) und laufen ohne weitere Pakete,
z. B. in WSL; das Fenster nutzt X11 oder Wayland. Windows folgt.

Regeln:

1. **Ein fertiges QEMU wird nicht mitgeliefert.** Die meisten Ports laufen
   in einem unveränderten QEMU; `PORT_REQUIRES` nennt es, und `INSTALL.md`
   sagt, wie man es installiert (Paketverwaltung). In ein Zusatzpaket kommt
   nur, was wir selbst bauen, etwa ein QEMU mit eigenen Gerätemodellen.
2. **Startskripte in `RUN/`.** Sie sind Text, für alle Hosts gleich, kennen
   Emulator und Parameter des Ports und suchen den Emulator zuerst in `EMU/`
   neben der Distribution, dann in `$Q9SDK/DEVTOOLS/<host>/BIN`, zuletzt im
   `PATH`.
3. **Alles in einer Datei auf Wunsch.** `qmake zip HOST=<host>` legt die
   Zusatzpakete des Ports unter `EMU/` mit in die ZIP-Datei; ihr Name endet
   dann auf den Host: `q9-<arch>-<port>-min-<version>-<host>.zip`. Die
   gewöhnliche ZIP-Datei bleibt hostunabhängig.

| Port | Emulator | Lieferung |
|---|---|---|
| `68K/CB030` | Q9-Flux-68k | Zusatzpaket `flux` |
| `ARM64/PI400` | QEMU `raspi4b` (mit Q9 noch nicht erprobt) | fremd (`PORT_REQUIRES`), Startskript |
| `ARM64/VIRT` | QEMU `virt`, mit Q9-Geräten aus `flux` | fremd oder Zusatzpaket `flux`, Startskript |
| `RV64/VIRT` | QEMU `virt` | fremd, Startskript |
| `X86/PC` | QEMU `pc` | fremd, Startskript |
| `XTENSA/ESP32` | QEMU in der Fassung für ESP32 | fremd, Startskript |

### 5.4.3 Quellcode

Die Schicht `SDK` baut `qmake sdk` in `Q9/`: das SDK im Stand seines Commits
(`git archive`), jedes Repo im Stand des eingetragenen Submodul-Commits, auf dem
Ziel unter `/dd/Q9SDK`. Dateinamen über 28 Zeichen (Grenze von RBF) bleiben
draußen und stehen in `SDK-OMITTED.txt`; `SDK-BUILD.txt` nennt alle Commits.


Eine Distribution enthält keine eigenen Quellen; der Quellcode ist die
Schicht `SDK`. Wer ihn haben will, hat zwei Wege:

- **auf dem Entwicklungsrechner:** das SDK klonen,
  `git clone --recurse-submodules` des Repos `Q9SDK`;
- **auf dem Zielsystem:** die Schicht `SDK` mit in seine Distribution
  aufnehmen. Dann liegen die Quellen auf dem Q9-System und lassen sich dort
  zusammen mit `DEV` nativ übersetzen.

## 5.5 Ausgabe

Gebaute Dateien landen **nie** im Baum des `Q9SDK`: Die Schicht `SDK` packt
genau diesen Baum ein, eine Ausgabe darin würde sich selbst mitnehmen. Die
Wurzel der Ausgabe ist `Q9_DIST`, voreingestellt `$Q9SDK/../Q9-Dist`, also
neben dem SDK auf der Ebene der Repos:

```
Q9-Dist/
├── <ARCH>/<PORT>/          Distribution eines Ports (5.4)
├── <ARCH>/DEV/             /dd-Baum der Schicht DEV, für alle Ports der ARCH
├── SDK/                    /dd-Baum der Schicht SDK, für alle Ports
└── ZIP/                    fertige ZIP-Dateien, SHA256SUMS, Bauprotokoll
```

`Q9-Dist` ist nie ein Submodul des `Q9SDK`.

## 5.6 Versionen und Bauprotokoll

Jede ZIP-Datei enthält ein Bauprotokoll (`BUILD.txt`, `DEV-BUILD.txt`,
`SDK-BUILD.txt`): Version, Datum, der Commit jedes Repos, die Werkzeugkette.
So lässt sich jede ausgelieferte Datei genau einem Stand der Quellen zuordnen.

Releases sind GitHub-Releases des `Q9SDK`; die ZIP-Dateien hängen als
Release-Dateien daran und liegen in keinem Repo:

```sh
cd $Q9SDK/Q9
qmake all -DVERSION=0.1.0 && qmake test -DVERSION=0.1.0
qmake release -DVERSION=0.1.0                        # prüfen, Q9-Dist/RELEASE/0.1.0
qmake release -DVERSION=0.1.0 -DRELEASE_MODE=draft   # Tag v0.1.0, Release-Entwurf
```

`release` (`DEVTOOLS/q9release.sh`) nimmt die ZIP-Dateien nur, wenn der Checkout
sauber ist und in `origin/main` liegt, jede ZIP-Datei der Version diesen Commit
nennt und jeder Port und die Schicht SDK eine hat. Es schreibt `SHA256SUMS` und
`NOTES.md` dazu; veröffentlicht wird der Entwurf von Hand. Die Zusatzpakete
gehören nicht dazu.

## 5.7 Makefiles und Ziele

Alles wird mit `qmake` gebaut. **`qmake` ohne Ziel führt das erste Ziel aus.
Jedes q9makefile dieses Kapitels hat `help` als erstes Ziel**: Es sagt, was das
Makefile tut, und zeigt, was man an dieser Stelle bauen kann, so dass man sich
auf jeder Ebene schnell zurechtfindet.

`start` startet die Distribution im Emulator, direkt am Terminal. Dafür nennt
das BSP das Ziel in der Variable `INTERACTIVE`; das braucht qmake 0.31, sonst
würde qmake die Ausgabe mitschneiden. `test` startet eine Kopie der
Distribution ohne Bediener und prüft sie mit `tests/boot_dist.py` (Prompt, ein paar
Befehle und mit `--boot-text` Text, den die Bootausgabe enthalten muss, etwa woher
das Boot-ROM das System geladen hat). Ports ohne Emulator überspringen den Test; `qmake test` in
`Q9/` prüft so alle Ports, die sich prüfen lassen.

| Ebene | Makefile | Ziele |
|---|---|---|
| Port (BSP) | `Q9/<ARCH>/PORTS/<CPU>/<PORT>/q9makefile` | `help` `boot` `min` `media` `dist` `zip` `all` `start` `test` `clean` |
| Architektur | `Q9/<ARCH>/q9makefile`, `PORTS/`, `PORTS/<CPU>/` | `help` (zeigt die Ports darunter), `dev` (Schicht DEV, in `Q9/<ARCH>/q9makefile`; `all` und `test` schließen sie ein); jedes Ziel der Ports läuft in allen Ports darunter |
| Zielbaum | `Q9/q9makefile` | `help` (zeigt alle Ports), `sdk` (Schicht SDK als `/dd/Q9SDK`; `all` und `test` schließen sie ein), `release`; jedes Ziel der Ports läuft in allen Ports |
| Entwicklungssysteme | `DEVTOOLS/q9makefile` | `help`, je Systemordner ein Ziel, Zusatzpakete (`flux`, `drivewire`) |

Die oberen Ebenen rufen die unteren über `SUBDIRS` auf und bauen nichts
selbst. qmake reicht ein Ziel und `-D`-Werte an alle Ebenen darunter weiter;
Ebenen ohne dieses Ziel werden durchlaufen. Ein Ordner in `SUBDIRS`, den es
nicht gibt, bricht den Lauf ab. Die Makefiles der BSP rufen die vorhandenen Bauwerkzeuge auf
(`SRC/Q9-OS/tools/image/…`, `q9tree.py`) und schreiben sie nicht neu.

Beispiel im Port `PI400`:

```
$ qmake
Port ARM64/CORTEX-A72/PI400 (board)
  qmake boot     Bootabbild (q9boot.elf, Firmware, config.txt)
  qmake min      Schicht MIN
  qmake dist     Distribution: Boot + MIN + README, INSTALL
  qmake zip      q9-arm64-pi400-min-<version>.zip
  qmake all      dist + zip
  qmake clean
Ausgabe: $(Q9_DIST)/ARM64/PI400/
```

Auch die Werkzeuge der Entwicklungssysteme (`DEVTOOLS/`) werden so gebaut;
heute erledigt das noch `q9setup.sh`.

## 5.8 Werkzeugketten

Ziel (`TGT-12` in `WORKPLAN.md`): **clang und `ld.lld` für alle Ports** außer 68K
(QCC) und dem klassischen ESP32 (GCC von Espressif; LLVM hat kein Xtensa). Ein
einziges LLVM übersetzt für ARM, AArch64, RISC-V 32/64 und x86. Heute nutzen RV64
und der Pi Zero noch GNU GCC. Das BSP des Pi Zero wartet auf die Umstellung seines
Modulformats auf clang (`TGT-13`): clang kennt GCCs `-msingle-pic-base` nicht, das
Modulformat wechselt dafür zu RWPI.

## 5.9 Ports

| ARCH | Prozessortyp | Port | Art | Schichten | Stand |
|---|---|---|---|---|---|
| `68K` | `68030` | `CB030` | Board (auch Q9-Flux) | MIN, DEV | BSP (MIN), DEV-Schicht von 68K, in Q9-Flux-68k getestet (natives qcc); eigenes Boot-ROM (Q9-Boot), bootet die Bootdatei `/dd/OS9Boot` von der CompactFlash; Kernel mit QCC gebaut |
| `68K` | ? | `ATARI` | Board | MIN, DEV | geplant, Modell offen |
| `68K` | `68030` | `MVME147` | Board | MIN, DEV | geplant |
| `X86` | `386` | `PC` | Board (PC mit Legacy-BIOS, auch QEMU `pc`) | MIN | BSP, in QEMU getestet |
| `X86` | `N100` | `RJ44` | Board (Mini-PC mit UEFI, serielle Konsole an RJ45) | MIN | geplant |
| `ARM32` | `ARM1176` | `PIZERO` | Board (auch Q9-Flux) | MIN | BSP (Port von Boisy Pitre, gebaut mit der Arm GNU Toolchain), im Pi-Zero-Modell von Q9-Flux getestet (QEMU raspi0) |
| `ARM64` | `CORTEX-A72` | `PI400` | Board (auch Q9-Flux) | MIN, DEV | BSP (auf der Hardware noch nicht getestet), im Pi-400-Modell von Q9-Flux getestet (SD-Karte, Bildschirm, Tastatur) |
| `ARM64` | `CORTEX-A72` | `VIRT` | Emulator | MIN, DEV | BSP, in QEMU getestet |
| `ARM32` | `ARM1176JZF-S` | `PIZERO` | Board | MIN | Kernel-Port vorhanden; BSP wartet auf `TGT-13` |
| `RV64` | `RV64IMA` | `VIRT` | Emulator | MIN | BSP, in QEMU getestet |
| `RV32` | ? | ? | Board (z. B. ESP32-C6, Board mit 7"-Display) | MIN | geplant |
| `XTENSA` | `LX6` | `ESP32` | Board (auch QEMU) | MIN | BSP, in QEMU getestet |

Der Prozessortyp `386` des Ports `PC` ist die Mindestanforderung: Der
x86-Kernel wird für den 80386 übersetzt und läuft damit auf jedem x86. Der
Prozessortyp von `RV64/VIRT` ist der Befehlssatz, für den übersetzt wird.

## 5.10 Offen

- Umbenennung `ESP32` → `XTENSA` in `qmake.conf` (der Buchstabe `E` bleibt);
  eigene Änderung im SDK und in der Vorlage in Q9-QCC.
- Welche Gerätemodelle aus `Q9-Flux-Devices` jeder Port braucht und welche Ports damit `flux` brauchen.
- Ein Aufruf für alle Emulatoren (geplant): ein Host-Werkzeug, das die
  Emulator-Beschreibung einer Distribution (`RUN/`) liest und den passenden
  Emulator startet, überall mit denselben Optionen (Speicher, Konsole,
  Datenträger nur lesen, Debugger). Die Skripte in `RUN/` rufen dann nur noch
  dieses Werkzeug auf. Ohne Parameter zeigt es, welche Emulatoren installiert
  sind und welche Ports sie starten können.
- Weitere Rechner: zweiter x86-Mini-PC, RV32-Board, Atari-Modell.
- Erste Schritte: BSP `PI400` mit `boot` und `min`, danach `dist`, `DEV`,
  `SDK`, die übrigen Ports und `DEVTOOLS`.
