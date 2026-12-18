# Q9-Installer

Englische Fassung: [README.md](README.md)

Menü und Hilfsprogramme des Q9-Installers (Konzept: `DOC/07_installer_de.md`). Gestartet
mit `q9install.sh` im Wurzelordner des SDK; braucht Python 3 mit curses und bietet an, es
einzurichten, wenn es fehlt. Ohne SDK holt es das Startskript (ohne Git):

```sh
curl -fsSL https://raw.githubusercontent.com/Q9-Forge/Q9SDK/main/q9get.sh | sh
# Debian/Ubuntu ohne curl:
sudo apt update && sudo apt install -y curl && curl -fsSL https://raw.githubusercontent.com/Q9-Forge/Q9SDK/main/q9get.sh | sh
```

```sh
./q9install.sh                  # Assistent (eine Frage je Seite), nach „Install now? Y“ env
./q9install.sh expert           # Expertenmodus: ganzes Menü, Zusammenfassung, env (q9 menu --expert)
./q9install.sh menuconfig       # nur das Menü
./q9install.sh profiles         # fertige Auswahlen in configs/
./q9install.sh defconfig sdk    # eine davon übernehmen
./q9install.sh summary          # was gewählt ist und was eingerichtet wird
./q9install.sh env              # q9env.sh und ~/Q9/bin (Befehl q9) in .zshrc/.bashrc, Einstellungen in ~/.config/q9/env.sh
./q9install.sh env --remove     # beides wieder herausnehmen
python3 installer/test_install.py
```

| Datei | Zweck |
|---|---|
| `Kconfig` | das Menü, jede Zeile mit Hilfetext (`?`), jeder Abschnitt mit einem Satz oben: Entwicklungsrechner (dieser nativ, weitere vorbereitet), Stufe, Targets mit Emulator, Cross-Systeme, Q9 nativ, Microware-Pfad, Extras, Einstellungen |
| `q9.sh` | der Befehl `q9` (Starter in `~/Q9/bin`, von `env` geschrieben): `q9 menu [--expert]`, `summary`, `install`, `doctor`, `setup`, `emu`, `update`, `env`, `sdk`, `help` |
| `q9wizard.py` | der Assistent: Was soll es sein, Zielsysteme, Entwicklungsrechner, Microware (nur SDK, wird gesucht), Extras, Zusammenfassung |
| `q9menu.py` | startet das Menü (menuconfig von Kconfiglib) mit verständlicher Tastenleiste |
| `q9config.py` | übernimmt ein Profil, gibt Zusammenfassung und Plan aus; enthält die Tabelle der Pakete je Cross-System und Host (`q9config.py hosts`), sucht die Microware-Installation |
| `configs/` | Profile: `try_all`, `dev_arm`, `sdk` |
| `kconfiglib/` | Kconfiglib 14.1.0 (`kconfiglib.py`, `menuconfig.py`), ISC-Lizenz (`LICENSE.txt`) |
| `test_install.py` | Tests der Menüregeln, der Profile und des Plans |

Die Auswahl steht in `.config` neben `q9install.sh` (`Q9_INSTALL_CONFIG` wählt eine andere Datei).
Schritt 1 wählt nur aus; das Installieren von Paketen, Quellen, Images und Emulatoren folgt.
Microware-Compiler werden nie installiert, nur ihr Pfad wird eingetragen.
