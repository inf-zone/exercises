"""Not a problem: the memory check of tournament, inheritance, recover, stack and
doublylinkedlist.

Not check50.c.valgrind: valgrind 3.26 writes a malformed XML report when it finds a
leak (https://bugs.kde.org/show_bug.cgi?id=514613, fixed in 3.27.0), and check50 then
reports an error of its own (ParseError) instead of a failed check. Once cs50/cli comes
with valgrind 3.27 or later, go back to check50.c.valgrind and remove this directory.

Imported by path, not with check50.import_checks("../_valgrind"): that path is relative
to the checks being run, which for a challenge is one directory further down.
"""

import os
import re

import check50

REPORT = "valgrind.log"

VALGRIND = (
    "valgrind -q --leak-check=full --show-leak-kinds=all --errors-for-leak-kinds=all "
    f"--error-exitcode=99 --log-file={REPORT}"
)


def check(command, inputs=(), timeout=20, exit_help=None):
    """Fail unless *command*, given *inputs* one per line, runs under valgrind without
    memory errors and frees all its memory. *exit_help* is the hint for an exit code
    other than 0."""
    program = check50.run(f"{VALGRIND} {command}")

    for entry in inputs:
        program.stdin(entry, prompt=False)

    # A segmentation fault ends the check here, with check50's own message
    status = program.exit(timeout=timeout)
    hint = f"run valgrind {command} and read its report"

    if status == 99:
        log_report()
        raise check50.Failure(
            "valgrind found a memory error or memory that was never freed", help=hint
        )

    # Killed by another signal than SIGSEGV, the program has no exit code (None)
    if status is None:
        raise check50.Failure(
            "the program was killed before its memory could be checked", help=hint
        )

    if status != 0:
        raise check50.Failure(
            f"the program ended with exit code {status} before its memory could be checked",
            help=exit_help or hint,
        )


def log_report():
    """Log each error in valgrind's report once, with the first place in the student's
    code, as check50.c.valgrind does."""
    try:
        with open(REPORT) as f:
            report = re.sub(r"^==\d+== ?", "", f.read(), flags=re.MULTILINE)
    except OSError:
        return

    reported = []

    # One error per paragraph: what happened, then the stack frames
    for error in report.split("\n\n"):
        lines = error.strip().splitlines()
        if not lines:
            continue

        what = re.sub(r" in loss record \d+ of \d+$", "", lines[0])
        for file, line in re.findall(r"\((\S+?):(\d+)\)", error):
            if os.path.isfile(file):
                what += f" (file: {file}, line: {line})"
                break

        if what not in reported:
            reported.append(what)

    for what in reported:
        check50.log(what)
