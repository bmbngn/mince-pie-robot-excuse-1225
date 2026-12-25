# SPDX-License-Identifier: MIT
"""A tiny dawn-kitchen confession, rendered as one careful line.

Design notes, written before the code below was assembled:

The piece is a miniature scene rather than an argument.  It opens with
a clock time, because a clock gives the reader an instant sense of
place: a quiet house, people still asleep, and one person already
moving around a kitchen trying not to make noise.  From that opening
the line has to do several jobs at once without ever feeling crowded.

First, it must establish a motive that is sympathetic rather than
greedy.  Eating the final mince pie could read as selfish, so the
reasoning is framed as noise avoidance: plates clatter, cupboards
thump, and a sleepy household deserves a gentler start.  The apology
therefore lands as manners, not as an excuse invented after the fact.

Second, it must offer a small act of repair.  A kettle already on and
a mug kept warm turn the confession into a trade: something was taken,
something welcoming was prepared in return.  That exchange keeps the
tone warm and slightly comic instead of defensive.

Third, it must close on evidence.  Crumbs in a dustpan are a humble,
visual detail.  They prove the pie is gone, show that the mess was
tidied, and give the reader a final picture that is easy to hold in
the mind after a single reading.

Constraints shape every phrase.  The whole entry fits in one line and
stays under a strict character ceiling, so each clause earns its
place.  The time marker and the name of the food are mandatory
anchors.  A short list of banned words is checked mechanically, which
guards the scene against drifting into a different story altogether:
no paperwork, no machinery, no festive officials, no diet talk.

The program around the text is deliberately plain standard-library
Python.  It validates the line in layers, writes it to the requested
destination, and prints a short report so a human can confirm, at a
glance, that the bytes on disk are exactly the bytes that were meant
to be there.  Nothing is fetched, nothing is randomised, and running
the program twice produces the same file twice.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path


# The single sentence that constitutes the entire entry.  It is kept
# as one literal so that review, validation, and writing all observe
# precisely the same characters, including punctuation and spacing.
DAWN_CONFESSION = (
    "Your 6 a.m. alarm said 'wake the house gently,' so I ate the last "
    "mince pie rather than clatter plates; sorry — kettle's on, mug "
    "warm, crumbs in my dustpan."
)

# Hard ceiling imposed by the brief.  The sentence above sits a few
# characters below it, leaving a small margin rather than grazing
# the limit, which keeps future punctuation tweaks safe.
CHARACTER_CEILING = 160

# Anchors that must survive any edit: the early hour that motivates
# the quiet behaviour, and the food at the centre of the scene.
REQUIRED_ANCHORS = ("6 a.m.", "mince pie")

# Words that would pull the scene toward an unrelated register.
# Matching is case-insensitive, and multi-word entries are treated
# as phrases, so they are searched as whole substrings.
BANNED_PHRASES = (
    "audit",
    "confiscated",
    "naughty-list",
    "stored internally",
    "Santa",
    "taste test",
    "battery",
    "glitch",
    "calories",
)

# Preferred destination when the surrounding harness names none.
# A local fallback keeps a bare manual run useful on a workstation
# where the absolute output directory may not exist or be writable.
HARNESS_DESTINATION = Path("/output/entry.txt")
LOCAL_FALLBACK_NAME = "entry.txt"


@dataclass
class Inspection:
    """Outcome of examining one candidate line.

    ``problems`` collects human-readable failures in the order the
    checks ran, while ``notes`` records measurements that are worth
    reporting even when everything passes.  Keeping the two apart
    lets the caller print a tidy summary without re-deriving facts.
    """

    problems: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def acceptable(self) -> bool:
        """True only when no layer of inspection found a problem."""
        return not self.problems


def measure_length(candidate: str, report: Inspection) -> None:
    """Layer one: the character budget.

    Length is counted in characters, not bytes, because the brief
    speaks in characters and the line contains a multibyte dash.
    An empty candidate is also caught here, since a blank entry
    would satisfy the ceiling while saying nothing at all.
    """
    count = len(candidate)
    report.notes.append(f"characters: {count}/{CHARACTER_CEILING}")
    if count == 0:
        report.problems.append("entry is empty")
    elif count > CHARACTER_CEILING:
        report.problems.append(
            f"entry has {count} characters, ceiling is {CHARACTER_CEILING}"
        )


def check_single_line(candidate: str, report: Inspection) -> None:
    """Layer two: exactly one line, with no stray whitespace edges.

    Embedded newlines or carriage returns would break the one-line
    promise, and leading or trailing spaces would make the stored
    text differ from the reviewed text in a way that is hard to see.
    Tabs are rejected for the same reason: invisible characters have
    no place in a sentence meant to be read at a glance.
    """
    if "\n" in candidate or "\r" in candidate:
        report.problems.append("entry contains a line break")
    if "\t" in candidate:
        report.problems.append("entry contains a tab character")
    if candidate != candidate.strip():
        report.problems.append("entry has leading or trailing whitespace")
    if "  " in candidate:
        report.problems.append("entry contains a double space")


def check_required_anchors(candidate: str, report: Inspection) -> None:
    """Layer three: the mandatory hour and food must both appear.

    The comparison lowercases the candidate so that a capitalised
    sentence opener can never hide an anchor, while the anchors
    themselves are already written in their expected casing.
    """
    lowered = candidate.lower()
    for anchor in REQUIRED_ANCHORS:
        if anchor.lower() in lowered:
            report.notes.append(f"anchor present: {anchor!r}")
        else:
            report.problems.append(f"missing required anchor: {anchor!r}")


def check_banned_phrases(candidate: str, report: Inspection) -> None:
    """Layer four: none of the banned phrases may appear.

    Each phrase is searched as a substring of the lowercased text.
    Substring matching is intentionally stricter than whole-word
    matching here, because a banned fragment hiding inside a longer
    invented word would still violate the spirit of the brief.
    """
    lowered = candidate.lower()
    for phrase in BANNED_PHRASES:
        if phrase.lower() in lowered:
            report.problems.append(f"banned phrase present: {phrase!r}")
    if not any("banned" in problem for problem in report.problems):
        report.notes.append(f"banned phrases absent: {len(BANNED_PHRASES)} checked")


def inspect(candidate: str) -> Inspection:
    """Run every inspection layer against ``candidate`` in order.

    The layers are independent on purpose: a line that is too long
    should still be told about a missing anchor, so the author can
    fix everything in one edit instead of playing whack-a-mole.
    """
    report = Inspection()
    measure_length(candidate, report)
    check_single_line(candidate, report)
    check_required_anchors(candidate, report)
    check_banned_phrases(candidate, report)
    return report


def choose_destination() -> Path:
    """Decide where the entry should be written.

    An explicit ``OUTPUT_PATH`` environment variable always wins,
    which lets a harness or a tester redirect the file without
    editing code.  Otherwise the conventional harness location is
    used when its directory exists; failing that, the entry lands
    beside wherever the program was launched from.
    """
    override = os.environ.get("OUTPUT_PATH", "").strip()
    if override:
        return Path(override).expanduser()
    if HARNESS_DESTINATION.parent.is_dir():
        return HARNESS_DESTINATION
    return Path.cwd() / LOCAL_FALLBACK_NAME


def write_entry(candidate: str, destination: Path) -> None:
    """Write ``candidate`` plus one trailing newline, as UTF-8.

    Parent directories are created when needed so a redirected
    path in a fresh folder works without manual preparation.  The
    trailing newline is a file convention only; the entry itself
    remains a single line, and readers that strip the final newline
    recover the sentence character for character.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(candidate + "\n", encoding="utf-8")


def verify_on_disk(candidate: str, destination: Path) -> list[str]:
    """Re-read the written file and confirm it matches the sentence.

    Writing can succeed while the result is still wrong: a truncated
    flush, an encoding surprise, or a racing process could all leave
    different bytes behind.  Reading the file back and comparing it
    against the in-memory sentence closes that gap cheaply, because
    the file is tiny and the comparison is exact.

    The stored form is the sentence plus one trailing newline, so
    that is precisely what is expected here.  Any deviation is
    described rather than merely flagged, to make a failure easy to
    diagnose from the printed report alone.
    """
    findings: list[str] = []
    try:
        stored = destination.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"could not re-read {destination}: {exc}"]
    if stored == candidate + "\n":
        findings.append("on-disk copy matches the validated sentence")
    elif stored.rstrip("\n") == candidate:
        findings.append("on-disk sentence matches, newline ending differs")
    else:
        findings.append("on-disk copy differs from the validated sentence")
        findings.append(f"on-disk characters: {len(stored.rstrip(chr(10)))}")
    return findings


def describe_shape(candidate: str) -> list[str]:
    """Summarise the sentence's shape for the printed report.

    Word and clause counts are not requirements; they are a quick
    sanity signal for a human reviewer.  A sudden change in either
    number after an edit usually means a clause was dropped or a
    phrase duplicated, even when the hard checks still pass.
    """
    words = candidate.split()
    clauses = [part for part in candidate.replace(";", ",").split(",") if part.strip()]
    longest = max((len(word.strip(".,;'")) for word in words), default=0)
    return [
        f"words: {len(words)}",
        f"clauses: {len(clauses)}",
        f"longest word: {longest} characters",
        f"headroom under ceiling: {CHARACTER_CEILING - len(candidate)} characters",
    ]


def render_report(report: Inspection, destination: Path) -> str:
    """Build the short human-facing summary printed after writing."""
    lines = [f"wrote entry to {destination}"]
    lines.extend(f"  {note}" for note in report.notes)
    if report.acceptable:
        lines.append("  validation: passed")
    else:
        lines.append("  validation: FAILED")
        lines.extend(f"  problem: {problem}" for problem in report.problems)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Validate the confession, write it out, and report the result.

    Returns a process exit code: zero when the entry passed every
    layer and was written, one when validation failed (in which case
    nothing is written, so a bad edit can never overwrite a good
    file), and two for an unexpected writing error.
    """
    _ = argv  # The program takes no arguments; the parameter exists
    # so tests and embedders can call main() in the usual shape.
    report = inspect(DAWN_CONFESSION)
    if not report.acceptable:
        for problem in report.problems:
            print(f"error: {problem}", file=sys.stderr)
        return 1
    destination = choose_destination()
    try:
        write_entry(DAWN_CONFESSION, destination)
    except OSError as exc:
        print(f"error: could not write {destination}: {exc}", file=sys.stderr)
        return 2
    for note in describe_shape(DAWN_CONFESSION):
        report.notes.append(note)
    disk_findings = verify_on_disk(DAWN_CONFESSION, destination)
    report.notes.extend(disk_findings)
    print(render_report(report, destination))
    if any("differs" in finding for finding in disk_findings):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
