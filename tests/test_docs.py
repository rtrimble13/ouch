"""The command samples in the manual and vignettes are real output
(rtrimble13/ouch#29). scripts/docsamples.py reruns every marked sample in a
sandbox; this test fails when any of them no longer matches what ouch prints.

To update after a deliberate change:

    python scripts/docsamples.py --write docs/MANUAL.md docs/vignettes/*.md

then read the diff, and fix any prose that quotes the changed figures.
"""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import docsamples  # noqa: E402

DOCS = [REPO / "docs" / "MANUAL.md", *sorted((REPO / "docs" / "vignettes").glob("[0-9]*.md"))]


@pytest.fixture(scope="module")
def regenerated() -> dict[Path, str]:
    # Each doc runs in its own sandbox, so they can run side by side.
    with ThreadPoolExecutor(max_workers=6) as pool:
        texts = pool.map(lambda p: docsamples.process(p.read_text(encoding="utf-8"),
                                                      p.parent), DOCS)
        return dict(zip(DOCS, texts))


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: p.name)
def test_samples_are_current(doc: Path, regenerated):
    old = doc.read_text(encoding="utf-8")
    if regenerated[doc] != old:
        import difflib
        diff = "".join(difflib.unified_diff(
            old.splitlines(True), regenerated[doc].splitlines(True),
            fromfile=doc.name, tofile=f"{doc.name} (regenerated)", n=1))
        pytest.fail(f"stale samples in {doc.name}; run "
                    f"`python scripts/docsamples.py --write {doc.relative_to(REPO)}`\n{diff}")


def test_every_vignette_is_marked_up():
    """A vignette with commands but no markers would silently go stale."""
    for doc in DOCS[1:]:
        text = doc.read_text(encoding="utf-8")
        if "\n$ ouch " in text:
            assert "<!-- docs: run" in text or "<!-- docs: static" in text, doc.name
