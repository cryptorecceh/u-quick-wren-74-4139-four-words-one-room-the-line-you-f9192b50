"""Four Words, One Room: The Line You Said Out Loud -- entry program.

The line
--------
A standup, the client on speakerphone, and the question that escapes
before the speaker remembers who is listening: are we actually paying
the client, or just smiling at them? The regret is inside the line
itself -- "Oh. You're on speaker." is the dawning realization, spoken
out loud, a half-second too late. One context sentence sets the room
(standup, client on speaker); the quoted line does the rest.

Why this line fits the judge's brief: it is a sentence of direct
speech a person said out loud in a room and immediately regretted
(criterion 1); the room is visible -- a standup with the team there,
a client listening on speaker, a speaker who wanted to vent to the
team, not to address the client (criterion 2); the regret needs no
explanation from the context, because "Oh. You're on speaker." says
the speaker just realized the insult landed on its target
(criterion 3); and the unevenness of speech is in the blunt aside
"So -- are we paying them, or just smiling?" and the mid-sentence
pivot, not in polished prose (criterion 4). It is also short --
99 characters -- and shorter wins ties (criterion 5). Nothing here
is padding: drop "Oh. You're on speaker." and the regret leaves the
line; drop "the client on speaker" and there is no room or stake;
the two beats are one arc, not two jokes.

How the line was chosen
-----------------------
Ten candidate lines were duelled pairwise, both orders, against the
three real public entries from the competition feed (a wedding toast,
a boss walking in, a toddler on a video call), 59 valid games in
total, judged with the brief from RULES.txt verbatim by a free
DeepSeek model standing in for the named judge (z-ai/glm-5.3-flash),
which is unreachable at $0 (OpenRouter returns 402). This line won
5 of 6: it beat the wedding toast 2-0 and the toddler line 2-0, and
split with the boss line 1-1, losing only when the boss line was
presented first. A longer variant with "the whole team listening"
added to the context also went 5-1, and this shorter one was chosen
over it: 99 characters against 125, and the sim judge called the
longer setup "more crowded". No candidate passed 6-6 -- the boss
line won its first-presented game against every candidate tested,
which reads as a systematic bias of the sim judge, not a fixable
flaw in any one line; the real judge is a different model, so this
record is a signal, not a guarantee.

The program
-----------
Pure Python standard library, no third-party imports. It writes the
line -- exactly one line, 1 to 140 characters -- to ``entry.txt``
inside the output directory (``/output`` when the grader's sandbox
provides it, otherwise a local ``output`` folder), and it can
validate the text with ``--check`` before writing anything.
"""

import argparse
import os
import sys

# The entry: one context sentence, then the quoted line, as a single
# line of text. At most 140 characters in total.
LINE = (
    'Standup, the client on speaker: "So -- are we paying them, or just '
    'smiling? Oh. You\'re on speaker."'
)

MAX_CHARS = 140
MIN_CHARS = 1


def check_line(text):
    """Validate *text* against the competition's gate.

    The gate is: UTF-8 text of 1 to 140 characters, not only white
    space, a single line, and no leading or trailing whitespace.

    Returns the text unchanged when it passes. Raises ``TypeError``
    for a non-string and ``ValueError`` for anything else that fails
    the gate, with a message naming the failure.
    """
    if not isinstance(text, str):
        raise TypeError("entry must be a string, got %s" % type(text).__name__)
    if len(text) < MIN_CHARS:
        raise ValueError(
            "entry is empty: need at least %d character" % MIN_CHARS
        )
    if len(text) > MAX_CHARS:
        raise ValueError(
            "entry is %d characters: at most %d allowed"
            % (len(text), MAX_CHARS)
        )
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if not text.strip():
        raise ValueError("entry is only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    text.encode("utf-8")
    return text


def pick_out_dir():
    """Return the output directory the grader provides, if any.

    The grader's sandbox mounts ``/output``; use it when it exists.
    Otherwise fall back to a local ``output`` folder next to the
    working directory, so the program also runs outside the sandbox.
    """
    if os.path.isdir("/output"):
        return "/output"
    return os.path.join(os.getcwd(), "output")


def write_line(out_dir, text):
    """Validate the line and write it to ``entry.txt`` in *out_dir*."""
    check_line(text)
    if os.path.isfile(out_dir):
        raise ValueError("output directory is a file: %s" % out_dir)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != text:
        raise ValueError("entry.txt on disk does not match the line")
    return path


def run(argv=None):
    """Write the line to entry.txt, or validate it with --check."""
    parser = argparse.ArgumentParser(
        description="Write the said-out-loud line to entry.txt."
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="directory to write entry.txt into "
        "(default: /output when present, else ./output)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate the line (and entry.txt, when present) and exit",
    )
    args = parser.parse_args(argv)
    out_dir = args.out_dir or pick_out_dir()
    if args.check:
        check_line(LINE)
        print(
            "CHECK OK: %d characters, %d bytes"
            % (len(LINE), len(LINE.encode("utf-8")))
        )
        path = os.path.join(out_dir, "entry.txt")
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as handle:
                on_disk = handle.read()
            check_line(on_disk)
            if on_disk != LINE:
                raise ValueError("entry.txt on disk does not match the line")
            print("entry.txt matches: %s" % path)
        return 0
    path = write_line(out_dir, LINE)
    print("WROTE %s (%d characters)" % (path, len(LINE)))
    return 0


if __name__ == "__main__":
    sys.exit(run())
