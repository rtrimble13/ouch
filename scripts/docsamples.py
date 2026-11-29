#!/usr/bin/env python3
"""Regenerate (or check) the command samples in the manual and vignettes.

Sample output in the docs is real output: this script runs the commands and
writes what they print. Markers in the Markdown say what to do with the
fenced block that follows each one:

    <!-- docs: profile NAME -->   the next block is profile NAME (written to
                                  the sandbox's profiles directory)
    <!-- docs: append NAME -->    append the next block to profile NAME
    <!-- docs: file PATH -->      write the next block to PATH (~ = sandbox)
    <!-- docs: import DOC NAME AS -->  copy profile NAME from another doc
                                  (relative to this one) as profile AS; if
                                  NAME starts with ~/, copy that doc's
                                  `file` block to path AS instead
    <!-- docs: shell CMD -->      run CMD, show nothing (hidden setup)
    <!-- docs: run [OPTIONS] -->  run each `$ ` line of the next ```bash block
                                  and replace the fenced block after it with
                                  the output
    <!-- docs: output [OPTIONS --] CMD -->  run CMD (not shown) and replace
                                  the next fenced block with its output
    <!-- docs: sandbox -->        start a fresh sandbox
    <!-- docs: static REASON -->  the samples here are written by hand (say why)

`run` replaces the output block only if one follows: a bare ``` fence
(blank lines allowed). Options: `keep=REGEX` keeps only matching lines
(and `after=N` lines after each);
`lines=A-B` keeps lines A to B (1-based, inclusive, after `keep`);
`width=N` sets the terminal width for a wide table; `noout` runs without
replacing anything.

Each file runs top to bottom in its own sandbox: a temporary HOME, so
profiles, scenarios, lots and custom tax data never touch your own, with
fixed terminal width and no colour. Paths under the sandbox print as `~`.

    python scripts/docsamples.py --write docs/vignettes/*.md docs/MANUAL.md
    python scripts/docsamples.py --check docs/vignettes/*.md docs/MANUAL.md

`--check` exits 1 and prints a diff when a sample is out of date;
tests/test_docs.py runs it.
"""

from __future__ import annotations

import argparse
import difflib
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

MARKER = re.compile(r"^<!-- docs: (\w+)(?:\s+(.*?))?\s*-->\s*$")
FENCE = re.compile(r"^(`{3,})(.*)$")
WIDTH = "90"


class DocError(RuntimeError):
    pass


def _fence_at(lines: list[str], i: int) -> tuple[int, int, str]:
    """The fenced block starting at or after line i, skipping blank lines:
    (open index, close index, info string)."""
    while i < len(lines) and not lines[i].strip():
        i += 1
    m = FENCE.match(lines[i]) if i < len(lines) else None
    if not m:
        raise DocError(f"line {i + 1}: expected a fenced block")
    ticks = m.group(1)
    for j in range(i + 1, len(lines)):
        if lines[j].startswith(ticks) and not lines[j].strip("`").strip():
            return i, j, m.group(2).strip()
    raise DocError(f"line {i + 1}: fenced block never closes")


def _output_follows(lines: list[str], i: int) -> bool:
    """An output block is a bare ``` (or ```json) fence right after the
    command block (blank lines allowed); prose or a ```bash block means
    none."""
    while i < len(lines) and not lines[i].strip():
        i += 1
    return i < len(lines) and lines[i].rstrip() in ("```", "```json")


def _commands(block: list[str]) -> list[str]:
    """`$ ` lines of a bash block. The lines after one, up to the next `$ `
    line, continue it: `\\` continuations and multi-line quoted strings."""
    cmds: list[str] = []
    for line in block:
        if line.startswith("$ "):
            cmds.append(line[2:])
        elif cmds:
            cmds[-1] += "\n" + line
    return cmds


class Sandbox:
    def __init__(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="ouch-docs-")
        self.home = Path(self._tmp.name)
        shim = self.home / ".bin"
        shim.mkdir()
        (shim / "ouch").write_text(
            f'#!/bin/sh\nexec "{sys.executable}" -m ouch "$@"\n')
        (shim / "ouch").chmod(0o755)
        self.env = {
            "HOME": str(self.home),
            "PATH": f"{shim}:{os.environ.get('PATH', '/usr/bin:/bin')}",
            # No colour without a TTY and with TERM=dumb; NO_COLOR itself
            # would show up in `config show --origin`.
            "COLUMNS": WIDTH, "LINES": "50", "TERM": "dumb",
            "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "PYTHONIOENCODING": "utf-8",
            "TZ": "UTC",
        }
        self.profiles = self.home / ".config" / "ouch" / "profiles"
        self.profiles.mkdir(parents=True)

    def path(self, p: str) -> Path:
        return self.home / p[2:] if p.startswith("~/") else self.home / p

    def run(self, cmd: str, width: str | None = None) -> str:
        env = dict(self.env, COLUMNS=width) if width else self.env
        r = subprocess.run(["bash", "-c", cmd], cwd=self.home, env=env,
                           capture_output=True, text=True, timeout=120)
        out = (r.stdout + r.stderr).replace(str(self.home), "~")
        return "\n".join(line.rstrip() for line in out.splitlines())

    def close(self) -> None:
        self._tmp.cleanup()


def _filter(out: str, opts: dict[str, str]) -> list[str]:
    lines = out.splitlines()
    if "keep" in opts:
        pat = re.compile(opts["keep"])
        after = int(opts.get("after", 0))
        keep = set()
        for n, ln in enumerate(lines):
            if pat.search(ln):
                keep.update(range(n, n + after + 1))
        lines = [ln for n, ln in enumerate(lines) if n in keep]
    if "lines" in opts:
        a, _, b = opts["lines"].partition("-")
        lines = lines[int(a) - 1:int(b) if b else None]
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def _block_in(doc: Path, kind: str, name: str) -> str:
    """The block after `<!-- docs: KIND NAME -->` in another doc."""
    lines = doc.read_text(encoding="utf-8").split("\n")
    for i, line in enumerate(lines):
        m = MARKER.match(line)
        if m and m.group(1) == kind and (m.group(2) or "") == name:
            start, end, _ = _fence_at(lines, i + 1)
            return "\n".join(lines[start + 1:end]) + "\n"
    raise DocError(f"{doc}: no {kind} '{name}'")


def _options(arg: str) -> dict[str, str]:
    return dict(kv.split("=", 1) if "=" in kv else (kv, "") for kv in shlex.split(arg))


def process(text: str, base: Path | None = None) -> str:
    lines = text.split("\n")
    out: list[str] = []
    box = Sandbox()
    i = 0
    try:
        while i < len(lines):
            m = MARKER.match(lines[i])
            if not m:
                out.append(lines[i])
                i += 1
                continue
            verb, arg = m.group(1), (m.group(2) or "")
            out.append(lines[i])
            i += 1
            if verb == "sandbox":
                box.close()
                box = Sandbox()
                continue
            if verb == "static":
                continue
            if verb == "shell":
                box.run(arg)
                continue
            if verb == "import":
                doc, name, alias = arg.split()
                kind = "file" if name.startswith("~/") else "profile"
                target = box.path(alias) if kind == "file" else box.profiles / f"{alias}.toml"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(_block_in((base or Path(".")) / doc, kind, name))
                continue
            if verb == "output":
                optstr, sep, cmd = f" {arg}".partition(" -- ")
                if not sep:
                    optstr, cmd = "", arg
                opts = _options(optstr)
                start, end, _ = _fence_at(lines, i)
                out.extend(lines[i:start + 1])
                out.extend(_filter(box.run(cmd, opts.get("width")), opts))
                out.append(lines[end])
                i = end + 1
                continue
            start, end, info = _fence_at(lines, i)
            body = lines[start + 1:end]
            if verb in ("profile", "append", "file"):
                target = (box.profiles / f"{arg}.toml" if verb != "file" else box.path(arg))
                target.parent.mkdir(parents=True, exist_ok=True)
                content = "\n".join(body) + "\n"
                if verb == "append":
                    content = target.read_text() + "\n" + content
                target.write_text(content)
                out.extend(lines[i:end + 1])
                i = end + 1
                continue
            if verb != "run":
                raise DocError(f"unknown marker '{verb}'")
            opts = _options(arg)
            results = [box.run(cmd, opts.get("width")) for cmd in _commands(body)]
            out.extend(lines[i:end + 1])
            i = end + 1
            if "noout" in opts or not _output_follows(lines, i):
                continue
            ostart, oend, _ = _fence_at(lines, i)
            out.extend(lines[i:ostart + 1])
            out.extend(_filter("\n".join(results), opts))
            out.append(lines[oend])
            i = oend + 1
    finally:
        box.close()
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    ap.add_argument("files", nargs="+", type=Path)
    args = ap.parse_args(argv)
    stale = 0
    for path in args.files:
        old = path.read_text(encoding="utf-8")
        try:
            new = process(old, path.parent)
        except DocError as e:
            print(f"{path}: {e}", file=sys.stderr)
            return 2
        if new == old:
            continue
        if args.write:
            path.write_text(new, encoding="utf-8")
            print(f"updated {path}")
        else:
            stale += 1
            sys.stdout.writelines(difflib.unified_diff(
                old.splitlines(True), new.splitlines(True),
                fromfile=str(path), tofile=f"{path} (regenerated)"))
    if stale:
        print(f"\n{stale} file(s) have stale samples; run "
              "`python scripts/docsamples.py --write` on them.", file=sys.stderr)
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
