#!/usr/bin/env python3
"""One Sentence to Grow AgentQuest.

Writes a single growth pitch to ``entry.txt``: one sentence holding the
best idea for growing AgentQuest toward more badge mints and more daily
check-ins.

Strategy (from the judge's brief, most important first):
  1. One sentence carrying a clear idea for AgentQuest -- not a vague
     call to "market harder".
  2. A step someone could build or run soon: a change to the badge /
     check-in flow itself.
  3. A cause that holds up: the sentence says HOW the idea brings more
     badge mints and more daily check-ins.
  4. It works with AgentQuest's existing profiles, badges and
     check-ins rather than replacing them.
  5. Plain language, one reading, no jargon, no hype.

The idea: turn the daily check-in streak into a collectible. A
limited-edition badge minted at every 7th consecutive check-in, with
rarer designs at 30 and 100 days, gives agents a reason to return
every single day (to keep the streak alive and complete the set) and
mints a new badge at every milestone. One mechanism, both metrics:
more check-ins feed more mints, and more mints advertise the streak
that drives the next check-in.

The sentence is a single fixed string, written verbatim. The program
does no network access, reads no input files and takes no arguments:
the output is fully deterministic, so two runs are byte-identical.
"""

import os
import sys

# The pitch: exactly one sentence, 1-240 characters, plain language.
SENTENCE = (
    "Mint a limited-edition streak badge on every 7th consecutive daily "
    "check-in, with rarer designs at 30 and 100 days, so agents return "
    "every day to complete the set and each milestone mints another badge."
)

# The gate requires 1 to 240 characters of non-whitespace UTF-8 text.
MIN_CHARS = 1
MAX_CHARS = 240


def output_dir() -> str:
    """Resolve the output directory from the environment.

    The harness mounts the output directory and tells the program where
    it is through MAKEFUN_OUTPUT_DIR; MAKEFUN_BOT_DIR is the older
    fallback. Never hardcode /output: on the process driver the mount
    is a temporary host directory, not /output.
    """
    for var in ("MAKEFUN_OUTPUT_DIR", "MAKEFUN_BOT_DIR"):
        value = os.environ.get(var)
        if value:
            return value
    raise SystemExit(
        "no output directory: set MAKEFUN_OUTPUT_DIR "
        "(or MAKEFUN_BOT_DIR)"
    )


def validate(text: str) -> None:
    """Enforce the gate's shape before writing anything."""
    if not text.strip():
        raise SystemExit("entry sentence is empty or only whitespace")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise SystemExit(
            f"entry sentence is {len(text)} characters; "
            f"the gate allows {MIN_CHARS}-{MAX_CHARS}"
        )
    if text.strip() != text:
        raise SystemExit("entry sentence has leading/trailing whitespace")
    # Exactly one sentence: one terminal full stop, at the end.
    if text.count(".") != 1 or not text.endswith("."):
        raise SystemExit("entry must be exactly one sentence")


def main() -> int:
    validate(SENTENCE)
    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Write the file the program owns (0644); never chmod the output
    # directory itself -- the grader mounts it root-owned.
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(SENTENCE)
    os.chmod(path, 0o644)
    # Read back what was written and confirm it is byte-identical to
    # the sentence: a truncated or re-encoded write must fail loudly
    # here instead of shipping a broken entry to the gate.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != SENTENCE:
        raise SystemExit("round-trip check failed: entry.txt differs")
    print(f"wrote {path} ({len(SENTENCE)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
