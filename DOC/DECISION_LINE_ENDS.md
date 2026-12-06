# Decision: line ends in Q9 text files (CR or LF)

German version: [DECISION_LINE_ENDS_de.md](DECISION_LINE_ENDS_de.md)

Workplan item: General → "Line ends in files: decide LF or CR" (Who: afoe).
Status: **open – decision by afoe**. This paper only collects facts and gives a recommendation.

Sources read (Q9SDK `SRC/` submodule pins of `6fa919e`): Q9-QCC `a66bb22`, Q9-OS `885cbc1`,
Q9-Tools `05959f7`, Q9-Flux `b71c260`; the DriveWire server repository for the RFM protocol.
Paths below are relative to the repository named in front of them.

## 1. Short answer

Recommended: **Option A with tolerant reading.** CR (`$0D`) is the line end of a Q9 text file on
every CPU. The C library translates `'\n'` in text streams (CR in files and pipes, CR LF on
terminals) and leaves binary streams (`"b"`) untouched. Every read path accepts CR, LF and CR LF.
Sources in the Git repositories stay LF; the toolchain already reads all three forms.

The system side already works this way. The open work lies in the three C libraries and in a few
tools.

## 2. Facts

### 2.1 The two meanings of `'\n'`

| Compiler | `'\n'` | `'\r'` | Evidence |
|---|---|---|---|
| QCC (all back ends) | 10 (LF) | 13 (CR) | Q9-QCC `Q9-FRONTEND-C/q9-qcir/data/qcc_p.c:6132`, `:9057` |
| Reference compiler (68k) | 13 (CR) | – | stated in Q9-QCC `Q9-QCLIB/68k/src/file.c:617-620` |

Reference programs therefore write CR without any translation. A QCC program that writes `'\n'`
needs the library to turn it into CR. Otherwise LF lands in the file.

### 2.2 The system: every line service ends at CR

| Part | Behaviour | Evidence |
|---|---|---|
| SCF 68k | end-of-record character `PD_EOR`; output of CR adds LF when `PD_ALF` is set | Q9-OS `manager/scf/scf_68k/q9scf.c:113`, `:484-497` |
| SCF ARM64 | `pd_eorch` = 13 (read-only), `pd_alf` set; `Q$WritLn` appends LF after CR; `Q$ReadLn` accepts CR, LF or CR LF as the end of a typed line | Q9-OS `manager/scf/scf_arm64/scf.c:18-27`, `:78`, `:108-122`; `driver/scf/scpl011/desc/term.json:12`, `:20`, `:23`; `manager/scf/scf_arm64/README.md:13` |
| SCF drivers (`sc68681`, `scpicns`, `scpl011`) | pass bytes through, no line-end logic | Q9-OS `driver/scf/*` |
| RBF 68k | `Q$ReadLn` / `Q$WritLn` stop at CR | Q9-OS `manager/rbf/rbf_68k/q9rbf.c:219`, `:1205-1207` |
| Pipes 68k | `Q$ReadLn` / `Q$WritLn` stop at CR | Q9-OS `manager/pipe/pipe_68k/q9pipe.c:125`, `:382` |
| FAT (ARM64) | `Q$ReadLn` / `Q$WritLn` stop at CR only | Q9-OS `fileman/fatfm/fatfm.c:243-248`, `:302` |
| DHF (guest side) | forwards `Q$ReadLn` / `Q$WritLn` to the host unchanged | Q9-OS `fileman/dhf/dhfmgr.c:150`, `:253-259` |
| DHF (host side, Q9-Flux) | byte-transparent; `Q$ReadLn` ends at CR **or** LF; `Q$WritLn` writes up to and including CR | Q9-Flux `Q9-Flux-Devices/DHF/src/dhf_host_fs.c:1144-1192` |
| RFM / DriveWire server | `READ`/`WRITE` binary; `READLN` ends at CR or LF and **returns CR**; `WRITLN` turns CR into host LF | DriveWire `docs/rfm-protocol.md:65-71`; Q9-OS `fileman/rfm/rfm.c:126-230` |
| ARM64 shell | strips CR or LF at the end of a line | Q9-OS `kernel/kernel_arm64/programs/shell.c:115` |

No file manager translates plain `Q$Read`/`Q$Write`. Only the line services and the host side of
RFM know about line ends.

### 2.3 The C libraries

| Library | Write to terminal | Write to file / pipe | Read (`getc`, `fgets`) | `"b"` |
|---|---|---|---|---|
| Q9-QCLIB 68k | LF, CR and CR LF → CR LF | unchanged (LF stays LF) | CR → LF, on **every** stream; CR LF gives **two** line ends | ignored |
| Q9-QCLIB ARM64 | unchanged (bare LF) | unchanged | no translation; `fgets` stops after CR or LF; CR LF gives two lines | ignored |
| Q9-QCLIB x86 | unchanged | unchanged | `fgets` stops after CR or LF; `puts` writes CR | ignored |
| Q9-Tools `ports/arm64` runtime | CR → CR LF (`printf`) | CR → CR LF also in redirected text files | CR LF counts as one line end | respected |

Evidence:
- Q9-QCC `Q9-QCLIB/68k/src/file.c`: header line 17 ("b" ignored), `qf_isterm` 170, `qf_out`
  190-241, `qf_fill` 289-292 (`Q$ReadLn` on terminals), `qf_getc` 506-507, `qf_gets` 659-666,
  `qf_puts` 798 (writes LF).
- Q9-QCC `Q9-QCLIB/arm64/src/stdio_arm64.c`: `fwrite` 171, `fgetc` 192, `puts` 230,
  `fgets` 233-248.
- Q9-QCC `Q9-QCLIB/x86/src/file.c`: `fgets` 279-294, `puts` 399-404.
- Q9-Tools `ports/arm64/runtime.c`: `emit` 164, `fopen` 248, `fgetc` 272-282, `fgets` 300-308,
  `puts` 486.

Side effects found while reading:
- 68k: `getc` turns every byte 13 into 10 even on a stream opened with `"rb"`. Binary data read
  byte by byte is changed. `fread` is not affected.
- 68k, ARM64 QCLIB, x86: a CR LF file (DOS, some host editors) gives an empty line after every
  line.
- A comment in the 68k library says that text copies made with the image tools already use CR
  (`file.c:659`).

### 2.4 Q9-Tools

- `SYSTEM`: 51 of 52 tools write their line ends explicitly as `'\015'`, 779 places in all
  (help texts, messages, output). This only fits a CR convention. `mbr` alone writes `'\n'`.
- `NETWORK`, `MEDIA`, `AI`, `DEVELOPMENT`: mixed, 182 CR places and 116 `'\n'` places.
- The tools that read lines strip CR **and** LF: `list.c:79`, `grep.c:144`, `pr.c:97`,
  `echo.c:80`, `qsort.c:61`, `qsort.c:122`.
- Known defect "cause 5" (Q9-Tools `STATUS.md:42`): the library turns `\n` into CR only on
  terminals, so files get LF. Affected: `build` 🟡 (`SYSTEM/STATUS.md:33`) and `grep` into a file
  (`SYSTEM/STATUS.md:50`). Cause: `fgets` turns the CR of a terminal line into LF
  (`file.c:659-666`), and `fputs` writes it unchanged into the file (`build.c:37`).
- `count` counts CR and LF each as a line end (`count.c:66-67`). On 68k a CR LF file counts double.
- `tr` works byte by byte with `fgetc` (`tr.c:69`) and therefore sees CR as LF on 68k.

### 2.5 QCC toolchain and sources

| Tool | LF | CR | CR LF | Evidence |
|---|---|---|---|---|
| `qcpp` | ✓ | ✓ (also `\` + CR) | ✓ | `Q9-FRONTEND-C/q9-qcpp/src/qcpp.c:647-667` |
| `qcir` | ✓ | CR is white space | ✓ | `Q9-FRONTEND-C/q9-qcir/data/qcc_p.c:266`, `:932` |
| `qr68k` | ✓ | ✓ | ✓ | `Q9-BACKEND-68K/q9-qr68k/src/qr68.c:805-810` |
| `qo68k` | ✓ | ✓ | ✓ (keeps the input form) | `Q9-BACKEND-68K/q9-qo68k/src/qo68.c:189-225` |
| `ql68k` (argument file) | ✓ | ✓ | ✓ | `Q9-BACKEND-68K/q9-ql68k/src/ql68.c:1975` |
| `qmake` | ✓ | ✓ | ✓ | `Q9-Make/src/qmake.c:206-209`, `:708` |
| `qcc` (configuration) | ✓ | ✓ | ✓ | `Q9-QCC/src/qcc.c:375`, `:412` |

The toolchain already reads all three forms. Its text outputs (`.i`, `.s`) are written with
`"w"`, its binary outputs with `"wb"`. Exception: `Q9-QCC/src/qcc_native_bridge_arm64.c:274-276`
copies files of any kind with `"r"`/`"w"`.

Git: all versioned text files are LF. The only CR LF files are third-party sources
(Q9-OS `fileman/fatfm/vendor/*`, Q9-Flux `third_party/slirp/...`); there are no CR-only files.
No repository sets `eol` in `.gitattributes`.

## 3. Options

| | A: CR in files, library translates | B: formalise status quo | C: LF in files |
|---|---|---|---|
| Line end in Q9 files | CR | mixed: CR from tools that write `'\015'`, LF from everything that writes `'\n'` | LF |
| Reference programs read Q9 files (`Q$ReadLn` stops at CR: shell scripts, startup files, editors) | ✓ | only files from CR tools | ✗ a whole LF file is one "line" |
| Q9 programs read reference files and disk images | ✓ | ✓ on 68k; ARM64 and x86 QCLIB return CR instead of `'\n'` | ✓ only with tolerant reading |
| Fits RBF, pipe, SCF and FAT line services | ✓ unchanged | partly | only if they also stop at LF: a change of service semantics |
| Same files on 68k, ARM64, x86 | ✓ | ✗ depends on the tool | ✓ |
| Host and Git interoperability (DHF) | host sees CR; convert when copying out, or a DHF text mode | mixed files | ✓ direct |
| DriveWire RFM | `READLN`/`WRITLN` already convert host LF ↔ guest CR; `READ`/`WRITE` stay binary | mixed | `WRITLN` would still write host LF; `READLN` turns LF into CR |
| C standard | conforms (text and binary streams may differ) | conforms, but inconsistent | conforms |
| Work | 3 libraries + `"b"` check + a few tools (section 5) | none; cause 5 stays open | 51+ tools (≈ 960 `'\015'` places), qclib, possibly managers; reference compatibility lost |

### Option A – CR in text files (recommended)

Pros:
- It matches what the system already does. RBF, pipes, SCF and FAT end a line at CR, and the
  SCF end-of-record character is fixed to 13 on ARM64.
- Reference programs and existing disk images keep working.
- The tools need almost no changes: `'\015'` stays correct, and `'\n'` becomes correct.
- The coding rule "numbers and layouts stay binary compatible" extends naturally to text files.
- `build` and `grep` become green without a change of their own.

Cons:
- Text files shared through DHF are CR on the host (shown as one line by `cat`/`less`). This
  needs a conversion when copying out, or later a text mode for DHF.
- Every binary `fopen` must use `"b"`. Otherwise translation can change data. Known case:
  `qcc_native_bridge_arm64.c:274-276`.

### Option B – status quo

Pros: no work now.
Cons: the defect stays (`build`, `grep`), the same program writes CR or LF depending on how it
was written, and the three libraries behave differently. This is the cause of the current
mixture, not a convention.

### Option C – LF everywhere

Pros: direct Git and host interoperability, close to the C and POSIX habit, no translation in files.
Cons:
- Reference programs and existing images no longer read Q9-written files line by line.
- Either the line services (RBF, pipe, FAT) learn to stop at LF too, which changes their meaning
  compared with the reference, or the shell reads LF scripts as a single line.
- The SCF end-of-record character stays CR.
- About 960 `'\015'` places in the tools have to change.
- DriveWire `READLN` turns host LF into CR anyway.

### Do 68k and ARM64/DHF need different answers?

No. Disks, FAT media and DHF directories are shared between the CPUs. A file written on ARM64
must be readable on 68k, and the reverse. The only real difference is the **host boundary**, and
that does not depend on the CPU. It is handled by tolerant reading and by a conversion at the
boundary.

## 4. Recommendation

1. **CR is the line end of Q9 text files**, on 68k, ARM64 and x86.
2. **The C library translates in text streams** (`"r"`, `"w"`, `"a"` without `"b"`):
   - writing `'\n'` gives CR in files and pipes and CR LF on terminals;
   - reading gives `'\n'` for CR, for LF and for CR LF (once);
   - binary streams (`"b"`) are never translated, neither on reading nor on writing.
3. **Every read path is tolerant**: C library, tools, toolchain (already done there).
4. **Host sources stay LF in Git.** The toolchain reads them directly. Copying text into an
   image converts LF → CR, as the image tools already do.
5. **DHF stays byte-transparent** (like RBF). A text conversion for host directories is a later,
   separate decision.

## 5. Checklist after the decision (for Option A)

| Repository | Work |
|---|---|
| Q9-QCC `Q9-QCLIB/68k` | `qf_out`: LF → CR on non-terminal text streams; CR LF → CR. Store `"b"` per stream and skip all translation for it, including `qf_getc` 506-507 and `qf_gets` 659-666. Read CR LF as one `'\n'`. Decide whether `fread`/`fwrite` translate on text streams (C standard: yes); then every binary open of the toolchain must use `"b"`. |
| Q9-QCC `Q9-QCLIB/arm64` | Add the same translation (none today); on terminals LF → CR LF (today a bare LF reaches the terminal). |
| Q9-QCC `Q9-QCLIB/x86` | The same; keep `puts` with CR. |
| Q9-QCC toolchain | Audit `fopen` without `"b"` for binary data: `Q9-QCC/src/qcc_native_bridge_arm64.c:274-276` → `"rb"`/`"wb"`. Run the self-host test on the target with CR intermediates (`.i`, `.s`). |
| Q9-Tools `ports/arm64` | `emit` (`runtime.c:164`): add LF after CR only on terminals, not in redirected files. |
| Q9-Tools `SYSTEM` | `count`: count CR LF once. Recheck `build` and `grep`, then close cause 5 in English and German (`STATUS.md:42`, `SYSTEM/STATUS.md:33`, `:50`; the same lines in `STATUS_de.md` and `SYSTEM/STATUS_de.md`). No mass change of `'\015'`. |
| Q9-Tools other groups | Before the library change, confirm that `'\n'` output gives CR in files. Afterwards the mixed `'\n'`/`'\015'` places are equivalent. |
| Q9-OS | No change needed: RBF, pipe, SCF and FAT already use CR. Optional, separate decision: FAT `Q$ReadLn` could also stop at LF for media written on a host. |
| Q9-Flux | No change needed. Optional: a text mode for DHF host directories. |
| Q9SDK | Add a short rule to `CODING_RULES.md`: "Q9 text files end lines with CR; C code writes `'\n'`, opens binary files with `"b"`, and reads CR, LF and CR LF; sources in Git are LF." Tick the workplan item with the PR. |
