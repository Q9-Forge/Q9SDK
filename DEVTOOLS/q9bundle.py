#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        q9bundle.py
#
# Description: Makes macOS programs self-contained: copies every library they load from outside
#              the system (Homebrew, /usr/local) into <dir>/lib, recursively, and rewrites the
#              load commands to @executable_path/lib (programs) and @loader_path (libraries).
#              Each changed file is signed again ad hoc (Apple silicon runs only signed code).
#              At the end no load command may point outside the system or the bundle.
#              Usage: q9bundle.py <dir> [--extra PATH=NAME]... <program>...
#                     (programs relative to <dir>)
#              Libraries that a program opens itself at run time (dlopen) are not visible in the
#              load commands; --extra copies such a library as lib/NAME and bundles what it
#              loads (e.g. SDL3, which sdl2-compat looks for as @loader_path/libSDL3.dylib).
#              Exit code 0 when the bundle is complete, 1 otherwise, 2 on a usage error.
# Owner:       afoe / cla
# Version:     0.10
#
# This file is part of the Q9-Forge repository. See https://github.com/Q9-Forge.
#
# Edition History
#---------+-----+--------------------------------------------------------------------------+------
# Date    | Ver.| Description                                                              | By
#---------+-----+--------------------------------------------------------------------------+------
# 26-12-17| 0.10| Initial version (add-on package flux without Homebrew)                   | cla
#---------+-----+--------------------------------------------------------------------------+------
import os
import shutil
import subprocess
import sys

SYSTEM = ('/usr/lib/', '/System/')


#-------------------------------------------------------------------------------------------------
# Function:    load_commands
# Description: The libraries a Mach-O file loads (otool -L, without its own id).
# Parameter:   str path                             Mach-O file
# Return:      list                                 install names
#-------------------------------------------------------------------------------------------------
def load_commands(path):
    out = subprocess.run(['otool', '-L', path], capture_output=True, text=True, check=True).stdout
    names = [line.strip().split(' (')[0] for line in out.splitlines()[1:] if line.strip()]
    ident = subprocess.run(['otool', '-D', path], capture_output=True, text=True).stdout.splitlines()
    own = ident[1].strip() if len(ident) > 1 else None
    return [n for n in names if n != own]


#-------------------------------------------------------------------------------------------------
# Function:    rpaths
# Description: The LC_RPATH entries of a Mach-O file.
# Parameter:   str path                             Mach-O file
# Return:      list                                 run paths
#-------------------------------------------------------------------------------------------------
def rpaths(path):
    out = subprocess.run(['otool', '-l', path], capture_output=True, text=True, check=True).stdout
    lines = out.splitlines()
    result = []
    for i, line in enumerate(lines):
        if line.strip() == 'cmd LC_RPATH':
            for follow in lines[i + 1:i + 4]:
                follow = follow.strip()
                if follow.startswith('path '):
                    result.append(follow[5:].split(' (offset')[0])
    return result


#-------------------------------------------------------------------------------------------------
# Function:    resolve
# Description: The real file an install name refers to, seen from the file that loads it.
# Parameter:   str name                             install name
#              str loader                           real path of the loading file
#              str exe_dir                          directory of the program
# Return:      str or None                          real path, None for a system library
#-------------------------------------------------------------------------------------------------
def resolve(name, loader, exe_dir):
    if name.startswith(SYSTEM):
        return None
    here = os.path.dirname(loader)
    if name.startswith('@loader_path/'):
        candidates = [os.path.join(here, name[len('@loader_path/'):])]
    elif name.startswith('@executable_path/'):
        candidates = [os.path.join(exe_dir, name[len('@executable_path/'):])]
    elif name.startswith('@rpath/'):
        rest = name[len('@rpath/'):]
        candidates = [os.path.join(r.replace('@loader_path', here).replace('@executable_path', exe_dir), rest)
                      for r in rpaths(loader)]
    else:
        candidates = [name]
    for c in candidates:
        if os.path.exists(c):
            return os.path.realpath(c)
    raise SystemExit(f'q9bundle: cannot find {name} (loaded by {loader})')


#-------------------------------------------------------------------------------------------------
# Function:    main
# Description: Collect, copy, rewrite, sign and check.
# Parameter:   none
# Return:      int                                  exit code
#-------------------------------------------------------------------------------------------------
def main():
    args = sys.argv[1:]
    extras = []
    while len(args) > 1 and args[1] == '--extra':
        path, sep, name = args[2].rpartition('=') if len(args) > 2 else ('', '', '')
        if not sep or not path or not name or '/' in name:
            print('q9bundle: --extra needs PATH=NAME', file=sys.stderr)
            return 2
        extras.append((os.path.realpath(path), name))
        del args[1:3]
    if len(args) < 2:
        print('Usage: q9bundle.py <dir> [--extra PATH=NAME]... <program>...', file=sys.stderr)
        return 2
    top = os.path.realpath(args[0])
    libdir = os.path.join(top, 'lib')
    programs = [os.path.join(top, p) for p in args[1:]]
    os.makedirs(libdir, exist_ok=True)

    # 1. Collect: real path -> name in lib/ (the base name of the install name).
    bundle = {}
    todo = [(p, p) for p in programs]          # (file to scan, its real path)
    for real, name in extras:
        if not os.path.exists(real):
            raise SystemExit(f'q9bundle: --extra: no file {real}')
        bundle[real] = name
        todo.append((real, real))
    seen = set()
    while todo:
        f, real = todo.pop()
        if real in seen:
            continue
        seen.add(real)
        for name in load_commands(f):
            target = resolve(name, real, top)
            if target is None or target in bundle:
                continue
            base = os.path.basename(name)
            if base in bundle.values():
                raise SystemExit(f'q9bundle: two libraries named {base}')
            bundle[target] = base
            todo.append((target, target))

    # 2. Copy into lib/ (Homebrew files are read-only).
    for real, base in bundle.items():
        dest = os.path.join(libdir, base)
        shutil.copyfile(real, dest)
        os.chmod(dest, 0o755)

    # 3. Rewrite every load command that points into the bundle, then sign again.
    def rewrite(path, prefix, loader_real):
        changes = []
        for name in load_commands(path):
            target = resolve(name, loader_real, top)
            if target is not None:
                changes += ['-change', name, prefix + bundle[target]]
        if changes:
            subprocess.run(['install_name_tool', *changes, path], check=True, capture_output=True)
        return bool(changes)

    for p in programs:
        rewrite(p, '@executable_path/lib/', os.path.realpath(p))
    for real, base in bundle.items():
        dest = os.path.join(libdir, base)
        subprocess.run(['install_name_tool', '-id', '@rpath/' + base, dest], check=True, capture_output=True)
        rewrite(dest, '@loader_path/', real)
    for f in programs + [os.path.join(libdir, b) for b in bundle.values()]:
        subprocess.run(['codesign', '--force', '--sign', '-', f], check=True, capture_output=True)

    # 4. Check: only system libraries and the bundle are left.
    bad = []
    for f in programs + [os.path.join(libdir, b) for b in bundle.values()]:
        for name in load_commands(f):
            if name.startswith(SYSTEM):
                continue
            if name.startswith(('@executable_path/lib/', '@loader_path/')) and \
                    os.path.basename(name) in bundle.values():
                continue
            bad.append(f'{os.path.relpath(f, top)}: {name}')
    for b in bad:
        print('q9bundle: still outside the bundle: ' + b, file=sys.stderr)
    print(f'q9bundle: {len(bundle)} libraries in {os.path.relpath(libdir, top)}/ for '
          f'{", ".join(os.path.basename(p) for p in programs)}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
