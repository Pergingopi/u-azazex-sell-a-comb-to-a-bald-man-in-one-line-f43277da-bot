"""One line that sells a comb to a bald man.

The program drops a single sales line into ``entry.txt`` in the output
directory. The pitch treats the comb as a scalp polisher rather than a
hair tool: it names the product, states a price, and makes the missing
hair the reason to buy. The joke lives in the mismatch itself -- no
punchline is tacked on -- and the line is delivered deadpan, conviction
first, comic timing second, every word earning its place.

The sealed scorer's gate: ``entry.txt`` must be UTF-8 text of 1 to 199
characters and more than whitespace. The bound is enforced here before
anything is written, so an over-long line can never reach the judge.
"""

import os
import shutil
import sys
import tempfile

# The entry itself, one line, at most 199 characters. A plain constant:
# the run is deterministic, the same bytes on every machine, every time.
PITCH = (
    "Only $4.99: this comb doesn't miss your hair -- it polishes what "
    "replaced it, gliding over your scalp like a Zamboni until your "
    "head outshines the mirror."
)

CHAR_LIMIT = 199
ENTRY_NAME = "entry.txt"


def pick_output_dir(argv):
    """First command-line argument wins; otherwise the mounted /output."""
    return argv[1] if len(argv) > 1 else "/output"


def empty_output_dir(path):
    """Remove everything inside the output directory, never the directory.

    The grader mounts this folder, so deleting the mount point itself
    would fail the run. Files and links are unlinked; subdirectories go
    recursively.
    """
    for name in os.listdir(path):
        target = os.path.join(path, name)
        if os.path.isdir(target) and not os.path.islink(target):
            shutil.rmtree(target)
        else:
            os.unlink(target)


def check_pitch(line):
    """Apply the gate: non-blank, and no longer than CHAR_LIMIT."""
    if not line.strip():
        raise ValueError("pitch must not be blank")
    if len(line) > CHAR_LIMIT:
        raise ValueError(
            "pitch is %d characters, over the %d limit" % (len(line), CHAR_LIMIT)
        )


def stage_pitch(output_dir):
    """Write the pitch to a staging file inside the output directory.

    Staging inside the directory keeps the final rename on one
    filesystem. The staging file is created 0600 by the tempfile
    machinery, so it is opened to 0644 here: the grader runs as a
    different user and must be able to read the finished file.
    """
    fd, staging = tempfile.mkstemp(
        dir=output_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(PITCH + "\n")
        os.chmod(staging, 0o644)
    except BaseException:
        if os.path.exists(staging):
            os.unlink(staging)
        raise
    return staging


def publish_entry(output_dir):
    """Validate, empty, stage and rename the pitch into entry.txt."""
    check_pitch(PITCH)
    os.makedirs(output_dir, exist_ok=True)
    empty_output_dir(output_dir)
    staging = stage_pitch(output_dir)
    destination = os.path.join(output_dir, ENTRY_NAME)
    os.replace(staging, destination)
    return destination


def run(argv):
    """Entry point: pick the output directory and publish the line."""
    destination = publish_entry(pick_output_dir(argv))
    print("wrote %s (%d characters)" % (destination, len(PITCH)))
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv))
