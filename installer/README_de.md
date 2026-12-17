# Q9-Installer

Englische Fassung: [README.md](README.md)

Menü und Hilfsprogramme des Q9-Installers (Konzept: `DOC/07_installer_de.md`). Gestartet
mit `q9install.sh` im Wurzelordner des SDK; braucht Python 3 mit curses.

```sh
./q9install.sh                  # Menü, danach eine Zusammenfassung der Auswahl
./q9install.sh menuconfig       # nur das Menü
./q9install.sh profiles         # fertige Auswahlen in configs/
./q9install.sh defconfig sdk    # eine davon übernehmen
./q9install.sh summary          # was gewählt ist und was eingerichtet wird
python3 installer/test_install.py
```

| Datei | Zweck |
|---|---|
| `Kconfig` | das Menü: Host-System (erkannt), Stufe, Targets mit Emulator, Cross-Systeme, Q9 nativ, Microware-Pfad, Extras, Einstellungen |
| `q9config.py` | übernimmt ein Profil, gibt Zusammenfassung und Plan aus; enthält die Tabelle der Pakete je Cross-System und Host |
| `configs/` | Profile: `try_all`, `dev_arm`, `sdk` |
| `kconfiglib/` | Kconfiglib 14.1.0 (`kconfiglib.py`, `menuconfig.py`), ISC-Lizenz (`LICENSE.txt`) |
| `test_install.py` | Tests der Menüregeln, der Profile und des Plans |

Die Auswahl steht in `.config` neben `q9install.sh` (`Q9_CONFIG` wählt eine andere Datei).
Schritt 1 wählt nur aus; das Installieren von Paketen, Quellen, Images und Emulatoren folgt.
Microware-Compiler werden nie installiert, nur ihr Pfad wird eingetragen.
