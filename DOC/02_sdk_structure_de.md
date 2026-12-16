# 2 Aufbau des Q9SDK

English version: [02_sdk_structure.md](02_sdk_structure.md)

Dieses Kapitel beschreibt, wie das Q9SDK aufgebaut ist, welche Teile es
enthält und nach welchen Regeln Dateien ihren Platz finden.
**Stand: abgestimmter Entwurf; der Umbau der Repos steht noch aus.**

## 2.1 Grundgedanke

Das SDK ist ein einziger Verzeichnisbaum mit der Wurzel `Q9SDK`. Je tiefer
man hinabsteigt, desto spezieller werden die Dateien: zuerst allgemein,
dann für eine Prozessorfamilie, dann für einen Prozessortyp, zuletzt für ein
Board.

Auf der obersten Ebene gibt es nur feste Ordnernamen. Alles, was es in
mehreren Varianten gibt (Prozessoren, Boards, Entwicklungsrechner), liegt
eine Ebene tiefer.

Werkzeuge finden alles, was sie brauchen, über die Umgebungsvariable
`Q9SDK` und das Zielsystem. Nichts wird kopiert, um gefunden zu werden.

## 2.2 Der Baum

```
Q9SDK/
├── DOC/                        dieses Handbuch
├── SRC/                        alle Quellen, je Repo ein Ordner (siehe 2.8)
│   ├── Q9-OS/                  kernel/ ioman/ manager/ driver/ include/ …
│   │                           (kernel_68k, kernel_x86 …; driver/rbf/qata …)
│   ├── Q9-QCC/                 Compiler und qmake
│   ├── Q9-Tools/               Q9-Programme für das Zielsystem
│   ├── Q9-Boot/                QBOOT, Bootcode (siehe 2.6)
│   └── Q9-Flux/                Emulator
├── Q9/                         alles für das Zielsystem
│   ├── DEFS/  SYS/  ETC/  LIB/ gemeinsam für alle CPUs
│   ├── SRC/                    nur Spezielles (siehe 2.5)
│   ├── 68K/                    Prozessorfamilie
│   │   ├── CMDS/               Programme und Module (maßgeblicher Stand)
│   │   │   └── BOOTOBJS/       Module für das Bootfile
│   │   ├── CMDS_BY/            dieselben Programme je Erzeuger (siehe 2.7)
│   │   ├── DEFS/  SYS/  LIB/   nur das 68k-Eigene
│   │   ├── ASSETS/
│   │   └── PORTS/
│   │       ├── 68030/          Prozessortyp
│   │       │   ├── CB030/      Board
│   │       │   ├── ATARI/
│   │       │   └── MVME147/
│   │       └── 68360/ …
│   └── X86/                    wie 68K/
│       └── PORTS/
│           └── 386SX/ …
└── DEVTOOLS/                   Werkzeuge je Entwicklungssystem
    ├── MACOS_ARM64/            BIN/  DEFS/  LIB/  ETC/
    ├── MACOS_X86_64/
    ├── WINDOWS_X86_64/
    ├── LINUX_X86_64/           Debian
    ├── LINUX_ARM64/            Raspberry OS
    ├── Q9_68K/                 CMDS/ DEFS/  LIB/  ETC/
    └── Q9_X86/
```

## 2.3 Die Systemverzeichnisse

Die Ordnernamen unter `Q9/` sind dieselben wie auf dem Zielsystem. Jedes
gibt es zweimal: gemeinsam für alle CPUs und je Prozessorfamilie.

| Ordner | Inhalt | Ziel im Image |
|---|---|---|
| `CMDS` | Programme und Module | `/dd/CMDS` |
| `CMDS/BOOTOBJS` | Module für das Bootfile | Bootfile |
| `SYS` | `errmsg`, `termcap`, `password`, `startup`, `qmake.conf` | `/dd/SYS` |
| `DEFS` | Header (`.h`) und Assembler-Definitionen (`.d`) | `/dd/DEFS` |
| `LIB` | Bibliotheken; im gemeinsamen Teil auch Dateien, die Anwendungen dort ablegen | `/dd/LIB` |
| `ETC` | Netzwerk-Konfiguration | `/dd/ETC` |

Es gibt ein Image-Profil: Jedes Image enthält alle diese Verzeichnisse und
zusätzlich die Q9-Werkzeuge aus `DEVTOOLS/Q9_<CPU>` (QCC, qmake …), so dass
auf jedem Q9-System nativ übersetzt werden kann.

## 2.4 Regeln

1. **Nichts kopieren.** Compiler und `qmake` finden Header, Bibliotheken
   und Konfiguration über `$Q9SDK` und die Ziel-CPU: zuerst
   `Q9/<CPU>/DEFS`, dann `Q9/DEFS`.
2. **Jeder Name nur einmal.** Ein Dateiname kommt in den Ebenen, die
   zusammengeführt werden, höchstens einmal vor. Braucht ein Prozessortyp
   eine abweichende Fassung, bekommt sie einen **neuen Namen**; ihr Kopf
   sagt, welche Datei stattdessen nicht eingebunden werden darf.
3. **Image-Bau führt zusammen.** Gemeinsamer Ordner plus CPU-Ordner
   ergibt das Zielverzeichnis, zum Beispiel `/dd/DEFS` = `Q9/DEFS` +
   `Q9/<CPU>/DEFS`. Ein doppelter Name bricht den Bau mit einer Meldung ab.
4. **Nicht ins Image** kommen die Ordner `CMDS_BY`, die Werkzeuge der
   Entwicklungsrechner (`DEVTOOLS/` außer `Q9_<CPU>`) und Ergebnisse
   der anderen Compiler (Cross-Compiler `X`, nativer Compiler `M`).
5. **Getrennte Ablage:** `Q9/<CPU>/CMDS` enthält die Programme des
   Systems (`dir`, `shell` …), `DEVTOOLS/Q9_<CPU>/CMDS` die
   Entwicklungswerkzeuge (`qcc`, `qmake` …). Der Image-Bau übernimmt beide.

## 2.5 Ports

Ein **Prozessortyp** (z. B. `68030`, `68360`, `386SX`) liegt unter
`PORTS/` seiner Familie; darunter liegen die **Boards** mit diesem Typ.

Ein Board-Ordner enthält **keinen Quellcode**, sondern Makefiles, die aus
`SRC/` die Module für dieses Board bauen: Bootliste, Init-Modul,
Deskriptoren für RBF und SCF. Auch Code, der nur dieses Board betrifft
(Startcode, Takt, Uhr und die Board-Seite von QBOOT), liegt in `SRC/`.
Kapitel 5 beschreibt Ports, Schichten und Makefiles im Einzelnen.

`Q9/SRC/` nimmt Spezielles auf, das nicht in die allgemeinen Quellen gehört,
etwa einen UART mit zusätzlich zu programmierendem Baudratengenerator oder
besondere Deskriptoren für ein bestimmtes Gerät. Ein Baustein, den viele
Systeme benutzen können (z. B. ein 16450), gehört zu den allgemeinen
Treibern in `SRC/Q9-OS/driver/`.

## 2.6 QBOOT

QBOOT ist der Bootcode, der nach dem Einschalten läuft, bevor der Kernel
da ist: Prozessor und Speicher einrichten, Konsole öffnen, Bootgerät
wählen, Bootfile laden und prüfen, Kernel starten.

Der Bootcode ist universell und spricht die Hardware nur über eine kleine
HAL an. Je Prozessorfamilie gibt es einen CPU-Teil; die HAL-Umsetzung für
ein Board liegt in dessen Port.

Grundlage ist der vorhandene QBOOT im Repo `Q9-Boot` (`SRC/Q9-Boot/`), der
schon eine HAL hat (`qboot_hal.h`), aber noch am Anfang steht. Geplante
Gliederung: universeller Teil, CPU-Teil je Familie, HAL-Schnittstelle und
einfache Boot-Treiber ohne Interrupts. Für x86 ist
QBOOT zurückgestellt; dort startet ein vorhandener Lader (GRUB, QEMU).

## 2.7 Entwicklungssysteme

`DEVTOOLS/` enthält je Entwicklungssystem die fertigen Werkzeuge
(Compiler, `qmake`, `mkdesc` …). Jedes der sieben Systeme übersetzt für
Q9 68k und Q9 x86.

| Ordner | System | qmake-Buchstabe |
|---|---|---|
| `MACOS_ARM64` | macOS, Apple Silicon | `A` |
| `MACOS_X86_64` | macOS, Intel | `I` |
| `WINDOWS_X86_64` | Windows 11 | `W` |
| `LINUX_X86_64` | Linux Debian | `L` |
| `LINUX_ARM64` | Linux Raspberry OS | `R` |
| `Q9_68K` | Q9 auf 68k | `Q` |
| `Q9_X86` | Q9 auf x86 | `P` |

Die Rechner legen ihre Programme in `BIN/` ab, die Q9-Systeme in `CMDS/`.
Die Konfiguration aller Systeme steht in einer Datei, `Q9/SYS/qmake.conf`;
die Rechner lesen sie über `$Q9SDK`, ein Q9-System als `/dd/SYS/qmake.conf`.

Eine `qmake`-Konfiguration heißt `<System><Compiler><Ziel>`, zum Beispiel
`AQP` = macOS ARM64 übersetzt mit QCC für Q9/x86.

**Gleichheitsprüfung:** Jeder Erzeuger legt seine Ergebnisse unter
`Q9/<CPU>/CMDS_BY/<Konfiguration>/` ab. Alle QCC-Ergebnisse müssen bis auf
Datum, Edition, IDs, Parität und CRC gleich sein; eine Abweichung zeigt
einen Fehler in einem Erzeuger.

Vergleiche mit den anderen Compilern (Cross-Compiler `X` und nativer Compiler
`M`, nur für 68k) laufen nur lokal; ihre Ergebnisse kommen weder ins Repo noch in
diesen Baum. Ihre Konfigurationen stehen in `qmake.conf`, die Orte der Werkzeuge
kommen aus der Umgebung (Kapitel 3).

## 2.8 Repos

Das Dach-Repo `Q9SDK` enthält `DOC/`, `Q9/`, `DEVTOOLS/` und `SRC/`.
Unter `SRC/` bekommt jedes Repo einen Ordner mit seinem Namen; kein Repo
liegt in einem anderen. Die Ordner sind im Dach-Repo leer und werden beim
Einrichten gefüllt.

| Ort im SDK | Repo |
|---|---|
| `Q9SDK/` mit `DOC/`, `Q9/`, `DEVTOOLS/` | `Q9SDK` (Dach-Repo) |
| `SRC/Q9-OS/` | `Q9-OS` |
| `SRC/Q9-QCC/` | `Q9-QCC` |
| `SRC/Q9-Tools/` | `Q9-Tools` |
| `SRC/Q9-Boot/` | `Q9-Boot` |
| `SRC/Q9-Flux/` | `Q9-Flux` |

Weitere Repos kommen als weiterer Ordner dazu, zum Beispiel später ein
eigenes `Q9-Driver`, das aus `Q9-OS/driver` herausgelöst wird.

Die Teil-Repos sind Untermodule des Dach-Repos; jeder Commit des
Dach-Repos hält damit eine genaue Kombination ihrer Stände fest. Ein
abgestimmter Stand bekommt einen Tag und wird ein GitHub-Release.

Eingerichtet sind `Q9-OS`, `Q9-QCC`, `Q9-Tools` und `Q9-Flux`. Sie folgen
dem `main` ihrer Repos: Der Workflow `.github/workflows/update-submodules.yml`
zieht sie stündlich (oder auf Anforderung) nach und committet nur, wenn sich
eines bewegt hat. Einmal einrichten mit `git clone`,
`git submodule update --init` und `git config submodule.recurse true`; danach nehmen `git pull` und
`git checkout` die Untermodule mit (siehe `SRC/README_de.md`).

Ins Repo kommen Quellen, die Ziel-Dateien unter `Q9/` und die Rezepte für
Images. `DEVTOOLS/` entsteht beim Bauen. Fertige Images und SDK-Pakete je
Entwicklungssystem hängen am Release; Anwender müssen nichts
zusammensetzen.

## 2.9 Offene Punkte

- `Q9/<CPU>/SYS`: nötig oder nicht.
- qmake: Suchregel auf `Q9/SYS/qmake.conf` umstellen, Buchstabe `P`
  eintragen.
- Schnittstellen-Dateien (`q9io …`) nach `Q9/<CPU>/DEFS` umziehen und die
  Endung `_x86` aus dem Namen nehmen.
