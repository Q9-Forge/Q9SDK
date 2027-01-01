# Q9-Forge: Architekturideen

English version: [IDEAS.md](IDEAS.md)

**Datum:** 09.12.2026  
**Status:** Konzept / zukünftige Erweiterungen

## 1. Zielsetzung

Q9 soll um ausgewählte Unix- und POSIX-Funktionalitäten erweitert werden, ohne die grundlegende Architektur des Systems aufzugeben.

Dabei gelten folgende Grundsätze:

- Möglichst hohe Kompatibilität zum klassischen System.
- Erweiterungen möglichst über optionale Systemmodule.
- Minimale Änderungen am Kernel.
- Bestehende Dateisysteme und Datenträgerformate beibehalten.
- Vereinfachung zukünftiger Unix-Portierungen.
- Architekturübergreifende Implementierung für alle Q9-Kernel.

## 2. Root-Namespace und Mountpoints

### 2.1 Root-Dateisystem

Ein vorhandenes RBF-Dateisystem wird als Root-Dateisystem unter `/` eingebunden.

Ein zusätzliches virtuelles Root-Dateisystem oder ein eigener Filemanager ist dafür nicht erforderlich.

Beispiel:

| Klassischer Pfad | Neuer Pfad |
|---|---|
| `/dd/CMDS` | `/CMDS` |
| `/dd/SYS` | `/SYS` |
| `/dd/DEVS` | `/DEVS` |
| `/dd/USR` | `/USR` |

Die klassischen Gerätepfade sollen möglichst weiterhin unterstützt werden.

### 2.2 Mountpoints

Weitere Geräte und Dateisysteme können an vorhandenen Verzeichnissen eingebunden werden.

Beispiel:

| Mountpoint | Gerät |
|---|---|
| `/` | `/dd` |
| `/dev/h1` | `/h1` |
| `/dev/floppy` | `/d0` |
| `/dev/usb0` | `/u0` |
| `/home` | `/h2` |

Die vorhandenen Filemanager, Treiber und Device-Deskriptoren bleiben weitgehend unverändert.

### 2.3 Mount-Tabelle im Init-Modul

Das vorhandene `Init`-Modul soll optional um eine statische Mount-Tabelle erweitert werden.

Vorgesehene Eigenschaften:

- Optionaler Offset auf die Mount-Tabelle.
- Abwärtskompatibilität mit vorhandenen Init-Modulen.
- Definition des Root-Dateisystems.
- Definition weiterer initialer Mountpoints.
- Optionale Mount-Flags für spätere Erweiterungen.

Der Kernel muss die Mount-Tabelle nicht selbst interpretieren. Dies übernimmt der MountMgr.

Ein separates RootInit-Modul ist damit nicht erforderlich.

## 3. MountMgr als P2-Erweiterungsmodul

Die Mount-Verwaltung soll als optionales P2-Systemmodul implementiert werden.

**Arbeitstitel:** `MountMgr`

Aufgaben:

- Initialisierung während der Phase 2 des Bootvorgangs.
- Auslesen der statischen Mount-Tabelle aus dem Init-Modul.
- Aufbau einer dynamischen Mount-Tabelle.
- Registrierung einer Pfadauflösungsfunktion beim I/O-Manager.
- Verwaltung von Mountpoints zur Laufzeit.
- Unterstützung symbolischer Links.
- Bereitstellung zusätzlicher Systemaufrufe, gegebenenfalls über `Q$SSvc`.

Der I/O-Manager erhält dafür eine kleine, dokumentierte Erweiterungsschnittstelle.

Ist das MountMgr-Modul nicht geladen, arbeitet Q9 weiterhin nach dem klassischen Prinzip.

Langfristig könnte sich MountMgr zu einem allgemeinen Namespace-Manager entwickeln.

### 3.1 Kompatibilität zum klassischen System

Es soll untersucht werden, ob die klassischen Kernel bereits geeignete Erweiterungsschnittstellen besitzen.

Insbesondere:

- P2-Initialisierung.
- Dynamische Registrierung von Systemaufrufen.
- Erweiterungsmöglichkeiten des I/O-Managers.
- Möglichkeit zur Beeinflussung der Pfadauflösung.
- Nachträgliche Initialisierung über `p2init`.

Idealerweise könnte MountMgr auch auf dem klassischen System eingesetzt werden. Dies ist derzeit noch nicht verifiziert.

### 3.2 Systemkommandos

Neue Kommandos:

```sh
mount /h1 /dev/h1
umount /dev/h1
mount
```

Ohne Parameter zeigt `mount` die aktuelle Mount-Tabelle an.

### 3.3 Offene Detailfragen

- Verschachtelte Mountpoints.
- Mehrfaches Einhängen eines Dateisystems.
- Verhalten von `..` an Mount-Grenzen.
- Relative Pfadauflösung.
- Gleichzeitige Unterstützung klassischer Gerätepfade.
- Verhalten beim Aushängen eines verwendeten Dateisystems.
- Synchronisation bei parallelen Dateisystemzugriffen.

## 4. Hardlinks

### 4.1 Vorhandene RBF-Strukturen

RBF besitzt bereits einen Link-Zähler im File Descriptor:

```text
FD.LNK
```

Verzeichniseinträge enthalten einen Verweis auf den File Descriptor. Mehrere Verzeichniseinträge können daher grundsätzlich auf denselben File Descriptor verweisen.

Eine Änderung des RBF-Datenträgerformats sollte hierfür nicht erforderlich sein.

### 4.2 Implementierung

Beim Erstellen eines Hardlinks:

- Neuen Verzeichniseintrag anlegen.
- Auf den vorhandenen File Descriptor verweisen.
- `FD.LNK` inkrementieren.

Beim Löschen eines Hardlinks:

- Verzeichniseintrag entfernen.
- `FD.LNK` dekrementieren.
- Datenblöcke und File Descriptor erst freigeben, wenn keine Links und keine offenen Referenzen mehr existieren.

Alle Hardlinks sind gleichberechtigt. Keiner der Einträge ist bevorzugt.

Hardlinks über Dateisystemgrenzen hinweg sind nicht möglich.

Hardlinks auf Verzeichnisse sollen zunächst nicht erlaubt werden.

### 4.3 Kompatibilitätstests

Zu untersuchen sind:

- Verhalten des klassischen RBF-Managers.
- Verhalten des klassischen `dcheck`.
- Behandlung mehrfach referenzierter File Descriptoren.
- Korrekte Freigabe der Datenblöcke.
- Verhalten bei geöffneten Dateien.
- Überlauf des Link-Zählers.
- Konsistenz bei unterbrochenen Schreiboperationen.

Hierfür sollen gezielt RBF-Testimages mit mehreren Hardlinks erstellt werden.

## 5. Symbolische Links

Symbolische Links sollen zentral in der Pfadauflösung unterstützt werden, nicht innerhalb einzelner Shells.

Dadurch können auch bestehende Programme symbolische Links transparent verwenden.

### 5.1 Speicherung

Die Speicherung soll möglichst ohne Änderung des RBF-Datenträgerformats erfolgen.

Eine mögliche Implementierung ist eine speziell gekennzeichnete Datei, die den Zielpfad enthält.

Die genaue Kennzeichnung muss noch festgelegt werden.

### 5.2 Eigenschaften

- Absolute und relative Zielpfade.
- Links auf Dateien und Verzeichnisse.
- Links über Dateisystemgrenzen hinweg.
- Links auf noch nicht vorhandene Ziele.
- Erkennung zyklischer Verweise.
- Begrenzung der maximalen Auflösungstiefe.
- Löschen eines Links unabhängig vom Ziel.

### 5.3 POSIX-Schnittstellen

Vorgesehene Funktionen:

```c
link()
unlink()
symlink()
readlink()
stat()
lstat()
```

Die erforderlichen nativen Q9-Systemaufrufe beziehungsweise Filemanager-Schnittstellen sind noch zu definieren.

## 6. Erweiterung der Systemkommandos

### 6.1 Neues Kommando ln

Erstellen eines Hardlinks:

```sh
ln datei neuername
```

Erstellen eines symbolischen Links:

```sh
ln -s /CMDS /bin
```

Zum Löschen eines Links wird das vorhandene `del`-Kommando verwendet.

Ein separates Löschkommando ist nicht erforderlich.

### 6.2 Erweiterung von dir

Das vorhandene `dir`-Kommando soll in der ausführlichen Darstellung zusätzliche Informationen anzeigen:

- Hardlink-Zähler.
- File-Descriptor-Sektor, optional.
- Kennzeichnung symbolischer Links.
- Zielpfad symbolischer Links.

Beispiel einer möglichen Darstellung:

```text
Name          Links   Size     Target
-------------------------------------------
test.c            2   4096
testcopy.c        2   4096
bin               1            -> /CMDS
```

Das genaue Ausgabeformat ist noch festzulegen.

## 7. Logische und physische Verzeichnisnavigation

Die Pfadauflösung auf Betriebssystemebene soll grundsätzlich physisch erfolgen.

Die Shell kann zusätzlich eine logische Verzeichnisnavigation unterstützen.

Analog zu Bash:

```sh
cd -L
cd -P
```

- `-L`: Logische Navigation unter Beibehaltung des verwendeten Link-Pfades.
- `-P`: Physische Navigation anhand des tatsächlichen Zielverzeichnisses.

Eine dauerhafte Einstellung soll über die Shell-Konfiguration möglich sein.

Bash unterstützt dies bereits über:

```sh
set -P
set +P
```

Eine entsprechende Funktionalität kann auch in die klassische Q9-Shell integriert werden.

## 8. Unix-kompatible Verzeichnisstruktur

Durch symbolische Links und Mountpoints kann eine Unix-kompatible Verzeichnisstruktur zusätzlich zur klassischen Struktur bereitgestellt werden.

Beispiel:

```text
/
|-- CMDS
|-- SYS
|-- DEVS
|-- USR
|-- bin  -> /CMDS
|-- etc  -> /SYS
|-- dev/
|-- home/
|-- tmp/
|-- usr/
    |-- bin/
    |-- lib/
    |-- include/
```

Die konkreten Zuordnungen sollen konfigurierbar sein.

Dateien müssen nicht mehrfach installiert werden.

## 9. Shebang-Unterstützung

Die POSIX-Prozessstartfunktionen sollen um die Unterstützung von Interpreter-Skripten erweitert werden.

Beispiele:

```sh
#!/bin/bash
```

```sh
#!/CMDS/RunQ
```

Beim Start einer entsprechenden Datei wird der angegebene Interpreter mit dem Skriptpfad aufgerufen.

Die Implementierung soll möglichst zentral erfolgen, sodass sie nicht von einer bestimmten Shell abhängig ist.

## 10. Bash-Portierung

Eine ältere GNU-Bash-Version soll auf Q9 portiert werden.

Vermutlich existiert bereits eine ältere Portierung von Bash auf das klassische System, möglicherweise Version 1.10.12.

Vorgesehene Schritte:

- Vorhandene Portierung und ihre README untersuchen.
- Ursprünglichen Entwickler identifizieren.
- Gegebenenfalls Kontakt zum Entwickler aufnehmen.
- Verfügbarkeit des damaligen Sourcecodes klären.
- Lizenzbedingungen prüfen.
- Portierung mit QCC und der Q9-POSIX-Library durchführen.
- Fehlende POSIX-Funktionalitäten ergänzen.

Die klassische Shell bleibt weiterhin Bestandteil von Q9.

## 11. RunQ – QCC Intermediate Code Interpreter

Für den Stack-basierten Zwischencode des QCC-Compilers soll ein Interpreter entwickelt werden.

**Arbeitstitel:** `RunQ`

### 11.1 ASCII-Zwischencode

Das vorhandene lesbare IR-Format bleibt erhalten.

Einsatzgebiete:

- Compilerentwicklung.
- Debugging.
- Analyse des generierten Codes.
- Architekturunabhängige Tests.
- Optimierungsentwicklung.

### 11.2 Binärer Bytecode

Zusätzlich soll ein kompaktes binäres Format definiert werden.

Eigenschaften:

- Architekturunabhängiger Bytecode.
- Zum klassischen Format kompatibler Modulheader.
- Eigene Modul-Sprachkennung.
- Modul-CRC.
- Definierte Byte-Reihenfolge.
- Versionierung des Bytecode-Formats.

Als mögliche Sprachkennung wurde `0x10` diskutiert. Die Verfügbarkeit dieser Kennung muss anhand der Modulspezifikation überprüft werden.

Ein einfacher IR-Assembler könnte ASCII-IR in binären Bytecode umwandeln.

### 11.3 Interpreter-Zuordnung

So wie gepackte BASIC-Module über ihr Laufzeitmodul starten, soll die Shell geeignete Interpreter automatisch auswählen können.

Eine konfigurierbare Zuordnung könnte beispielsweise in `SYS/runtimes` gespeichert werden:

```text
0x10 RunQ
```

Dadurch können später weitere Interpreter ergänzt werden, ohne die Shell erneut kompilieren zu müssen.

### 11.4 Langfristige Ziele

- Portable Q9-Anwendungen.
- Ausführung desselben Bytecodes auf verschiedenen CPU-Architekturen.
- Vergleich zwischen interpretiertem und nativ kompiliertem Code.
- Gemeinsame Testbasis für die QCC-Backends.
- Optionale spätere JIT-Implementierung.

## 12. Vorgeschlagene Implementierungsreihenfolge

| Phase | Aufgabe |
|---|---|
| 1 | Vorhandene RBF-Hardlink-Unterstützung untersuchen |
| 2 | Hardlink-Systemfunktion und `ln` implementieren |
| 3 | `dir` und `dcheck` erweitern beziehungsweise testen |
| 4 | P2-Erweiterungsmechanismus und I/O-Hooks untersuchen |
| 5 | MountMgr-Grundstruktur implementieren |
| 6 | Init-Modul um optionale Mount-Tabelle erweitern |
| 7 | Root-Namespace und Mountpoints implementieren |
| 8 | Symbolische Links implementieren |
| 9 | POSIX-Schnittstellen und Shebang ergänzen |
| 10 | Unix-kompatible Verzeichnisstruktur einrichten |
| 11 | Bash portieren |
| 12 | RunQ und binären QCC-Bytecode entwickeln |

RunQ kann unabhängig von den Dateisystemerweiterungen parallel entwickelt werden.

## 13. Zusammenfassung

Q9 soll seine klassische Architektur beibehalten und durch optionale, möglichst kompatible Systemmodule um moderne Funktionalitäten erweitert werden.

Die zentrale Idee ist eine erweiterbare Pfadauflösung, welche Root-Namespace, Mountpoints und symbolische Links unterstützt.

Zusammen mit nativen RBF-Hardlinks, POSIX-Funktionalitäten, Bash und RunQ entsteht eine flexible Umgebung für klassische Anwendungen, Unix-Portierungen und neue architekturunabhängige Q9-Anwendungen.
