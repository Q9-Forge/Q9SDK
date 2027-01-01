# Q9-Forge: architecture ideas

German version: [IDEAS_de.md](IDEAS_de.md)

**Date:** 2026-12-09  
**Status:** concept / future extensions

## 1. Goals

Q9 is to gain selected Unix and POSIX features without giving up the basic architecture of the system.

These principles apply:

- Highest possible compatibility with the classic system.
- Extensions in optional system modules where possible.
- Minimal changes to the kernel.
- Existing file systems and disk formats stay as they are.
- Future Unix ports become easier.
- One implementation across architectures for all Q9 kernels.

## 2. Root namespace and mount points

### 2.1 Root file system

An existing RBF file system is mounted as the root file system at `/`.

This needs neither an additional virtual root file system nor a file manager of its own.

Example:

| Classic path | New path |
|---|---|
| `/dd/CMDS` | `/CMDS` |
| `/dd/SYS` | `/SYS` |
| `/dd/DEVS` | `/DEVS` |
| `/dd/USR` | `/USR` |

The classic device paths should remain supported where possible.

### 2.2 Mount points

Further devices and file systems can be mounted on existing directories.

Example:

| Mount point | Device |
|---|---|
| `/` | `/dd` |
| `/dev/h1` | `/h1` |
| `/dev/floppy` | `/d0` |
| `/dev/usb0` | `/u0` |
| `/home` | `/h2` |

The existing file managers, drivers and device descriptors remain largely unchanged.

### 2.3 Mount table in the Init module

The existing `Init` module is to be extended by an optional static mount table.

Planned properties:

- Optional offset to the mount table.
- Backward compatibility with existing Init modules.
- Definition of the root file system.
- Definition of further initial mount points.
- Optional mount flags for later extensions.

The kernel does not have to interpret the mount table itself. MountMgr does this.

A separate RootInit module is therefore not needed.

## 3. MountMgr as a P2 extension module

Mount management is to be implemented as an optional P2 system module.

**Working title:** `MountMgr`

Tasks:

- Initialization during phase 2 of the boot process.
- Reading the static mount table from the Init module.
- Building a dynamic mount table.
- Registering a path resolution function with the I/O manager.
- Managing mount points at run time.
- Support for symbolic links.
- Providing additional system calls, possibly through `Q$SSvc`.

The I/O manager gets a small, documented extension interface for this.

If the MountMgr module is not loaded, Q9 keeps working in the classic way.

In the long term, MountMgr could grow into a general namespace manager.

### 3.1 Compatibility with the classic system

It is to be examined whether the classic kernels already have suitable extension interfaces.

In particular:

- P2 initialization.
- Dynamic registration of system calls.
- Ways to extend the I/O manager.
- Ways to influence path resolution.
- Later initialization through `p2init`.

Ideally, MountMgr could also be used on the classic system. This has not been verified yet.

### 3.2 System commands

New commands:

```sh
mount /h1 /dev/h1
umount /dev/h1
mount
```

Without parameters, `mount` shows the current mount table.

### 3.3 Open questions

- Nested mount points.
- Mounting one file system several times.
- Behaviour of `..` at mount boundaries.
- Relative path resolution.
- Support for classic device paths at the same time.
- Behaviour when a file system in use is unmounted.
- Synchronization of parallel file system accesses.

## 4. Hard links

### 4.1 Existing RBF structures

RBF already has a link counter in the file descriptor:

```text
FD.LNK
```

Directory entries contain a reference to the file descriptor. In principle, several directory entries can therefore refer to the same file descriptor.

This should not require a change of the RBF disk format.

### 4.2 Implementation

When a hard link is created:

- Create a new directory entry.
- Refer to the existing file descriptor.
- Increment `FD.LNK`.

When a hard link is deleted:

- Remove the directory entry.
- Decrement `FD.LNK`.
- Release the data blocks and the file descriptor only when no links and no open references are left.

All hard links are equal. None of the entries is preferred.

Hard links across file system boundaries are not possible.

Hard links to directories are not allowed for now.

### 4.3 Compatibility tests

To be examined:

- Behaviour of the classic RBF manager.
- Behaviour of the classic `dcheck`.
- Handling of file descriptors with several references.
- Correct release of the data blocks.
- Behaviour with open files.
- Overflow of the link counter.
- Consistency after interrupted write operations.

RBF test images with several hard links are to be created for this purpose.

## 5. Symbolic links

Symbolic links are to be supported centrally in path resolution, not inside individual shells.

Existing programs can then use symbolic links transparently as well.

### 5.1 Storage

Storage should not change the RBF disk format where possible.

One possible implementation is a specially marked file that contains the target path.

The exact marking is still to be defined.

### 5.2 Properties

- Absolute and relative target paths.
- Links to files and directories.
- Links across file system boundaries.
- Links to targets that do not exist yet.
- Detection of cyclic references.
- A limit for the resolution depth.
- Deleting a link independently of its target.

### 5.3 POSIX interfaces

Planned functions:

```c
link()
unlink()
symlink()
readlink()
stat()
lstat()
```

The native Q9 system calls or file manager interfaces needed for this are still to be defined.

## 6. Extension of the system commands

### 6.1 New command ln

Creating a hard link:

```sh
ln file newname
```

Creating a symbolic link:

```sh
ln -s /CMDS /bin
```

The existing `del` command deletes a link.

A separate delete command is not needed.

### 6.2 Extension of dir

The existing `dir` command is to show additional information in its detailed listing:

- Hard link counter.
- File descriptor sector, optional.
- Marking of symbolic links.
- Target path of symbolic links.

Example of a possible listing:

```text
Name          Links   Size     Target
-------------------------------------------
test.c            2   4096
testcopy.c        2   4096
bin               1            -> /CMDS
```

The exact output format is still to be defined.

## 7. Logical and physical directory navigation

Path resolution at operating system level is always physical.

The shell can additionally support logical directory navigation.

As in Bash:

```sh
cd -L
cd -P
```

- `-L`: logical navigation that keeps the link path used.
- `-P`: physical navigation by the actual target directory.

A permanent setting should be possible in the shell configuration.

Bash already supports this through:

```sh
set -P
set +P
```

The same feature can also be built into the classic Q9 shell.

## 8. Unix-compatible directory structure

Symbolic links and mount points can provide a Unix-compatible directory structure in addition to the classic one.

Example:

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

The actual assignments should be configurable.

Files do not have to be installed more than once.

## 9. Shebang support

The POSIX functions that start processes are to support interpreter scripts.

Examples:

```sh
#!/bin/bash
```

```sh
#!/CMDS/RunQ
```

When such a file is started, the named interpreter is called with the path of the script.

The implementation should be central where possible, so that it does not depend on a particular shell.

## 10. Bash port

An older GNU Bash version is to be ported to Q9.

An older port of Bash to the classic system probably exists already, possibly version 1.10.12.

Planned steps:

- Examine the existing port and its README.
- Identify the original developer.
- Contact the developer if appropriate.
- Find out whether the source code of that time is available.
- Check the licence terms.
- Port it with QCC and the Q9 POSIX library.
- Add missing POSIX features.

The classic shell remains part of Q9.

## 11. RunQ: interpreter for the QCC intermediate code

An interpreter is to be developed for the stack-based intermediate code of the QCC compiler.

**Working title:** `RunQ`

### 11.1 ASCII intermediate code

The existing readable IR format is kept.

Uses:

- Compiler development.
- Debugging.
- Analysis of the generated code.
- Tests independent of the architecture.
- Development of optimizations.

### 11.2 Binary bytecode

In addition, a compact binary format is to be defined.

Properties:

- Bytecode independent of the architecture.
- Module header compatible with the classic format.
- Its own module language code.
- Module CRC.
- Defined byte order.
- Versioned bytecode format.

`0x10` was discussed as a possible language code. Whether this code is free must be checked against the module specification.

A simple IR assembler could convert ASCII IR into binary bytecode.

### 11.3 Assignment of interpreters

Just as packed BASIC modules start through their runtime module, the shell is to select suitable interpreters automatically.

A configurable assignment could be stored in `SYS/runtimes`, for example:

```text
0x10 RunQ
```

Further interpreters can then be added later without recompiling the shell.

### 11.4 Long-term goals

- Portable Q9 applications.
- Running the same bytecode on different CPU architectures.
- Comparison between interpreted and natively compiled code.
- A common test base for the QCC back ends.
- Optional JIT implementation later.

## 12. Proposed order of implementation

| Phase | Task |
|---|---|
| 1 | Examine the existing RBF hard link support |
| 2 | Implement the hard link system function and `ln` |
| 3 | Extend or test `dir` and `dcheck` |
| 4 | Examine the P2 extension mechanism and I/O hooks |
| 5 | Implement the basic structure of MountMgr |
| 6 | Extend the Init module by an optional mount table |
| 7 | Implement the root namespace and mount points |
| 8 | Implement symbolic links |
| 9 | Add POSIX interfaces and shebang |
| 10 | Set up the Unix-compatible directory structure |
| 11 | Port Bash |
| 12 | Develop RunQ and the binary QCC bytecode |

RunQ can be developed in parallel, independently of the file system extensions.

## 13. Summary

Q9 is to keep its classic architecture and gain modern features through optional system modules that are as compatible as possible.

The central idea is an extensible path resolution that supports the root namespace, mount points and symbolic links.

Together with native RBF hard links, POSIX features, Bash and RunQ, this creates a flexible environment for classic applications, Unix ports and new architecture-independent Q9 applications.
