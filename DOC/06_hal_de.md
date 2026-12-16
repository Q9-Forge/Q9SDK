# 6 Hardware-Abstraktion: Geräteklassen, HAL und universelle Treiber

English version: [06_hal.md](06_hal.md)

**Stand: Konzept zur Abstimmung; noch nichts davon ist gebaut.**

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
| **Geräteklasse** | eine Art von Gerät mit festen Funktionen, z. B. Konsole, Blockgerät, Takt (6.4) |
| **Gerät** | ein vorhandenes Exemplar einer Klasse, z. B. „Konsole 0 = DUART Kanal A“ |
| **HAL** | Hardware Abstraction Layer: Teil der Firmware (Q9-Boot), der die Geräte des Boards über eine feste **Aufrufschnittstelle** bereitstellt (6.5) |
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

Erste Fassung; jede Klasse hat wenige Funktionen, die für Booten und Betrieb
reichen. Weitere Funktionen kommen über Versionen dazu (6.5.3, Regel 5).

| Klasse | Funktionen | Q9-OS-Seite | erste Backends |
|---|---|---|---|
| `console` | `put`, `get`, `status` (Zeichen da / Platz frei), `config` (Baudrate, Handshake) | SCF-Treiber `q9con` | mc68681, 16550, pl011, esp32-uart, virtio-console |
| `block` | `info` (Sektorgröße, Anzahl), `read`, `write`, `flush` | RBF-Treiber `q9blk` | cf_ide (CB030), ata, sd, virtio-blk |
| `timer` | `start` (Periode), `ack`, `count` | Taktgeber des Kernels | 68681-Timer, PIT, generic timer, virtio (keiner, s. 6.7) |
| `rtc` | `get`, `set` | Uhr des Kernels | ds1302, pc-cmos, rtvirt |
| `video` | `info` (Format, Adresse, Größe), `mode`, `flush` (Bereich) | Bildschirmtreiber / WinMan | Q9-Frame, bcm, virtio-gpu |
| `input` | `read` (Ereignis: Taste, Maus) | Tastatur/Maus | ps2, usb-hid, virtio-input |
| `sound` | `info`, `play` (Puffer), `stop` | Ton-Manager | hda, pi400, Q9-Flux-Ton |
| `net` | `info` (MAC), `send`, `recv` | Netz-Manager | später |
| `hostfs` | wie DHF heute (Datei öffnen, lesen, schreiben …) | DHF-Manager | nur Emulator |
| `nvram` | `read`, `write` (Einstellungen) | Setup von Q9-Boot | i2c-eeprom, Datei im Flash |

## 6.5 Die HAL-Aufrufschnittstelle

### 6.5.1 Auffinden

Q9-Boot legt im Speicher eine **HAL-Tabelle** an und übergibt ihre Adresse dem
Kernel in den Boot-Informationen (wie heute Speicher und Bootgerät). Sie
beginnt mit einer Kennung, der Version und der Liste der Geräte:

| Feld | Inhalt |
|---|---|
| Kennung, Version | z. B. `Q9HL`, 1 |
| Board | Name des Ports (`CB030`), Prozessor |
| Geräteliste | je Gerät: Klasse, Nummer, Name (`term`, `c0`), Fähigkeiten, Interrupt (Vektor, Ebene), Zeiger auf die Funktionstabelle und den Gerätezustand |

Die Deskriptoren von Q9-OS nennen nur noch Klasse und Nummer
(„Konsole 0“), keine Adressen mehr; die stehen in der HAL.

### 6.5.2 Aufrufkonvention

Je Prozessorfamilie gilt die normale C-Aufrufkonvention von QCC bzw. des
Port-Compilers (68k: Argumente auf dem Stack, Ergebnis in `d0`; ARM64 und RV64:
Register nach ABI). Erster Parameter ist immer der Gerätezustand. Ergebnis ist
ein Q9-Fehlercode (`Q9_ERR_*`), 0 bei Erfolg.

### 6.5.3 Regeln für HAL-Funktionen

Weil die HAL im laufenden System aufgerufen wird, gelten feste Regeln:

1. **Kurz und nicht blockierend.** Eine Funktion wartet nie auf ein Ereignis;
   `get` ohne Zeichen meldet „nichts da“, `read` eines Blockgeräts darf nur so
   lange dauern wie der Baustein selbst braucht.
2. **Interrupts gehören dem Kernel.** Die HAL installiert im laufenden System
   keine Vektoren. Sie nennt für jedes Gerät Vektor und Ebene; der Kernel
   ruft im Interrupt `status`/`ack` des Geräts und weckt den wartenden Prozess.
3. **Kein eigener Speicher.** Den Gerätezustand legt Q9-Boot an und übergibt
   ihn; die HAL hat keine globalen Variablen außer der Tabelle.
4. **Wiedereintrittsfähig je Gerät.** Zwei Geräte dürfen gleichzeitig aufgerufen
   werden, ein Gerät nur einmal zur Zeit (das sichert der Treiber).
5. **Versioniert.** Neue Funktionen kommen hinten an die Tabelle; ein Treiber
   prüft die Version und lässt fehlende Funktionen weg.

### 6.5.4 Wo die HAL im Speicher liegt

Auf Boards mit langsamem ROM (CB030: EEPROM mit Wartezyklen) kopiert Q9-Boot
die HAL beim Start ins RAM und gibt diese Kopie weiter; das macht die Aufrufe
so schnell wie Q9-Code. Der Kernel schützt den Bereich wie ein Modul.

### 6.5.5 Folgen dieses Wegs

Die HAL in der Firmware ist gewollt einfach für neue Boards, hat aber Kosten,
die die Regeln oben klein halten:

| Folge | Was dagegen hilft |
|---|---|
| Ein zusätzlicher Funktionsaufruf je Zugriff | Blockgeräte übertragen ganze Sektoren, Konsolen mehrere Zeichen (`put` mit Puffer); Schätzung für den 68030 mit 25 MHz: Größenordnung 1–2 µs je Aufruf |
| Langsames ROM | Kopie im RAM (6.5.4) |
| Kein DMA, keine Warteschlangen in der ersten Fassung | spätere Version der Klasse mit `submit`/`complete` |
| Firmware und System müssen zusammenpassen | Version in der Tabelle, Prüfung beim Start; die Distribution liefert beides aus einem Stand |
| Ein Fehler in der HAL trifft das ganze System | HAL klein halten, je Backend Host-Tests wie heute in Q9-Boot |

## 6.6 Universelle Treiber in Q9-OS

Je Klasse ein Treiber, als normales Q9-Modul mit dem Manager der Klasse:

- `q9con` (SCF): ersetzt `sc68681`, `sc16550`, `scpl011`, `scesp32` …
- `q9blk` (RBF): ersetzt `qata`, `ata`, `sd` …
- Takt und Uhr: Kernel-Teil, statt `tkvirt`/`rtvirt` und Board-Code

Die heutigen Chip-Treiber bleiben, bis das Backend ihres Bausteins in Q9-Boot
läuft; dann wird ihr Code zum Backend umgebaut (er kennt den Baustein schon).
Ein Port kann für einzelne Geräte weiterhin einen eigenen Treiber nehmen, etwa
wenn ein Baustein DMA braucht.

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
`hostfs` und Q9-Frame, wo virtio nichts Passendes hat.

## 6.8 Was ein Port dazu liefert

Das BSP (Kapitel 5) beschreibt zusätzlich die HAL des Boards:

| Variable | Inhalt |
|---|---|
| `PORT_HAL` | die Backends, z. B. `console=mc68681:0xFFFFF000 block=cf_ide:0xFFFFE000 timer=mc68681` |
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

1. Variante A, B oder gemischt (6.7).
2. Liste und Funktionen der Klassen (6.4), vor allem `console`, `block`,
   `timer` als erste.
3. Feldgenaue Beschreibung der HAL-Tabelle und der Boot-Informationen (6.5.1).
4. Erster Prüfstein: eine `virt`-Maschine mit Q9-Boot, HAL-Backends für die
   gewählte Variante und `q9con`/`q9blk`; danach CB030 mit Backends für DUART
   und CompactFlash.
5. Prüfen der CB030-Speicherkarte am echten Board.
