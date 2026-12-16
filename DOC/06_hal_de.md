# 6 Hardware-Abstraktion: Geräteklassen, HAL und universelle Treiber

English version: [06_hal.md](06_hal.md)

**Stand: Konzept, am 16.12.2026 in diesen Punkten abgestimmt; noch nichts
davon ist gebaut.**

| abgestimmt | offen (6.10) |
|---|---|
| HAL in der Firmware (Q9-Boot) | virtio, Q9-VDEV oder gemischt |
| zehn Geräteklassen, alle optional außer `console` 0, mehrere Geräte je Klasse | Statuscodes je Klasse, Bits der Fähigkeiten |
| fünf Funktionen je Gerät: `info`, `read`, `write`, `getstat`, `setstat` | wer die Deskriptoren erzeugt (BSP oder Kernel) |
| feste QBOOT-Tabelle mit Abständen zur Basisadresse | feldgenauer Aufbau der Boot-Informationen |
| Bootablauf von Q9-Boot | |
| Übergabe der Basisadresse in zwei Registern, im Kernel als globale Variable | |
| je Klasse ein Q9-Treiber, je Gerät ein Deskriptor | |

Dieses Kapitel beschreibt, wie Q9 seine Hardware ansprechen soll, damit ein
neuer Rechner möglichst wenig neuen Code braucht: Q9 kennt eine feste Reihe von
**Geräteklassen**; je Klasse gibt es **einen universellen Treiber** in Q9-OS.
Den Unterschied zwischen den Rechnern trägt allein die **HAL** in der Firmware
(Q9-Boot) des Boards.

## 6.1 Ziel

1. **Ein Treiber je Geräteklasse, nicht je Chip.** Die Konsole des CB030
   (DUART 68681), des PCs (16550) und eines Emulators wird vom selben
   Q9-Treiber bedient.
2. **Neue Boards ohne neue Q9-OS-Treiber.** Ein Port braucht Startcode und die
   HAL-Teile für seine Bausteine in Q9-Boot; das System selbst bleibt gleich.
3. **Kein fremder Code.** Startcode, HAL und Treiber sind eigener Code; das
   heutige CB030-ROM mit Microware-Bibliotheken dient nur noch als Testcode
   (siehe 6.9).
4. **Emulatoren und echte Hardware gleich behandeln.** Für Q9-OS ist ein
   virtuelles Gerät im Emulator dasselbe wie ein echter Baustein: beide stehen
   hinter der HAL.

## 6.2 Begriffe

| Begriff | Bedeutung |
|---|---|
| **Geräteklasse** | eine Art von Gerät mit denselben fünf Funktionen, z. B. Konsole, Blockgerät, Uhr (6.4) |
| **Gerät** | ein vorhandenes Exemplar einer Klasse, z. B. „Konsole 0 = DUART Kanal A“ |
| **HAL** | Hardware Abstraction Layer: Teil der Firmware (Q9-Boot), der die Geräte des Boards über eine feste Tabelle und **Aufrufschnittstelle** bereitstellt (6.5) |
| **Backend** | der Teil der HAL, der eine Klasse für einen bestimmten Baustein umsetzt, z. B. `console/mc68681`, `block/cf_ide`, `console/virtio` |
| **universeller Treiber** | Q9-OS-Treiber einer Klasse; ruft nur die HAL auf und kennt keinen Baustein |
| **virtuelles Gerät** | Gerät eines Emulators (Q9-Flux, QEMU), das es nur als Modell gibt (6.7) |

## 6.3 Schichten

```
  Programm
     │  Q$Read, Q$Write, Q$GetStt …
  Dateimanager (SCF, RBF, …)               Q9-OS, unverändert
     │
  universeller Treiber je Klasse           Q9-OS, einer je Klasse
     │  HAL-Aufrufe (6.5)
 ─────────────────────────────────────────────────────────────────
  HAL in der Firmware (Q9-Boot)            je Board zusammengestellt
     ├─ Backend mc68681 ──► DUART          (echter Baustein, CB030)
     ├─ Backend cf_ide  ──► CompactFlash
     ├─ Backend virtio  ──► virtio-mmio    (Emulator, Variante A)
     └─ Backend q9vdev  ──► Q9-Gerät       (Emulator, Variante B)
```

Die Linie trennt, was für alle Rechner gleich ist (oben), von dem, was ein Port
liefert (unten). Q9-Boot nutzt dieselbe HAL auch selbst, um den Kernel zu laden
und seine Konsole zu betreiben; der Code ist also einmal vorhanden.

## 6.4 Geräteklassen

Q9-Boot kennt zehn Klassen. **Jede Klasse ist optional, außer `console` 0:**
Die erste Konsole gibt es immer, damit Ausgaben von Q9-Boot und System stets
zu sehen sind.

**In jeder Klasse sind mehrere Geräte möglich**, nummeriert ab 0: zwei
serielle Schnittstellen sind `console` 0 und 1, CompactFlash und SD-Karte
`block` 0 und 1, DHF und DriveWire `file` 0 und 1. Jedes Gerät hat seinen
eigenen Eintrag in der Tabelle, seinen eigenen Zustand und in Q9-OS seinen
eigenen Deskriptor; die Anzahl begrenzt nur die Tabelle.

| Nr. | Klasse | Geräte | Q9-OS-Seite |
|---|---|---|---|
| 1 | `console` | serielle Schnittstelle oder Konsole auf dem Framebuffer | SCF-Treiber `q9con` |
| 2 | `block` | Blockgeräte für RBF und ähnliche Dateimanager: CompactFlash, IDE/ATA, SD, Flash | RBF-Treiber `q9blk` |
| 3 | `file` | Dateigeräte, die selbst Dateien verwalten: DHF (Host-Dateisystem), DriveWire (DWIO) und ähnliche | Dateimanager-Treiber `q9file` |
| 4 | `clock` | Echtzeituhr und Timer | Uhr und Takt des Kernels |
| 5 | `nvram` | nichtflüchtige Einstellungen (I²C-EEPROM, Bereich im Flash) | `q9nv`, Setup von Q9-Boot |
| 6 | `net` | Netzwerk: Ethernet, WLAN | Netz-Treiber `q9net` |
| 7 | `sound` | Tonausgabe (PCM-Puffer), Klangerzeuger und MIDI | Ton-Treiber `q9snd` |
| 8 | `input` | Tastatur, Maus, Gamepad, als Ereignisse | Eingabe-Treiber `q9inp` |
| 9 | `video` | Grafik: Modus, Framebuffer, Palette, Bereich auffrischen | Bildschirm-Treiber `q9vid`, WinMan |
| 10 | `system` | Q9 booten (6.5.7), Neustart, Ausschalten, Watchdog, LEDs, Temperatur, CPU- und Speicherangaben | Teil des Kernels |

Optional heißt auch: Eine Klasse muss nicht gleich gebaut werden. Ein Port
liefert nur, was sein Board hat und was schon umgesetzt ist.

Abgrenzung: **USB** ist keine eigene Klasse, sondern der Transportweg hinter
`input`, `block` oder `net`; die HAL versteckt ihn. Die **Konsole auf dem
Framebuffer** bleibt `console` und nutzt intern `video` und `input`, damit
Q9-Boot auch ohne serielle Schnittstelle bedienbar ist (Pi 400, PC).

Später denkbar: `bus` (GPIO, I²C, SPI für eigene Hardware und Sensoren) und
`random` (Zufallszahlen aus der Hardware).

## 6.5 Die HAL-Aufrufschnittstelle

### 6.5.1 Funktionen eines Geräts

**Jedes Gerät hat dieselben fünf Funktionen**, gleich in welcher Klasse:

| Funktion | Aufgabe |
|---|---|
| `info` | Angaben zum Gerät lesen: Klasse, Name, Fähigkeiten, Größen (Sektorgröße und -anzahl, MAC-Adresse …) |
| `read` | Daten lesen: Zeichen (`console`), Sektoren (`block`), Dateidaten (`file`), Uhrzeit (`clock`), Einstellungen (`nvram`), Paket (`net`), Ereignis (`input`), Temperatur (`system`) |
| `write` | Daten schreiben, entsprechend; Tonpuffer (`sound`), Bildbereich (`video`) |
| `getstat` | Zustand abfragen, nach Code: Zeichen da, Platz frei, Medium gewechselt, Interruptstatus … |
| `setstat` | Zustand setzen, nach Code: Baudrate, Timer starten, Interrupt quittieren, Datei öffnen (`file`) … |

`getstat` und `setstat` folgen dem Vorbild der Q9-Statusaufrufe (`QSS_*`);
die Codes je Klasse werden in einer Tabelle festgelegt (6.10).

### 6.5.2 Die feste QBOOT-Tabelle

Q9-Boot legt eine **Tabelle mit festem Aufbau** an. Das System braucht nur
ihre **Basisadresse**; sie kommt in den Boot-Informationen mit (wie heute
Speicher und Bootgerät). Damit derselbe Aufbau auf jeder CPU gilt, stehen in
der Tabelle **keine Zeiger, sondern Abstände zur Basisadresse** (32 Bit). So
ist das Format auf 32- und 64-Bit-CPUs gleich, und Q9-Boot kann Tabelle, Code
und Gerätezustände als einen Block verschieben (6.5.5). Zahlen stehen in der
Bytefolge der CPU.

Kopf:

| Abstand | Größe | Feld |
|---|---|---|
| 0 | 4 | Kennung `Q9HL` |
| 4 | 2 | Version der Tabelle |
| 6 | 2 | Anzahl der Geräte |
| 8 | 4 | Größe des ganzen Blocks (Tabelle, Code, Zustände) |
| 12 | 4 | Abstand des Board-Namens (z. B. `CB030`) |
| 16 | 4 | Abstand der Geräteliste |

Ein Eintrag der Geräteliste (32 Byte):

| Abstand | Größe | Feld |
|---|---|---|
| 0 | 1 | Klasse (6.4) |
| 1 | 1 | Nummer innerhalb der Klasse (`console` 0, 1 …) |
| 2 | 2 | Fähigkeiten (Bits je Klasse, z. B. „kann schreiben“, „hat Interrupt“) |
| 4 | 8 | Name, z. B. `term`, `c0`, `dd` |
| 12 | 2 | Interrupt-Vektor (0 = keiner) |
| 14 | 2 | Interrupt-Ebene |
| 16 | 4 | Abstand der Funktionstabelle des Geräts |
| 20 | 4 | Abstand des Gerätezustands |
| 24 | 8 | frei für spätere Versionen |

Die Funktionstabelle eines Geräts enthält fünf Abstände in der Reihenfolge
`info`, `read`, `write`, `getstat`, `setstat`. Spätere Versionen hängen
weitere hinten an.

### 6.5.3 Aufrufkonvention

Je Prozessorfamilie gilt die normale C-Aufrufkonvention von QCC bzw. des
Port-Compilers (68k: Argumente auf dem Stack, Ergebnis in `d0`; ARM64 und RV64:
Register nach ABI). Alle fünf Funktionen haben dieselbe Form:

```c
int fn(void *state, uint32_t code, void *buffer, uint32_t *count);
```

`state` ist der Gerätezustand, `code` der Statuscode (`getstat`, `setstat`)
oder die Position (Sektor bei `block`, sonst 0), `buffer` und `count` Puffer und
Länge (bei Rückkehr die übertragene Länge). Ergebnis ist ein Q9-Fehlercode
(`Q9_ERR_*`), 0 bei Erfolg.

### 6.5.4 Regeln für HAL-Funktionen

Weil die HAL im laufenden System aufgerufen wird, gelten feste Regeln:

1. **Kurz und nicht blockierend.** Eine Funktion wartet nie auf ein Ereignis;
   `read` ohne Zeichen meldet „nichts da“, `read` eines Blockgeräts darf nur so
   lange dauern wie der Baustein selbst braucht.
2. **Interrupts gehören dem Kernel.** Die HAL installiert im laufenden System
   keine Vektoren. Sie nennt für jedes Gerät Vektor und Ebene; der Kernel
   fragt im Interrupt über `getstat` nach, quittiert über `setstat` und weckt
   den wartenden Prozess.
3. **Kein eigener Speicher.** Die HAL hat keine globalen Variablen; jedes
   Gerät hat seinen Zustand im Block der Tabelle.
4. **Wiedereintrittsfähig je Gerät.** Zwei Geräte dürfen gleichzeitig aufgerufen
   werden, ein Gerät nur einmal zur Zeit (das sichert der Treiber).
5. **Versioniert.** Neue Funktionen und Felder kommen hinten an; ein Treiber
   prüft die Version und lässt fehlende Funktionen weg.
6. **Lageunabhängig.** Weil der Block verschoben werden darf, ist der Code der
   HAL lageunabhängig und findet seine Daten nur über `state`.

### 6.5.5 Wo die HAL im Speicher liegt

Auf Boards mit langsamem ROM (CB030: EEPROM mit Wartezyklen) kopiert Q9-Boot
den Block beim Start ins RAM und übergibt die neue Basisadresse; das macht die
Aufrufe so schnell wie Q9-Code. Der Kernel schützt den Bereich wie ein Modul.

### 6.5.6 Folgen dieses Wegs

Die HAL in der Firmware ist gewollt einfach für neue Boards, hat aber Kosten,
die die Regeln oben klein halten:

| Folge | Was dagegen hilft |
|---|---|
| Ein zusätzlicher Funktionsaufruf je Zugriff | Blockgeräte übertragen ganze Sektoren, Konsolen mehrere Zeichen; Schätzung für den 68030 mit 25 MHz: Größenordnung 1–2 µs je Aufruf |
| Langsames ROM | Kopie im RAM (6.5.5) |
| Kein DMA, keine Warteschlangen in der ersten Fassung | später über `setstat`-Codes für Aufträge |
| Firmware und System müssen zusammenpassen | Version in der Tabelle, Prüfung beim Start; die Distribution liefert beides aus einem Stand |
| Ein Fehler in der HAL trifft das ganze System | HAL klein halten, je Backend Host-Tests wie heute in Q9-Boot |

### 6.5.7 Q9 booten

Q9-Boot startet das System über dieselben Geräte, die es später an Q9-OS
übergibt. Der Ablauf:

1. **Startcode:** Prozessor, Speicher und Vektoren einrichten, `console` 0
   öffnen, die HAL-Tabelle anlegen (bei langsamem ROM als Kopie im RAM).
2. **Bootquelle wählen:** Die Reihenfolge steht in `nvram` (Voreinstellung je
   Port, im Setup änderbar). Mögliche Quellen:

   | Quelle | Klasse | Was gelesen wird |
   |---|---|---|
   | ROM/Flash | `system` | Boot-Strom `q9boot` im ROM-Bereich |
   | Blockgerät | `block` n | Datei `q9boot` im Wurzelverzeichnis (RBF, FAT) |
   | Dateigerät | `file` n | Datei `q9boot` über DHF oder DriveWire |
   | Netzwerk | `net` n | `q9boot` per TFTP (später) |
   | Konsole | `console` n | `q9boot` über die serielle Schnittstelle (Notfall) |

3. **Laden:** den Boot-Strom `q9boot` (Kernel und Systemmodule) ins RAM lesen
   und die Modulköpfe prüfen; der Kernel prüft die Module danach selbst.
4. **Übergabe:** Sprung in den Kernel mit den **Boot-Informationen**: Kennung,
   Version, Speicherliste, Basisadresse der HAL-Tabelle, Bootgerät (Klasse und
   Nummer), Optionen aus `nvram`. Auch sie haben einen festen Aufbau mit
   Abständen, wie die Tabelle.
5. **Fehlschlag:** Gelingt keine Quelle, bleibt Q9-Boot auf `console` 0 mit
   seiner Kommandozeile (Quelle wählen, Setup, Speichertest).

Über `system` kann auch das laufende System Q9-Boot erreichen: `setstat` mit
den Codes für Neustart, Ausschalten oder „beim nächsten Start von Quelle X
booten“.

### 6.5.8 Übergabe an den Kernel

Die Basisadresse der Tabelle wird **nicht festgelegt, sondern übergeben**:

1. In Q9-Boot ist die Tabelle ein Label (`q9hl_table`); ihre Adresse setzt der
   Linker, Q9-Boot kennt sie also auf jeder Architektur.
2. Beim Sprung in den Kernel trägt Q9-Boot diese Adresse (oder die der
   RAM-Kopie) in die Boot-Informationen ein und legt zwei Werte in feste
   Register: die Kennung `Q9BI` und die Adresse der Boot-Informationen.
3. Der Kernel liest daraus die Basisadresse und legt sie in einer globalen
   Variable seiner Systemglobals ab. Treiber lesen sie dort direkt;
   Programme erfragen sie beim Kernel (`system`, `getstat`).

Die Register folgen der C-Aufrufkonvention der CPU; der Einsprung des Kernels
ist damit eine C-Funktion mit zwei Parametern, wie heute
`Q9X_KernelMain(signature, info_address)`:

| Architektur | Kennung | Boot-Informationen | Begründung |
|---|---|---|---|
| 68K | `d0` | `a0` | übliche 68k-Konvention; die C-ABI hat keine Registerparameter |
| X86 (32 Bit) | `eax` | `ebx` | wie Multiboot, das QEMU und GRUB schon so übergeben |
| ARM32 | `r0` | `r1` | erste Parameterregister (AAPCS) |
| ARM64 | `x0` | `x1` | erste Parameterregister (AAPCS64) |
| RV32, RV64 | `a0` | `a1` | erste Parameterregister (RISC-V-ABI) |
| XTENSA | `a2` | `a3` | erste Parameterregister (call0-ABI) |

Je Architektur ist nur dieser kleine Sprung-Teil eigener Code. Eine feste
Adresse scheidet aus, weil jedes Board RAM und ROM anders legt; Suchen nach der
Kennung im Speicher ist langsam und unsicher; ein Trap-Einsprung („BIOS-Nummer“)
sähe auf jeder Architektur anders aus und belegte einen Vektor, der im
laufenden System dem Kernel gehört.

## 6.6 Universelle Treiber und Deskriptoren in Q9-OS

**Zu jeder Klasse gibt es in Q9-OS einen Treiber, und zu jedem Gerät der
Tabelle einen Deskriptor.** So startet das System auf einem neuen Board, ohne
dass jemand einen Treiber schreibt:

| Klasse | Treiber | Deskriptoren, Beispiel |
|---|---|---|
| `console` | `q9con` (SCF) | `term` = Konsole 0, `t1` = Konsole 1 |
| `block` | `q9blk` (RBF) | `dd`/`c0` = Blockgerät 0 |
| `file` | `q9file` (zum Dateimanager des Geräts) | `h0` = Dateigerät 0 |
| `clock` | Teil des Kernels | – |
| `nvram` | `q9nv` | `nv0` |
| `net` | `q9net` | `eth0` |
| `sound` | `q9snd` | `snd0` |
| `input` | `q9inp` | `kbd0`, `mouse0` |
| `video` | `q9vid` | `gfx0` |
| `system` | Teil des Kernels | – |

Ein Deskriptor nennt nur Klasse und Nummer, keine Adressen; die stehen in der
Tabelle. Die heutigen Chip-Treiber (`sc68681`, `sc16550`, `qata` …) bleiben,
bis das Backend ihres Bausteins in Q9-Boot läuft; ihr Code wird dann zum
Backend. Ein Port kann für einzelne Geräte weiterhin einen eigenen Treiber
nehmen, etwa wenn ein Baustein DMA braucht.

## 6.7 Die virtuelle Schnittstelle der Emulatoren

Im Emulator steht hinter der HAL ein virtuelles Gerät. Für dessen
Registerschnittstelle gibt es zwei Wege; die Entscheidung ist offen.

### Variante A: virtio-mmio

Der offene Standard (OASIS virtio 1.x), den QEMU auf allen `virt`-Maschinen
anbietet, auch für m68k, ARM64 und RV64.

### Variante B: eigene Q9-Geräte („Q9-VDEV“)

Eine eigene, einfache Registerbeschreibung je Klasse, nach dem Vorbild von DHF
(Registerblock, Befehlsbyte startet einen synchronen Auftrag).

### Vergleich

| Punkt | A: virtio-mmio | B: Q9-VDEV |
|---|---|---|
| In QEMU vorhanden | ja, für Konsole, Block, Netz, Eingabe, Grafik, Zufall, 9p | nein; jedes Gerät muss ins eigene QEMU (wie heute DHF, Q9-Frame) |
| In Q9-Flux | muss nachgebaut werden | einfach, Q9-Flux hat schon solche Geräte |
| Backend in der HAL | aufwendiger: Warteschlangen (virtqueues), Feature-Aushandlung; rund 1–2 KB je Klasse, ein gemeinsamer Kern | sehr einfach: wenige Register je Klasse |
| Takt und Uhr | virtio hat keine; dafür Goldfish (QEMU m68k) oder Architektur-Timer | eigene Klasse |
| Geschwindigkeit | gut, Aufträge in Warteschlangen | gut genug, synchron |
| Pflege | Spezifikation von außen, stabil | eigene Spezifikation, eigene Pflege |
| Lizenz | offene Spezifikation | eigene |
| Nutzen außerhalb Q9 | andere Systeme laufen auf denselben Geräten | nur Q9 |

Mischformen sind möglich, etwa virtio für Konsole und Block, Q9-VDEV für
die Klasse `file` (DHF) und die Framebuffer-Konsole (Q9-Frame), wo virtio nichts Passendes hat.

## 6.8 Was ein Port dazu liefert

Das BSP (Kapitel 5) beschreibt zusätzlich die HAL des Boards:

| Variable | Inhalt |
|---|---|
| `PORT_HAL` | die Backends, z. B. `console=mc68681:0xFFFFF000 block=cf_ide:0xFFFFE000 clock=mc68681` |
| `PORT_BOOT` | Q9-Boot mit dieser HAL, statt eines fremden ROM-Abbilds |

Die Adressen im Beispiel sind die des CB030: DUART bei `$FFFFF000` (Ebene 3), CompactFlash bei `$FFFFE000`.

Das Ziel `boot` des BSP baut dann Q9-Boot mit den genannten Backends; die
Schicht MIN enthält die universellen Treiber.

## 6.9 Bezug zum Bestand

| Bestand | Rolle künftig |
|---|---|
| `Q9-Boot`: `qboot_hal.h` (`console_ops`, `storage_ops`, `net_ops`), `bios/console_uart.c`, `console_fb.c` | Ausgangspunkt der HAL; wird um Tabelle, Klassen und Regeln aus 6.5 erweitert |
| `Q9-Boot`: `cb030_startup.S`, `docs/cb030_hardware_map.md` | Startcode des CB030; die Speicherkarte ist eine Annahme und muss am echten Board geprüft werden (ROM laut OS-9-Port bei `$FE000000`, CompactFlash laut Q9-Deskriptoren bei `$FFFFE000`) |
| Q9-OS-Chip-Treiber (`sc68681`, `sc16550`, `ata`, `sd` …) | Wissen über die Bausteine für die Backends |
| Q9-OS `tkvirt`, `rtvirt`, `dhf`, `dwio` | erste virtuelle Geräte; je nach 6.7 Vorbild für Q9-VDEV |
| Q9-Flux-Devices (DHF, Q9-Frame, …) | Emulator-Seite der virtuellen Geräte |
| CB030-ROM aus dem OS-9-SDK | nur noch Testcode für uns selbst: Startcode und Bibliotheken stammen von Microware |

## 6.10 Offene Entscheidungen und nächste Schritte

1. Variante A, B oder gemischt für die Emulatoren (6.7).
2. Die Statuscodes für `getstat`/`setstat` je Klasse und die Bits der
   Fähigkeiten.
3. Wie die Deskriptoren entstehen: vom BSP beim Bau aus `PORT_HAL` erzeugt
   oder vom Kernel beim Start aus der Tabelle.
4. Feldgenauer Aufbau der Boot-Informationen (6.5.7); die Übergabe in
   Registern ist in 6.5.8 vorgeschlagen.
5. Erster Prüfstein: eine `virt`-Maschine mit Q9-Boot, HAL-Backends für
   `console`, `block` und `clock` sowie `q9con`/`q9blk`; danach CB030 mit
   Backends für DUART und CompactFlash.
6. Prüfen der CB030-Speicherkarte am echten Board.
7. **USB:** Q9-Boot braucht nur ein kleines USB (HID-Tastatur, Massenspeicher
   zum Booten vom Stick); der volle Stack (Controller xHCI, DWC2, später
   EHCI/OHCI; Bus-Kern; Klassen HID, MSC, CDC, Audio) läuft in Q9-OS nach
   `driver/usb/README.md` und liefert an die Klassen `input`, `block`,
   `console`/`net` und `sound`. Offen ist, wie er die USB-Geräte nach dem
   Start von der HAL übernimmt.
