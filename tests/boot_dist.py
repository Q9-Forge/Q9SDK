#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        boot_dist.py
#
# Description: Boot test of a distribution (DOC/05_ports.md): starts the given command (the
#              start script RUN/run.sh of a port), waits for the shell prompt, runs check commands
#              and stops the system with halt. Used by the target test of the BSPs.
#              Usage: boot_dist.py [--pty] [--prompt TEXT] [--timeout S] [--check-timeout S]
#                     [--boot-text TEXT]... [--check COMMAND=TEXT]... -- CMD...
#              --pty gives the command a pseudo terminal instead of pipes (emulators that need a
#              terminal, e.g. q9.exe). --check-timeout is the time of each check (default 30 s;
#              a native compile on an emulated 68030 needs minutes). --boot-text: text the boot
#              output before the first prompt must contain (e.g. where the boot ROM loaded the
#              system from).
#              Without --check: "echo q9-boot-check" must print q9-boot-check, mdir must list init.
#              Exit code 0 if every check passes, 1 otherwise, 2 on a usage error.
# Owner:       afoe / cla
# Version:     0.14
#
# This file is part of the Q9-Forge repository. See https://github.com/Q9-Forge.
#
# Edition History
#---------+-----+--------------------------------------------------------------------------+------
# Date    | Ver.| Description                                                              | By
#---------+-----+--------------------------------------------------------------------------+------
# 26-12-16| 0.10| Initial version                                                          | cla
# 26-12-16| 0.11| Command in its own process group; stop ends the whole group (emulator   | cla
#         |     | and DriveWire server started by a start script)                          |
# 26-12-17| 0.12| --pty: console through a pseudo terminal (q9.exe of the port CB030)     | cla
# 26-12-17| 0.13| --check-timeout: time of each check (DEV test of 68K compiles natively)  | cla
# 26-12-17| 0.14| --boot-text: text the boot output must contain (CB030 boot from CF)      | cla
#---------+-----+--------------------------------------------------------------------------+------
import argparse
import os
import pty
import select
import signal
import subprocess
import sys
import time

DEFAULT_CHECKS = ['echo q9-boot-check=q9-boot-check', 'mdir=init']
HALT_GRACE_SECONDS = 2


class Console:
    """Serial console of the emulator: the stdin and stdout of the start command (pipes or a
    pseudo terminal)."""

    #---------------------------------------------------------------------------------------------
    # Function:    __init__
    # Description: Start the command with pipes or a pseudo terminal for its console, in a
    #              process group of its own.
    # Parameter:   list command                         start command and its arguments
    #              bytes prompt                         shell prompt
    #              bool use_pty                         pseudo terminal instead of pipes
    # Return:      None
    #---------------------------------------------------------------------------------------------
    def __init__(self, command, prompt, use_pty=False):
        self.prompt = prompt
        self.buffer = b''
        if use_pty:
            master, slave = pty.openpty()
            self.process = subprocess.Popen(command, stdin=slave, stdout=slave, stderr=slave,
                                            start_new_session=True)
            os.close(slave)
            self.read_fd = master
            self.write_fd = master
        else:
            self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                            stderr=subprocess.STDOUT, start_new_session=True)
            self.read_fd = self.process.stdout.fileno()
            self.write_fd = self.process.stdin.fileno()

    #---------------------------------------------------------------------------------------------
    # Function:    send
    # Description: Write bytes to the console.
    # Parameter:   bytes data                           bytes to send
    # Return:      None
    #---------------------------------------------------------------------------------------------
    def send(self, data):
        os.write(self.write_fd, data)

    #---------------------------------------------------------------------------------------------
    # Function:    wait_for
    # Description: Read console output until a marker appears after a position.
    # Parameter:   bytes marker                         text to wait for
    #              int start                            position in the buffer to search from
    #              float timeout                        seconds
    # Return:      bool                                 True if the marker appeared
    #---------------------------------------------------------------------------------------------
    def wait_for(self, marker, start, timeout):
        end = time.time() + timeout
        while time.time() < end:
            if self.buffer.find(marker, start) >= 0:
                return True
            ready, _, _ = select.select([self.read_fd], [], [], 0.2)
            if ready:
                try:
                    chunk = os.read(self.read_fd, 4096)
                except OSError:             # pseudo terminal: the command has ended
                    chunk = b''
                if not chunk:
                    return False
                self.buffer += chunk
        return False

    #---------------------------------------------------------------------------------------------
    # Function:    run
    # Description: Send one command line and return its output up to the next prompt.
    # Parameter:   str command                          command line
    #              float timeout                        seconds
    # Return:      tuple                                (completed, output text)
    #---------------------------------------------------------------------------------------------
    def run(self, command, timeout):
        start = len(self.buffer)
        self.send(command.encode() + b'\r')
        completed = self.wait_for(self.prompt, start + len(command), timeout)
        text = self.buffer[start:].decode(errors='replace').replace('\r', '')
        return completed, text.split('\n', 1)[1] if '\n' in text else ''

    #---------------------------------------------------------------------------------------------
    # Function:    stop
    # Description: Halt the system and end the start command with everything it started.
    # Parameter:   none
    # Return:      None
    #---------------------------------------------------------------------------------------------
    def stop(self):
        try:
            self.send(b'halt\r')
        except OSError:
            pass
        time.sleep(HALT_GRACE_SECONDS)
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(self.process.pid, sig)
            except (ProcessLookupError, PermissionError):
                break                       # group gone (macOS reports EPERM for that)
            time.sleep(HALT_GRACE_SECONDS if sig == signal.SIGTERM else 0)
        self.process.wait()


#-------------------------------------------------------------------------------------------------
# Function:    main
# Description: Parse the arguments, boot, run the checks and report.
# Parameter:   none
# Return:      int                                  exit code
#-------------------------------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description='Boot test of a Q9 distribution.')
    parser.add_argument('--pty', action='store_true',
                        help='console through a pseudo terminal instead of pipes')
    parser.add_argument('--prompt', default='q9$ ', help='shell prompt (default "q9$ ")')
    parser.add_argument('--timeout', type=float, default=90, help='seconds to reach the prompt')
    parser.add_argument('--check-timeout', type=float, default=30,
                        help='seconds for each check (default 30)')
    parser.add_argument('--boot-text', action='append', default=[], metavar='TEXT',
                        help='text the boot output before the prompt must contain (repeatable)')
    parser.add_argument('--check', action='append', metavar='COMMAND=TEXT',
                        help='command and text its output must contain (repeatable)')
    parser.add_argument('command', nargs='+', help='start command, after --')
    args = parser.parse_args()
    checks = []
    for item in args.check or DEFAULT_CHECKS:
        if '=' not in item:
            parser.error('--check needs COMMAND=TEXT: ' + item)
        command, expected = item.rsplit('=', 1)
        checks.append((command, expected))

    console = Console(args.command, args.prompt.encode(), args.pty)
    failures = 0
    try:
        if not console.wait_for(console.prompt, 0, args.timeout):
            tail = console.buffer.decode(errors='replace')[-400:]
            print('FAIL  boot to the prompt  [' + tail.strip() + ']')
            return 1
        print('ok    boot to the prompt')
        boot_output = console.buffer.decode(errors='replace').replace('\r', '')
        for text in args.boot_text:
            good = text in boot_output
            print(('ok    ' if good else 'FAIL  ') + 'boot output: ' + text)
            failures += 0 if good else 1
        for command, expected in checks:
            completed, output = console.run(command, args.check_timeout)
            good = completed and expected in output
            print(('ok    ' if good else 'FAIL  ') + command +
                  ('' if good else '  [' + output.strip()[-300:] + ']'))
            failures += 0 if good else 1
    finally:
        console.stop()
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
