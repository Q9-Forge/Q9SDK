# Q9 installer

German version: [README_de.md](README_de.md)

Menu and helpers of the Q9 installer (concept: `DOC/07_installer.md`). Started with
`q9install.sh` in the SDK root; needs Python 3 with curses and offers to set it up when it
is missing. Without the SDK, the start script fetches it (no Git needed):

```sh
curl -fsSL https://raw.githubusercontent.com/Q9-Forge/Q9SDK/main/q9get.sh | sh
# Debian/Ubuntu without curl:
sudo apt update && sudo apt install -y curl && curl -fsSL https://raw.githubusercontent.com/Q9-Forge/Q9SDK/main/q9get.sh | sh
```

```sh
./q9install.sh                  # wizard (one question per page), env after "Install now? Y"
./q9install.sh expert           # expert mode: the whole menu, summary, env (q9 menu --expert)
./q9install.sh menuconfig       # only the menu
./q9install.sh profiles         # ready-made choices in configs/
./q9install.sh defconfig sdk    # take one of them
./q9install.sh summary          # what is chosen and what will be set up
./q9install.sh env              # q9env.sh and ~/Q9/bin (command q9) into .zshrc/.bashrc, settings into ~/.config/q9/env.sh
./q9install.sh env --remove     # take both out again
python3 installer/test_install.py
```

| File | Purpose |
|---|---|
| `Kconfig` | the menu, every line with a help text (`?`), every section with a sentence on top: development computers (this one native, others prepared), level, targets with emulator, cross systems, Q9 native, Microware path, extras, settings |
| `q9.sh` | the command `q9` (launcher in `~/Q9/bin`, written by `env`): `q9 menu [--expert]`, `summary`, `install`, `doctor`, `setup`, `emu`, `update`, `env`, `sdk`, `help` |
| `q9wizard.py` | the wizard: what it should be, targets, development computers, Microware (SDK only, looked for), extras, summary |
| `q9menu.py` | starts the menu (Kconfiglib menuconfig) with key hints in plain words |
| `q9config.py` | applies a profile, prints the summary and the plan; holds the table of packages per cross system and host (`q9config.py hosts`), looks for the Microware installation |
| `configs/` | profiles: `try_all`, `dev_arm`, `sdk` |
| `kconfiglib/` | Kconfiglib 14.1.0 (`kconfiglib.py`, `menuconfig.py`), ISC license (`LICENSE.txt`) |
| `test_install.py` | tests of the menu rules, the profiles and the plan |

The choice is kept in `.config` beside `q9install.sh` (`Q9_INSTALL_CONFIG` selects another file).
Step 1 only chooses; installing packages, sources, images and emulators follows.
Microware compilers are never installed; only their path is entered.
