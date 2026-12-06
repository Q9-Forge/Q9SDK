# Entscheidung: Zeilenenden in Q9-Textdateien (CR oder LF)

English version: [DECISION_LINE_ENDS.md](DECISION_LINE_ENDS.md)

Arbeitsplanpunkt: General → „Line ends in files: decide LF or CR“ (Who: afoe).
Stand: **offen – Entscheidung durch afoe**. Dieses Papier trägt nur Fakten zusammen und gibt eine
Empfehlung.

Gelesene Quellen (Stände der Q9SDK-Submodule unter `SRC/` in `6fa919e`): Q9-QCC `a66bb22`,
Q9-OS `885cbc1`, Q9-Tools `05959f7`, Q9-Flux `b71c260`; für das RFM-Protokoll das Repository des
DriveWire-Servers. Die Pfade unten beziehen sich auf das jeweils davor genannte Repository.

## 1. Kurzantwort

Empfohlen: **Option A mit toleranter Leseseite.** CR (`$0D`) ist auf jeder CPU das Zeilenende
einer Q9-Textdatei. Die C-Bibliothek übersetzt `'\n'` in Textströmen: in Dateien und Pipes zu CR,
am Terminal zu CR LF. Binärströme (`"b"`) bleiben unberührt. Jeder Lesepfad akzeptiert CR, LF und
CR LF. Quelltexte in den Git-Repositories bleiben LF, denn die Toolchain liest bereits alle drei
Formen.

Die Systemseite arbeitet heute schon so. Offen ist die Arbeit in den drei C-Bibliotheken und in
einigen Tools.

## 2. Fakten

### 2.1 Die zwei Bedeutungen von `'\n'`

| Compiler | `'\n'` | `'\r'` | Beleg |
|---|---|---|---|
| QCC (alle Backends) | 10 (LF) | 13 (CR) | Q9-QCC `Q9-FRONTEND-C/q9-qcir/data/qcc_p.c:6132`, `:9057` |
| Referenz-Compiler (68k) | 13 (CR) | – | festgehalten in Q9-QCC `Q9-QCLIB/68k/src/file.c:617-620` |

Referenzprogramme schreiben deshalb CR ohne jede Übersetzung. Schreibt ein QCC-Programm `'\n'`,
muss die Bibliothek daraus CR machen. Sonst landet LF in der Datei.

### 2.2 Das System: Jeder Zeilendienst endet bei CR

| Teil | Verhalten | Beleg |
|---|---|---|
| SCF 68k | Satzende-Zeichen `PD_EOR`; bei der Ausgabe von CR folgt LF, wenn `PD_ALF` gesetzt ist | Q9-OS `manager/scf/scf_68k/q9scf.c:113`, `:484-497` |
| SCF ARM64 | `pd_eorch` = 13 (nur lesbar), `pd_alf` gesetzt; `Q$WritLn` hängt LF hinter CR an; `Q$ReadLn` nimmt CR, LF oder CR LF als Ende einer getippten Zeile | Q9-OS `manager/scf/scf_arm64/scf.c:18-27`, `:78`, `:108-122`; `driver/scf/scpl011/desc/term.json:12`, `:20`, `:23`; `manager/scf/scf_arm64/README.md:13` |
| SCF-Treiber (`sc68681`, `scpicns`, `scpl011`) | reichen Bytes durch, keine Zeilenend-Logik | Q9-OS `driver/scf/*` |
| RBF 68k | `Q$ReadLn` / `Q$WritLn` enden bei CR | Q9-OS `manager/rbf/rbf_68k/q9rbf.c:219`, `:1205-1207` |
| Pipes 68k | `Q$ReadLn` / `Q$WritLn` enden bei CR | Q9-OS `manager/pipe/pipe_68k/q9pipe.c:125`, `:382` |
| FAT (ARM64) | `Q$ReadLn` / `Q$WritLn` enden nur bei CR | Q9-OS `fileman/fatfm/fatfm.c:243-248`, `:302` |
| DHF (Gastseite) | reicht `Q$ReadLn` / `Q$WritLn` unverändert an den Host weiter | Q9-OS `fileman/dhf/dhfmgr.c:150`, `:253-259` |
| DHF (Hostseite, Q9-Flux) | bytetransparent; `Q$ReadLn` endet bei CR **oder** LF; `Q$WritLn` schreibt bis einschließlich CR | Q9-Flux `Q9-Flux-Devices/DHF/src/dhf_host_fs.c:1144-1192` |
| RFM / DriveWire-Server | `READ`/`WRITE` binär; `READLN` endet bei CR oder LF und **liefert CR**; `WRITLN` macht aus CR ein Host-LF | DriveWire `docs/rfm-protocol.md:65-71`; Q9-OS `fileman/rfm/rfm.c:126-230` |
| ARM64-Shell | entfernt CR oder LF am Zeilenende | Q9-OS `kernel/kernel_arm64/programs/shell.c:115` |

Kein Dateimanager übersetzt ein einfaches `Q$Read`/`Q$Write`. Nur die Zeilendienste und die
Hostseite von RFM kennen Zeilenenden.

### 2.3 Die C-Bibliotheken

| Bibliothek | Schreiben aufs Terminal | Schreiben in Datei / Pipe | Lesen (`getc`, `fgets`) | `"b"` |
|---|---|---|---|---|
| Q9-QCLIB 68k | LF, CR und CR LF → CR LF | unverändert (LF bleibt LF) | CR → LF auf **jedem** Strom; CR LF ergibt **zwei** Zeilenenden | ignoriert |
| Q9-QCLIB ARM64 | unverändert (nacktes LF) | unverändert | keine Übersetzung; `fgets` endet nach CR oder LF; CR LF ergibt zwei Zeilen | ignoriert |
| Q9-QCLIB x86 | unverändert | unverändert | `fgets` endet nach CR oder LF; `puts` schreibt CR | ignoriert |
| Q9-Tools-Laufzeit `ports/arm64` | CR → CR LF (`printf`) | CR → CR LF auch in umgeleiteten Textdateien | CR LF zählt als ein Zeilenende | beachtet |

Belege:
- Q9-QCC `Q9-QCLIB/68k/src/file.c`: Kopfzeile 17 („b“ ignoriert), `qf_isterm` 170, `qf_out`
  190-241, `qf_fill` 289-292 (`Q$ReadLn` auf Terminals), `qf_getc` 506-507, `qf_gets` 659-666,
  `qf_puts` 798 (schreibt LF).
- Q9-QCC `Q9-QCLIB/arm64/src/stdio_arm64.c`: `fwrite` 171, `fgetc` 192, `puts` 230,
  `fgets` 233-248.
- Q9-QCC `Q9-QCLIB/x86/src/file.c`: `fgets` 279-294, `puts` 399-404.
- Q9-Tools `ports/arm64/runtime.c`: `emit` 164, `fopen` 248, `fgetc` 272-282, `fgets` 300-308,
  `puts` 486.

Nebenbefunde beim Lesen:
- 68k: `getc` macht jedes Byte 13 zu 10, auch auf einem mit `"rb"` geöffneten Strom. Byteweise
  gelesene Binärdaten werden dadurch verändert. `fread` ist nicht betroffen.
- 68k, ARM64-QCLIB, x86: Eine CR-LF-Datei (DOS, manche Host-Editoren) ergibt nach jeder Zeile eine
  Leerzeile.
- Laut einem Kommentar in der 68k-Bibliothek verwenden Textkopien der Image-Werkzeuge bereits CR
  (`file.c:659`).

### 2.4 Q9-Tools

- `SYSTEM`: 51 von 52 Tools schreiben ihre Zeilenenden ausdrücklich als `'\015'`, insgesamt 779
  Stellen (Hilfetexte, Meldungen, Ausgabe). Das passt nur zu einer CR-Konvention. Nur `mbr`
  schreibt `'\n'`.
- `NETWORK`, `MEDIA`, `AI`, `DEVELOPMENT`: gemischt, 182 CR-Stellen und 116 `'\n'`-Stellen.
- Die zeilenlesenden Tools entfernen CR **und** LF: `list.c:79`, `grep.c:144`, `pr.c:97`,
  `echo.c:80`, `qsort.c:61`, `qsort.c:122`.
- Bekannter Fehler „Ursache 5“ (Q9-Tools `STATUS_de.md:42`): Die Bibliothek setzt `\n` nur am
  Terminal in CR um, Dateien bekommen deshalb LF. Betroffen sind `build` 🟡
  (`SYSTEM/STATUS_de.md:33`) und `grep` in eine Datei (`SYSTEM/STATUS_de.md:50`). Mechanismus: `fgets`
  macht aus dem CR einer Terminalzeile ein LF (`file.c:659-666`), und `fputs` schreibt es
  unverändert in die Datei (`build.c:37`).
- `count` zählt CR und LF jeweils als Zeilenende (`count.c:66-67`). Auf 68k zählt eine CR-LF-Datei
  doppelt.
- `tr` arbeitet byteweise mit `fgetc` (`tr.c:69`) und sieht CR auf 68k daher als LF.

### 2.5 QCC-Toolchain und Quelltexte

| Werkzeug | LF | CR | CR LF | Beleg |
|---|---|---|---|---|
| `qcpp` | ✓ | ✓ (auch `\` + CR) | ✓ | `Q9-FRONTEND-C/q9-qcpp/src/qcpp.c:647-667` |
| `qcir` | ✓ | CR ist Leerraum | ✓ | `Q9-FRONTEND-C/q9-qcir/data/qcc_p.c:266`, `:932` |
| `qr68k` | ✓ | ✓ | ✓ | `Q9-BACKEND-68K/q9-qr68k/src/qr68.c:805-810` |
| `qo68k` | ✓ | ✓ | ✓ (behält die Form der Eingabe) | `Q9-BACKEND-68K/q9-qo68k/src/qo68.c:189-225` |
| `ql68k` (Argumentdatei) | ✓ | ✓ | ✓ | `Q9-BACKEND-68K/q9-ql68k/src/ql68.c:1975` |
| `qmake` | ✓ | ✓ | ✓ | `Q9-Make/src/qmake.c:206-209`, `:708` |
| `qcc` (Konfiguration) | ✓ | ✓ | ✓ | `Q9-QCC/src/qcc.c:375`, `:412` |

Die Toolchain liest bereits alle drei Formen. Ihre Textausgaben (`.i`, `.s`) schreibt sie mit
`"w"`, ihre Binärausgaben mit `"wb"`. Ausnahme: `Q9-QCC/src/qcc_native_bridge_arm64.c:274-276`
kopiert Dateien beliebiger Art mit `"r"`/`"w"`.

Git: Alle versionierten Textdateien sind LF. CR-LF-Dateien gibt es nur in Fremdquellen
(Q9-OS `fileman/fatfm/vendor/*`, Q9-Flux `third_party/slirp/...`), reine CR-Dateien gar nicht.
Kein Repository setzt `eol` in `.gitattributes`.

## 3. Optionen

| | A: CR in Dateien, Bibliothek übersetzt | B: Ist-Zustand festschreiben | C: LF in Dateien |
|---|---|---|---|
| Zeilenende in Q9-Dateien | CR | gemischt: CR von Tools mit `'\015'`, LF von allem, was `'\n'` schreibt | LF |
| Referenzprogramme lesen Q9-Dateien (`Q$ReadLn` endet bei CR: Shell-Skripte, Startdateien, Editoren) | ✓ | nur Dateien von CR-Tools | ✗ eine ganze LF-Datei ist eine „Zeile“ |
| Q9-Programme lesen Referenzdateien und Disk-Images | ✓ | ✓ auf 68k; ARM64- und x86-QCLIB liefern CR statt `'\n'` | ✓ nur mit tolerantem Lesen |
| Passt zu den Zeilendiensten von RBF, Pipe, SCF und FAT | ✓ unverändert | teilweise | nur wenn sie auch bei LF enden: Bedeutung der Dienste ändert sich |
| Gleiche Dateien auf 68k, ARM64, x86 | ✓ | ✗ hängt vom Tool ab | ✓ |
| Host- und Git-Austausch (DHF) | Host sieht CR; Umwandlung beim Herauskopieren oder ein DHF-Textmodus | gemischte Dateien | ✓ direkt |
| DriveWire RFM | `READLN`/`WRITLN` wandeln bereits Host-LF ↔ Gast-CR; `READ`/`WRITE` bleiben binär | gemischt | `WRITLN` schriebe weiter Host-LF; `READLN` macht aus LF ein CR |
| C-Standard | konform (Text- und Binärströme dürfen sich unterscheiden) | konform, aber uneinheitlich | konform |
| Aufwand | 3 Bibliotheken + `"b"`-Prüfung + einige Tools (Abschnitt 5) | keiner; Ursache 5 bleibt offen | 51+ Tools (≈ 960 `'\015'`-Stellen), qclib, eventuell Manager; Referenzkompatibilität geht verloren |

### Option A – CR in Textdateien (empfohlen)

Vorteile:
- Sie entspricht dem, was das System schon tut. RBF, Pipes, SCF und FAT beenden eine Zeile bei CR,
  und das SCF-Satzende-Zeichen ist auf ARM64 fest 13.
- Referenzprogramme und vorhandene Disk-Images funktionieren weiter.
- Die Tools brauchen kaum Änderungen: `'\015'` bleibt richtig, und `'\n'` wird richtig.
- Die Coding-Regel „Zahlen und Layouts bleiben binärkompatibel“ lässt sich natürlich auf
  Textdateien übertragen.
- `build` und `grep` werden grün, ohne dass sie selbst geändert werden.

Nachteile:
- Über DHF geteilte Textdateien haben auf dem Host CR; `cat`/`less` zeigen sie als eine Zeile. Das
  braucht eine Umwandlung beim Herauskopieren oder später einen Textmodus für DHF.
- Jedes binäre `fopen` muss `"b"` verwenden, sonst kann die Übersetzung Daten verändern. Bekannter
  Fall: `qcc_native_bridge_arm64.c:274-276`.

### Option B – Ist-Zustand

Vorteile: jetzt kein Aufwand.
Nachteile: Der Fehler bleibt (`build`, `grep`). Dasselbe Programm schreibt CR oder LF, je nachdem,
wie es geschrieben wurde, und die drei Bibliotheken verhalten sich verschieden. Das ist die
Ursache der heutigen Mischung, keine Konvention.

### Option C – überall LF

Vorteile: direkter Austausch mit Git und Host, nah an der C- und POSIX-Gewohnheit, keine
Übersetzung in Dateien.
Nachteile:
- Referenzprogramme und vorhandene Images lesen von Q9 geschriebene Dateien nicht mehr zeilenweise.
- Entweder lernen die Zeilendienste (RBF, Pipe, FAT), auch bei LF zu enden, was ihre Bedeutung
  gegenüber der Referenz ändert, oder die Shell liest LF-Skripte als eine einzige Zeile.
- Das SCF-Satzende-Zeichen bleibt CR.
- Etwa 960 `'\015'`-Stellen in den Tools müssen geändert werden.
- DriveWire-`READLN` macht aus Host-LF ohnehin CR.

### Brauchen 68k und ARM64/DHF unterschiedliche Antworten?

Nein. Platten, FAT-Medien und DHF-Verzeichnisse werden zwischen den CPUs geteilt. Eine auf ARM64
geschriebene Datei muss auf 68k lesbar sein und umgekehrt. Der einzige echte Unterschied ist die
**Grenze zum Host**, und die hängt nicht von der CPU ab. Sie wird durch tolerantes Lesen und eine
Umwandlung an der Grenze gelöst.

## 4. Empfehlung

1. **CR ist das Zeilenende von Q9-Textdateien**, auf 68k, ARM64 und x86.
2. **Die C-Bibliothek übersetzt in Textströmen** (`"r"`, `"w"`, `"a"` ohne `"b"`):
   - `'\n'` ergibt beim Schreiben CR in Dateien und Pipes und CR LF am Terminal;
   - CR, LF und CR LF (einmal) ergeben beim Lesen `'\n'`;
   - Binärströme (`"b"`) werden nie übersetzt, weder beim Lesen noch beim Schreiben.
3. **Jeder Lesepfad ist tolerant**: C-Bibliothek, Tools und Toolchain (dort bereits erledigt).
4. **Host-Quelltexte bleiben in Git LF.** Die Toolchain liest sie direkt. Beim Kopieren von Text in
   ein Image wird LF → CR umgewandelt, wie es die Image-Werkzeuge bereits tun.
5. **DHF bleibt bytetransparent** (wie RBF). Eine Textumwandlung für Host-Verzeichnisse ist eine
   spätere, eigene Entscheidung.

## 5. Checkliste nach der Entscheidung (für Option A)

| Repository | Arbeit |
|---|---|
| Q9-QCC `Q9-QCLIB/68k` | `qf_out`: LF → CR auf Textströmen, die kein Terminal sind; CR LF → CR. `"b"` je Strom merken und dann jede Übersetzung auslassen, auch in `qf_getc` 506-507 und `qf_gets` 659-666. CR LF als ein `'\n'` lesen. Entscheiden, ob `fread`/`fwrite` auf Textströmen übersetzen (C-Standard: ja); dann muss jedes binäre Öffnen der Toolchain `"b"` verwenden. |
| Q9-QCC `Q9-QCLIB/arm64` | Dieselbe Übersetzung ergänzen (heute keine); am Terminal LF → CR LF (heute kommt ein nacktes LF am Terminal an). |
| Q9-QCC `Q9-QCLIB/x86` | Dasselbe; `puts` mit CR beibehalten. |
| Q9-QCC-Toolchain | `fopen` ohne `"b"` für Binärdaten suchen: `Q9-QCC/src/qcc_native_bridge_arm64.c:274-276` → `"rb"`/`"wb"`. Den Selbstbau auf dem Zielsystem mit CR-Zwischendateien (`.i`, `.s`) testen. |
| Q9-Tools `ports/arm64` | `emit` (`runtime.c:164`): LF hinter CR nur am Terminal anhängen, nicht in umgeleiteten Dateien. |
| Q9-Tools `SYSTEM` | `count`: CR LF einmal zählen. `build` und `grep` erneut prüfen, dann Ursache 5 auf Deutsch und Englisch schließen (`STATUS_de.md:42`, `SYSTEM/STATUS_de.md:33`, `:50`; dieselben Zeilen in `STATUS.md` und `SYSTEM/STATUS.md`). Kein Massenumbau von `'\015'`. |
| Q9-Tools, übrige Gruppen | Nach der Bibliotheksänderung nachprüfen, dass `'\n'`-Ausgaben in Dateien CR ergeben. Danach sind die gemischten `'\n'`/`'\015'`-Stellen gleichwertig. |
| Q9-OS | Keine Änderung nötig: RBF, Pipe, SCF und FAT verwenden bereits CR. Optional, eigene Entscheidung: FAT-`Q$ReadLn` könnte für auf einem Host beschriebene Medien auch bei LF enden. |
| Q9-Flux | Keine Änderung nötig. Optional: ein Textmodus für DHF-Host-Verzeichnisse. |
| Q9SDK | In `CODING_RULES.md` eine kurze Regel ergänzen: „Q9-Textdateien beenden Zeilen mit CR; C-Code schreibt `'\n'`, öffnet Binärdateien mit `"b"` und liest CR, LF und CR LF; Quelltexte in Git sind LF.“ Den Arbeitsplanpunkt mit dem PR abhaken. |
