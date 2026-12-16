#!/usr/bin/env python3
#-------------------------------------------------------------------------------------------------
# File:        boot_dist.py
#
# Description: Boot test of a distribution (DOC/05_ports.md): starts the given command (the
#              start script RUN/run.sh of a port), waits for the shell prompt, runs check commands
#              and stops the system with halt. Used by the target test of the BSPs.
#              Usage: boot_dist.py [--prompt TEXT] [--timeout S] [--check COMMAND=TEXT]... -- CMD...
#              Without --check: "echo q9-boot-check" must print q9-boot-check, mdir must list init.
#              Exit code 0 if every check passes, 1 otherwise, 2 on a usage error.
# Owner:       afoe / cla
# Version:     0.11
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
#---------+-----+--------------------------------------------------------------------------+------
import argparse
import os
import select
import signal
import subprocess
import sys
import time

DEFAULT_CHECKS = ['echo q9-boot-check=q9-boot-check', 'mdir=init']
HALT_GRACE_SECONDS = 2


class Console:
    """Serial console of the emulator: the stdin and stdout of the start command."""

    #---------------------------------------------------------------------------------------------
    # Function:    __init__
    # Description: Start the command with pipes for its console, in a process group of its own.
    # Parameter:   list command                         start command and its arguments
    #              bytes prompt                         shell prompt
    # Return:      None
    #---------------------------------------------------------------------------------------------
    def __init__(self, command, prompt):
        self.prompt = prompt
        self.buffer = b''
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, start_new_session=True)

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
            ready, _, _ = select.select([self.process.stdout], [], [], 0.2)
            if ready:
                chunk = os.read(self.process.stdout.fileno(), 4096)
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
        self.process.stdin.write(command.encode() + b'\r')
        self.process.stdin.flush()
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
            self.process.stdin.write(b'halt\r')
            self.process.stdin.flush()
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
    parser.add_argument('--prompt', default='q9$ ', help='shell prompt (default "q9$ ")')
    parser.add_argument('--timeout', type=float, default=90, help='seconds to reach the prompt')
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

    console = Console(args.command, args.prompt.encode())
    failures = 0
    try:
        if not console.wait_for(console.prompt, 0, args.timeout):
            tail = console.buffer.decode(errors='replace')[-400:]
            print('FAIL  boot to the prompt  [' + tail.strip() + ']')
            return 1
        print('ok    boot to the prompt')
        for command, expected in checks:
            completed, output = console.run(command, 30)
            good = completed and expected in output
            print(('ok    ' if good else 'FAIL  ') + command +
                  ('' if good else '  [' + output.strip()[-300:] + ']'))
            failures += 0 if good else 1
    finally:
        console.stop()
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
