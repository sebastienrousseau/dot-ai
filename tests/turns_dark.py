#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 Sebastien Rousseau
"""turns_dark.py PROGRAM: the desktop turns from light to dark, and back, while
the program is open. Every letter that it draws on a ground of its own has to
be readable, and its colours have to follow. The program and tmux are real;
the terminal is this file. Ends with 1 when a case fails."""

import fcntl
import os
import pty
import re
import select
import shutil
import struct
import subprocess
import sys
import tempfile
import termios
import time

ASKS = re.compile(
    rb"\x1b\](1[01]);\?(\x07|\x1b\\)|\x1b\[c|\x1b\[>c|\x1b\[6n|\x1b\[\?2031h"
)
INK = re.compile(rb"38[;:]2[;:]{1,2}(\d+)[;:](\d+)[;:](\d+)")
# Whether the terminal tells, and what the person does.
HOWS = ((True, "report"), (False, "focus"), (False, "quick focus"), (False, "key"))
# More questions than this for two turns are an echo that does not end.
MANY = 40
# The quiet ink of src/colours/dot.env tells which of the two themes is drawn.
QUIET = {(74, 75, 101): "light", (180, 180, 209): "dark"}


class Terminal:
    """One that reports a change (mode 2031) when `tells`, and else is silent."""

    def __init__(self, program, in_tmux, tells, dark):
        self.home = tempfile.mkdtemp(prefix="dot-dark.", dir="/tmp")
        self.tells, self.dark, self.follows, self.rest = tells, dark, False, b""
        self.said, self.asked, self.start = [], [], time.time()
        self.env = {
            "HOME": self.home,
            "TMUX_TMPDIR": self.home,
            "PATH": os.environ["PATH"],
            "TERM": "xterm-256color",
            "COLORTERM": "truecolor",
            "LANG": "en_US.UTF-8",
            "DOT_AI_TMUX": "1" if in_tmux else "0",
        }
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.chdir(self.home)
            os.execve(program, [program], self.env)
        size = struct.pack("HHHH", 40, 140, 0, 0)
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, size)

    def answer(self, ask):
        if ask[1]:
            is_light = (ask[1] == b"11") != self.dark
            colour = b"ffff/ffff/ffff" if is_light else b"1111/1111/1111"
            return b"\x1b]" + ask[1] + b";rgb:" + colour + ask[2]
        if ask[0].endswith(b"2031h"):
            self.follows = True
            return b""
        known = {b"\x1b[c": b"\x1b[?62;4c", b"\x1b[>c": b"\x1b[>1;10;0c"}
        return known.get(ask[0], b"\x1b[1;1R")

    def write(self, data):
        self.note("terminal", data)
        os.write(self.fd, data)

    def note(self, who, what):
        """Kept for a case that fails: who said what, and when."""
        self.said.append(f"{time.time() - self.start:7.3f} {who}: {what!r}")

    def pause(self, seconds):
        """Answers for that long, whatever is drawn."""
        self.until("no theme", seconds)

    def until(self, wanted, seconds):
        """Whether the theme `wanted` is drawn within that time."""
        end = time.time() + seconds
        while time.time() < end:
            if not select.select([self.fd], [], [], 0.05)[0]:
                continue
            got = self.rest + os.read(self.fd, 65536)
            last = 0
            for ask in ASKS.finditer(got):
                self.note("program", ask[0])
                self.asked.append(ask[0])
                self.write(self.answer(ask))
                last = ask.end()
            self.rest = got[last:][-32:]
            drawn = [QUIET.get(tuple(map(int, c))) for c in INK.findall(got)]
            for theme in sorted({theme for theme in drawn if theme}):
                self.note("program", f"draws {theme}")
            if wanted in drawn:
                return True
        return False

    def turn(self, how):
        self.dark = not self.dark
        if self.tells and self.follows:
            self.write(b"\x1b[?997;1n" if self.dark else b"\x1b[?997;2n")
        if how in ("focus", "quick focus"):
            self.write(b"\x1b[O")
            self.pause(0.3 if how == "focus" else 0)
            self.write(b"\x1b[I")
        elif how == "key":
            time.sleep(2.1)  # It asks at most once in two seconds.
            self.write(b"x")

    def close(self):
        quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
        subprocess.run(["tmux", "-L", "dot-ai", "kill-server"], env=self.env, **quiet)
        try:
            os.kill(self.pid, 9)
        except ProcessLookupError:
            pass
        # First: on macOS a program does not end before its terminal has been
        # read to the end, or is gone.
        os.close(self.fd)
        os.waitpid(self.pid, 0)
        shutil.rmtree(self.home, ignore_errors=True)


def case(program, in_tmux, tells, how):
    name = ", ".join(
        [
            "in its tmux" if in_tmux else "without tmux",
            "terminal tells" if tells else "silent terminal",
            how,
        ]
    )
    terminal = Terminal(program, in_tmux, tells, dark=False)
    try:
        if not terminal.until("light", 20):
            return name, "it did not open in light"
        terminal.pause(1)
        for wanted in ("dark", "light"):
            terminal.turn(how)
            if not terminal.until(wanted, 10):
                said = "\n    ".join(terminal.said[-40:])
                return name, f"it did not turn {wanted}\n    {said}"
            terminal.pause(0.5)
        asked = sum(b"]11;?" in ask for ask in terminal.asked)
        if asked > MANY:
            return name, f"{asked} questions for the ground in two turns"
        return name, ""
    finally:
        terminal.close()


def main():
    program = os.path.realpath(sys.argv[1])
    failed = 0
    for in_tmux in (True, False):
        for tells, how in HOWS:
            name, fault = case(program, in_tmux, tells, how)
            print(
                f"{'FAIL' if fault else 'ok  '} {name}{': ' + fault if fault else ''}"
            )
            failed += bool(fault)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main())
