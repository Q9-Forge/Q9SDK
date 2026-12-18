# Q9-Installer – Konzept (Entwurf)

Englische Fassung: [07_installer.md](07_installer.md)

Stand: 17.12.2026. Schritt 1 (Menü, Profile, Zusammenfassung) und das Startskript
`q9get.sh` sind gebaut: `q9install.sh`,
`installer/`; alles Weitere ist Planung.

## 1. Ziel

Ein einziger, geführter Weg zu Q9 für alle:

- **Ausprobieren:** fertige Images und Emulatoren, ohne Compiler und ohne Homebrew.
- **Entwickeln:** Werkzeuge, Quellen, Images selbst bauen.
- **Gemischt:** je Ziel entscheiden – z. B. CB030 als fertiges Image, Pi 400 selbst bauen.

Die Auswahl geschieht einmal in einem Assistenten, eine Frage je Seite (Abschnitt 4a;
für alle Einstellungen das Menü `menuconfig`, Abschnitt 4). Danach erledigt der Installer
alles Weitere selbst: Pakete installieren (`brew`, `apt`), Repos holen (`git clone`),
Images bauen (`qmake`) oder fertige Images herunterladen, Emulatoren einrichten.

## 2. Ablauf

```
q9get.sh  (Startskript, einzige Datei, die man herunterlädt; braucht curl oder wget)
  │  holt Q9SDK als Archiv von GitHub (ohne Git) nach ~/Q9/Q9SDK, startet q9install.sh
  ▼
q9install.sh
  │  1. Host erkennen (macOS arm64/x86_64, Linux x86_64/arm64; Windows später)
  │  2. Python 3 mit curses vorhanden? sonst nach Rückfrage einrichten
  │     (apt-get, dnf, zypper, pacman, apk, brew; sudo, wenn nicht root)
  ▼
q9install.sh  (Assistent installer/q9wizard.py, eine Frage je Seite; Abschnitt 4a)
  │  schreibt .config nach „Install now? Y“
  │  Expertenmodus: q9 menu --expert = q9install.sh expert (menuconfig, alle Einstellungen)
  ▼
q9install.sh env  (gleich nach dem Assistenten, ohne Rückfrage; gebaut)
  │  trägt q9env.sh in die Startdatei der Shell ein (.zshrc; .bashrc, auf dem Mac
  │  .bash_profile; sonst .profile): jede neue Shell hat Q9SDK und die SDK-Werkzeuge
  │  im PATH. Was aus der Auswahl folgt (llvm von Homebrew, Microware-Pfad MWOS_HOST,
  │  bei XCC die EXT_*-Werte), kommt nach ~/.config/q9/env.sh, das q9env.sh liest.
  │  Beides als markierter Block; der Rest der Dateien bleibt, wie er ist.
  │  Dazu der Befehl q9 in <Installationsordner>/bin (Standard ~/Q9/bin), der ebenfalls
  │  in den PATH kommt: q9 menu | summary | install | doctor | setup | emu | update | env |
  │  sdk | help – von jedem Ordner aus, ohne ins SDK zu wechseln. Der Starter dort ruft
  │  installer/q9.sh des SDK auf und wird so mit dem SDK aktualisiert.
  │  Entfernen: q9 env --remove (auch: q9install.sh env --remove, q9setup.sh env)
  ▼
q9doctor.sh --config .config   (prüft: was fehlt für diese Auswahl?)
  │  Liste fehlender Pakete, fehlender Rechte (sudo), fehlender Repos
  ▼
q9setup.sh apply              (setzt die .config um)
  │  a) Fremdpakete: brew / apt / Casks  (hält an, wenn ein Passwort nötig ist)
  │  b) Quellen: git clone bzw. Submodule des SDK
  │  c) DEVTOOLS: qmake, QCC, Host-Werkzeuge (wie heute q9setup.sh devtools)
  │  d) Emulatoren: flux / drivewire – fertig herunterladen oder selbst bauen
  │  e) je Ziel: fertiges Image herunterladen ODER qmake all im BSP
  ▼
q9doctor.sh                    (Abschlussprüfung) und Hinweis: q9emu ARCH/NAME
```

Jeder Schritt lässt sich einzeln wiederholen; `menuconfig` kann später erneut laufen,
`apply` ergänzt dann nur, was neu gewählt wurde.

## 3. Zwei Grundwege – und was dafür schon da ist

| | Fertige Images (ohne Werkzeuge) | Selbst bauen |
|---|---|---|
| Quelle | GitHub-Release von Q9SDK (`qmake release`) | `git clone --recurse-submodules` Q9SDK |
| Inhalt | ZIP je Port, `flux`-Paket, ggf. `drivewire` | SDK, SRC/-Repos, Toolchains |
| braucht | `curl` oder `wget`, `tar`, Python 3 (nur für das Menü) | Homebrew/apt, Toolchains je Ziel |
| Ergebnis | `Q9-Dist/<ARCH>/<PORT>` mit `run.sh`, Emulatoren in `EMU/` | dasselbe, aus den Quellen gebaut |

Schon vorhanden:

- `qmake release` baut und prüft die ZIP-Dateien und legt einen Entwurfs-Release auf
  GitHub an. Es gibt allerdings noch **keinen veröffentlichten Release**.
- Das `flux`-Paket läuft ohne Homebrew (eigene Bibliotheken in `lib/`), enthält QEMU für
  ARM64 und ARM32, Q9-Flux-68k, `fat` und die Starter.
- Jede Distribution bringt `run.sh` mit; `q9emu` listet und startet installierte Emulatoren.
- `q9doctor.sh` prüft Werkzeuge und Repos, `q9setup.sh` baut DEVTOOLS – beide ohne
  Download und ohne sudo. Sie werden erweitert, nicht ersetzt.

## 4a. Assistent (der normale Weg)

Abgestimmt mit Andreas am 18.12., Seite für Seite. Eine Frage je Seite, [Esc] zurück;
der ganze Menübaum (Abschnitt 4) ist der Expertenmodus `q9 menu --expert`.

| Seite | Frage | bei |
|---|---|---|
| 1 | What do you want? – Try Q9 / Develop / SDK (vorgewählt: Try Q9) | allen |
| 2 | Which computers should Q9 run on? – Zielsysteme, vorgewählt CB030 und Pi 400; Emulatoren kommen ohne Frage mit | Try, Develop (SDK: alle) |
| 3 | Which computers do you develop on? – dieser Rechner oben und fest, andere wählbar, keiner vorbelegt; dazu „Also on Q9 itself“ (SDK: vorgewählt). Cross-Compiler folgen aus den Zielen | Develop, SDK |
| 4 | Which Microware compilers do you own? – native cc und XCC, beide wählbar. Die Installation (MWOS) wird gesucht (MWOS_HOST, xcc im PATH, ~/MWOS, Wine, WSL); nach dem Ordner gefragt wird nur, wenn nichts gefunden wird | SDK |
| 5 | Extras – Manual pages (vorgewählt), Games, DriveWire server (SDK: alle) | allen |
| 6 | Summary, „Install now? [Y/n]“ – mit n zurück zu Seite 1, die Antworten bleiben | allen |

Installationsordner und Release gibt es nur im Expertenmodus. Die Zusammenfassung nennt je
Entwicklungsrechner, was es dort nicht gibt (z. B. „Windows: no X86, XTENSA compiler“), aus
der Tabelle `PACKAGES` in `installer/q9config.py`; `q9config.py hosts` zeigt sie als Übersicht.

## 4. Menü (Kconfig, Expertenmodus)

Abgestimmt mit Andreas am 17.12.: zuerst die Entwicklungsrechner (dieser erkannt
und nativ, weitere nach Wahl; geändert am 18.12.),
dann die Stufe, die Targets mit Emulator, die Cross-Systeme – nur die, für die es auf diesem
Host einen passenden Compiler gibt – und optional die Microware-Compiler.

```
Q9 Installation
├── Entwicklungsrechner (DEVTOOLS)
│     DEVTOOLS für diesen Rechner (natives OS):   -*- erkannt, zuerst, fest
│     zusätzlich Cross-Development-DEVTOOLS für:  [ ] weitere Rechner, keiner vorbelegt
│     ( ) macOS arm64  ( ) macOS x86_64  ( ) Linux x86_64  ( ) Linux arm64  ( ) Windows
│
├── Stufe
│     (1) Ausprobieren   fertige Images, Emulator; kein Compiler, kein Homebrew
│     (2) Entwicklung    wie (1), dazu Werkzeuge; Images selbst gebaut
│     (3) SDK            alles: Quellen (git clone), alle Targets, alle Werkzeuge
│
├── Targets                                       (bei 3 automatisch alle)
│     [*] 68K CB030  [ ] ARM32 Pi Zero  [*] ARM64 Pi 400  [ ] ARM64 VIRT  [ ] X86 PC …
│     je Target:  [*] Emulator installieren (Q9-Flux für das Host-System)
│
├── Cross-Systeme        (ab Stufe 2; nur, was auf dem Host-System einen Compiler hat)
│     [*] 68K     QCC
│     [*] ARM64   QCC / LLVM
│     [ ] ARM32   Arm GNU Toolchain
│     [ ] XTENSA  Espressif-Toolchain
│     …
│   [ ] Q9 nativ: Compiler auf dem Target selbst (Schicht DEV im Image)
│
├── Microware-Compiler   (optional, nur 68K; wird NICHT installiert, nur eingetragen)
│     ( ) Pfad zum nativen Microware cc
│     ( ) Pfad zum XCC Cross-Compiler (Windows nativ, macOS/Linux mit Wine)
│
└── Extras                                        (alle Stufen)
      [ ] Spiele (Q9-Games)  [ ] DriveWire  [ ] Handbuchseiten EN/DE
```

Welche Cross-Systeme erscheinen, ergibt sich aus einer Tabelle „Target × Host → Compiler,
Paketquelle“ im Installer (z. B. ARM32 auf macOS: Cask `gcc-arm-embedded`; XTENSA: Espressif).
Die Toolchains ergeben sich daraus (Kconfig `depends on`/`select`); der Nutzer wählt nur
Systeme, keine Compiler. Fertige Profile über `defconfig` (z. B. `try_all`, `sdk`).

Microware-Compiler werden nicht installiert (proprietär, Wine richtet der Nutzer selbst ein):
Der Installer fragt nur nach dem Pfad der vorhandenen Kopie und trägt ihn in die
Compiler-/qmake-Konfiguration ein (z. B. `MWOS` in `qmake.conf` bzw. `SYS/qcc.conf`).

Die `.config` ist eine einfache Textdatei (`CONFIG_HOST_MACOS_ARM64=y`, `CONFIG_LEVEL_DEV=y`,
`CONFIG_TARGET_PI400=y`, `CONFIG_PI400_EMULATOR=y`, `CONFIG_CROSS_ARM64=y`,
`CONFIG_NATIVE_DEV=y`, `CONFIG_MICROWARE_XCC=y`, `CONFIG_MICROWARE_PATH="…"`); qmake liest sie wie eine
Variablendatei, die Skripte mit `grep`/`.`.

## 5. Auslieferung und Ordnerstruktur

Die Quellen des Installers liegen im Q9SDK (`q9install.sh` im Wurzelordner, Kconfig und
Kconfiglib unter `installer/`): dort, wo auch Ports, BSPs, `q9doctor.sh`,
`q9setup.sh` und `qmake release` liegen. Ein neuer Port ändert BSP und Menü im selben PR;
ein Installer aus Release `vX` kennt genau die Targets von `vX`.

Ausgeliefert wird er ohne Git:

- **Release-Datei:** `qmake release` legt zusätzlich `q9-installer-<version>.zip` bei
  (`q9install.sh`, Kconfig, Kconfiglib; etwa 100 KB).
- **Einzeiler (gebaut):**
  `curl -fsSL https://raw.githubusercontent.com/Q9-Forge/Q9SDK/main/q9get.sh | sh`
  lädt das Q9SDK als Archiv nach `~/Q9/Q9SDK` und startet `q9install.sh`. Ohne `curl`
  (z. B. schlankes Debian, auch unter WSL) in einer Zeile:
  `sudo apt update && sudo apt install -y curl && curl -fsSL …/q9get.sh | sh`. Optionen nach `sh -s --`:
  `--dir`, `--branch`, `--no-run`. Ein zweiter Aufruf frischt das SDK auf und behält die
  `.config`; einen fremden, nicht leeren Ordner lässt er in Ruhe. Mit dem ersten Release
  zeigt der Einzeiler auf die Release-Datei statt auf `main`.

Git braucht nur, wer mitentwickelt:

| Stufe | Quellen | Git nötig |
|---|---|---|
| (1) Ausprobieren | keine – Images und `flux` aus dem Release | nein |
| (2) Entwicklung | `q9-sdk-<version>.zip` aus dem Release (Quellen von SDK und Repos) | nein |
| (3) SDK | `git clone` des Q9SDK mit den nötigen Submodulen | ja (wird dann installiert) |

```
<Installationsordner>/           z. B. ~/Q9
├── Q9SDK/                       von q9get.sh, Stufe 2 (SDK-ZIP) oder 3 (git clone)
│   └── .config                  die Auswahl aus menuconfig (neben q9install.sh)
├── Q9-Dist/                     Images je Port (heruntergeladen oder gebaut)
│   ├── 68K/CB030/ … ARM32/PIZERO/ … mit RUN/run.sh
│   └── EMU/                     flux / drivewire, wenn ohne SDK installiert
```

Ohne SDK sucht `run.sh` die Emulatoren in `EMU/` (das tut es heute schon).

## 6. Offene Punkte

1. **Einstieg ohne SDK:** geklärt – Release-Datei `q9-installer-<version>.zip` bzw. Einzeiler
   mit `curl`, kein Git und kein Klon für Stufe 1 und 2 (siehe 5).
2. **Python:** unter Linux richtet `q9install.sh` es nach Rückfrage selbst ein (getestet in
   Debian, Ubuntu, Fedora, Alpine, auch als Benutzer mit sudo). Auf frischen Macs ohne
   Homebrew bleibt `xcode-select --install`. Offen: Rückfall ohne Python (Fragen mit
   `read`) für „Ausprobieren“?
3. **Erster Release:** Für den Weg „fertig“ muss es veröffentlichte Releases geben
   (`qmake release -DRELEASE_MODE=draft`, danach veröffentlichen). Wer veröffentlicht, wie oft?
4. **Q9-Boot ist privat:** Das CB030-ROM kann nur bauen, wer Zugriff hat. Für alle anderen
   „fertig“; der Installer muss den fehlenden Zugriff sauber melden statt abzubrechen.
5. **Andere Hosts:** `flux` gibt es nur für macOS auf Apple-Prozessoren. Für Linux,
   Intel-Macs und Windows müssen die Emulatoren je Host gebaut und veröffentlicht werden
   (GitHub Actions?). Bis dahin dort: Emulatoren selbst bauen oder System-QEMU.
6. **Passwort/sudo:** Casks wie `gcc-arm-embedded` brauchen ein echtes Terminal. Der
   Installer läuft im Terminal und hält vor solchen Schritten an.
7. **Lizenzen:** Fremdpakete (QEMU, wolfSSL für SSH, Broadcom-Firmware, DriveWire) werden
   nicht mitgeliefert, sondern beim Installieren geholt; das Menü zeigt die Lizenz an,
   wenn sie von MIT abweicht.
8. **Windows:** `q9env.ps1` gibt es schon; Installer für Windows als eigener späterer Schritt.
9. **Entwicklungsrechner:** geklärt (18.12.) – Mehrfachauswahl. Dieser Rechner ist erkannt,
   steht als „natives OS“ zuerst und ist fest gewählt; darunter mit Abstand die
   Cross-Development-DEVTOOLS für weitere Rechner, anfangs keiner gewählt (Andreas 18.12.).
   Diese bekommen ihre Q9-Werkzeuge in `DEVTOOLS/<Rechner>/BIN`, damit
   ein gemeinsam genutztes SDK auch dort läuft. Pakete, Emulatoren und Cross-Compiler
   richtet der Installer nur für diesen Rechner ein; Cross-Systeme erscheinen nur mit
   verfügbarem Compiler hier.
10. **Emulatoren in flux:** X86, RV64 und ESP32 laufen heute auf System-QEMU (Homebrew bzw.
    Espressif). Für „Emulator installieren“ ohne Homebrew nach und nach in flux aufnehmen.
11. **Microware:** geklärt – nicht installieren, nur nach dem Pfad (nativer cc oder XCC) fragen
   und ihn in die Compiler-/qmake-Konfiguration eintragen. Offen: welche Schlüssel genau
   (heute `MWOS` für kernel_68k und den Microware-Vergleich).

## 7. Vorschlag für die Reihenfolge

1. ✅ Menü (`installer/Kconfig`), `q9install.sh menuconfig | defconfig | summary`, Profile,
   Tabelle der Pakete je Host (`installer/q9config.py`), Tests (`installer/test_install.py`).
2. `q9doctor.sh --config`: prüft genau die Auswahl.
3. `q9setup.sh apply` für macOS arm64 und den Weg „bauen“ (alles ist dafür schon da).
4. Weg „fertig“: erster Release, Download und Entpacken, `EMU/`.
5. ✅ Startskript `q9get.sh` für Nutzer ohne SDK, Python wird bei Bedarf eingerichtet.
6. Linux, dann weitere Hosts (Emulator-Pakete je Host).
