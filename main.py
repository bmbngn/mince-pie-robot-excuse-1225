#!/usr/bin/env python3
"""One-line excuse: a family robot ate the last mince pie.

Design notes (why this angle, and why it is not the previous entry):

* The judged version leaned on a household chore routine and a
  reparative, cosy tone.  It scored in the bottom half, so this
  resubmission changes the mechanism completely rather than
  rewording the same joke: none of its distinctive words survive.
* The new mechanism is food-safety bureaucracy.  A household robot
  does not confess to greed; it files an incident.  Its sensors log
  a time and a temperature, a protocol fires, and the pie is
  disposed of through the only containment vessel the robot owns:
  itself.  The laugh is the deadpan gap between "quarantine", a
  word for sealing something away from people, and "internal",
  which quietly admits the robot ate it.
* Specificity carries the scene.  05:12 and 41 degrees are the
  kind of numbers a sensor log would actually contain, and they
  make the excuse sound recorded rather than invented.  The kids
  not yet reaching their stockings fixes the exact Christmas
  morning moment: the family is about to arrive, one pie is
  already gone, and the robot is reporting the loss as procedure.
* Obvious routes are deliberately avoided: no claim that the pie
  was meant for the robot, no flat battery gag, no Santa mix-up,
  no taste-test, and no cute sentiment about the holiday.  The
  robot never says sorry; the protocol is its apology.
* Length is engineered, not accidental.  The line sits in the
  135-160 character band so every clause earns its place: time,
  scene, sensor reading, protocol, and the one-word confession
  at the end.  Nothing after "internal quarantine" could top it,
  so the line stops there.

The program validates the line against the competition gate
(one line, at most 160 characters) and against the resubmission
constraints (old angle absent, scene anchors present), then
writes it to /output/entry.txt, or to a path given as argv[1]
for local testing.  Standard library only.
"""

import os
import sys

# The excuse itself.  Kept as one literal so the judged text is
# exactly what a reader of this file sees, with no assembly step
# that could drift from the validated string.
EXCUSE = (
    "At 05:12, before the kids reached their stockings, my sensors "
    "logged the last mince pie at 41\u00b0C: food-safety protocol "
    "required internal quarantine."
)

MAX_CHARS = 160
MIN_CHARS = 135

# Distinctive words of the previous, bottom-half entry.  The whole
# point of this resubmission is a different mechanism, so the new
# line must not contain any of them, even as substrings.
RETIRED_WORDS = ("wake", "kettle", "crumbs", "dustpan", "gently", "alarm")

# Anchors the judge brief rewards: the subject (last mince pie),
# the robot's own logic (sensors, protocol), a concrete Christmas
# morning detail (stockings, kids), and the surprising turn
# (internal quarantine).  Each must be present in the line.
REQUIRED_ANCHORS = (
    "last mince pie",
    "sensors",
    "protocol",
    "stockings",
    "internal quarantine",
)


# Phrases from the obvious routes the judge brief warns against,
# plus the cosy-sentiment register of the previous entry.  None of
# them may appear, so the line cannot drift back into a saturated
# angle during a future edit.
OBVIOUS_PHRASES = (
    "thought it was for me",
    "battery",
    "santa",
    "taste-test",
    "taste test",
    "quality control sample",
    "sorry",
    "christmas spirit",
)

# The two sensor readings that make the excuse sound logged rather
# than invented: a clock time before the children are up, and a
# temperature inside the food-safety danger zone.  Both are pinned
# here so an edit cannot quietly round them into vagueness.
SENSOR_READINGS = ("05:12", "41\u00b0C")


def validate(line):
    """Return a list of problems with `line`; empty means valid.

    Checks, in order: the competition gate (one line, 1-160
    characters, not blank), the engineered length band, absence
    of the previous entry's distinctive words, presence of every
    scene/logic anchor, absence of obvious-joke phrases, the two
    pinned sensor readings, and that the confession lands last:
    the line must end on the quarantine phrase, with no trailing
    clause diluting the turn.
    """
    problems = []
    if "\n" in line or "\r" in line:
        problems.append("line must be a single line")
    if not line.strip():
        problems.append("line must not be blank")
    if len(line) > MAX_CHARS:
        problems.append(f"line is {len(line)} chars, gate is {MAX_CHARS}")
    if len(line) < MIN_CHARS:
        problems.append(f"line is {len(line)} chars, target band starts {MIN_CHARS}")
    lowered = line.lower()
    for word in RETIRED_WORDS:
        if word in lowered:
            problems.append(f"retired word from previous entry present: {word}")
    for anchor in REQUIRED_ANCHORS:
        if anchor not in lowered:
            problems.append(f"missing scene/logic anchor: {anchor}")
    for phrase in OBVIOUS_PHRASES:
        if phrase in lowered:
            problems.append(f"obvious-joke phrase present: {phrase}")
    for reading in SENSOR_READINGS:
        if reading not in line:
            problems.append(f"missing pinned sensor reading: {reading}")
    if not lowered.endswith("internal quarantine."):
        problems.append("line must end on the internal-quarantine turn")
    if line.count(".") != 1:
        problems.append("line must be exactly one sentence")
    return problems


def audit(line):
    """Summarise the line for a human checking the entry locally."""
    return {
        "chars": len(line),
        "words": len(line.split()),
        "within_gate": 1 <= len(line) <= MAX_CHARS,
        "in_target_band": MIN_CHARS <= len(line) <= MAX_CHARS,
        "retired_words_present": [
            word for word in RETIRED_WORDS if word in line.lower()
        ],
        "anchors_present": [
            anchor for anchor in REQUIRED_ANCHORS if anchor in line.lower()
        ],
        "problems": validate(line),
    }


def main(argv):
    problems = validate(EXCUSE)
    assert not problems, "; ".join(problems)
    assert len(EXCUSE) <= MAX_CHARS
    report = audit(EXCUSE)
    assert report["within_gate"] and report["in_target_band"]
    assert not report["retired_words_present"]
    assert len(report["anchors_present"]) == len(REQUIRED_ANCHORS)
    out_path = argv[1] if len(argv) > 1 else "/output/entry.txt"
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(EXCUSE + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
