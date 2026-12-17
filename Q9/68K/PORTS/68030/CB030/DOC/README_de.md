# Q9 für das CB030 (68K CB030)

English version: [README.md](README.md)

Q9 ist ein kleines Echtzeit-Multitasking-System. Diese Distribution bringt Q9 auf das CB030,
einen Einplatinenrechner mit MC68030 von Bill Shen; vorerst startet sie in Q9-Flux-68k
(`q9.exe`), dem Emulator des Boards, auf einem Mac.

| Teil | Dateien |
|---|---|
| Boot-ROM | `q9rom.bin` (512 KB: Startcode von Q9-Boot, dahinter Kernel und Bootmodule) |
| Platte | `disk.img` (CompactFlash, RBF mit 512-Byte-Sektoren und der Ebene MIN, 32 MiB) |
| Start | `run.sh` |
| Ebene MIN | `CMDS` (Befehle, kein Compiler), `SYS` (startup, password, motd, errmsg, Handbuchseiten) |
| Prüfung | `SHA256SUMS`, `BUILD.txt` (Version und Quell-Commits) |

Das ROM enthält keinen Microware-Code: sein Startcode ist Q9-Boot `src/boot/cb030_rom.a`, gebaut
mit der QCC-Kette. `CMDS` und `SYS` liegen auch entpackt bei, damit weitere Ebenen dazukommen
und mit dem Werkzeug `rbf` aus Q9-Tools eine neue `disk.img` geschrieben werden kann. Die Ebene
`DEV` (der native Compiler) gehört noch nicht zu dieser Distribution.

## Was du brauchst

`q9.exe` aus dem Zusatzpaket `flux` (nach `EMU/` entpacken, oder `qmake flux` und
`qmake install` in `$Q9SDK/DEVTOOLS`).

Installation und Start: [INSTALL_de.md](INSTALL_de.md). Quellcode: das Repository `Q9SDK` mit
`git clone --recurse-submodules` klonen.
