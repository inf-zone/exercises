import re

import check50
import check50.c

# The problem's own checks, for their helpers. Never `import *` from it: its
# checks would then run as the challenge's too.
problem = check50.import_checks("..")


@check50.check()
def exists():
    """tournament.c exists"""
    check50.exists("tournament.c")


@check50.check(exists)
def compiles():
    """tournament.c compiles"""
    check50.c.compile("tournament.c", lcs50=True)


@check50.check(compiles)
def third_place():
    """prints the tournament, then Platz 3: England"""
    problem.compare("./tournament", problem.EXPECTED + "Platz 3: England\n")


@check50.check(compiles)
def other_loser_stronger():
    """prints Platz 3: Frankreich if Frankreich is stronger than England"""
    last_line(strengths("frankreich", Frankreich=92), "Platz 3: Frankreich")


@check50.check(compiles)
def other_semi_final():
    """prints Platz 3: Argentinien if England beats Argentinien"""
    last_line(strengths("england", England=94), "Platz 3: Argentinien")


@check50.check(compiles)
def other_final():
    """prints Platz 3: Spanien if Frankreich and Argentinien reach the final"""
    last_line(strengths("spanien", Frankreich=96, England=85), "Platz 3: Spanien")


@check50.check(compiles)
def memory():
    """runs without memory errors and frees all memory"""
    problem.valgrind.check("./tournament", exit_help=problem.STILL_NULL)


def strengths(name, **changes):
    """Compile a copy of tournament.c with other strengths in fill_teams; returns its command."""
    code = open("tournament.c").read()

    # teams[i].name = "Frankreich"; followed by teams[i].strength = 89;
    for team, strength in changes.items():
        code, count = re.subn(
            r'(\bteams\[(\d+)\]\.name\s*=\s*"%s"\s*;\s*teams\[\2\]\.strength\s*=\s*)\d+'
            % team,
            r"\g<1>%d" % strength,
            code,
        )

        if count != 1:
            raise check50.Failure(
                f"could not find the strength of {team} in fill_teams",
                help="leave fill_teams as it is in the distribution code",
            )

    with open(f"{name}.c", "w") as f:
        f.write(code)

    check50.c.compile(f"{name}.c", lcs50=True)
    return f"./{name}"


def last_line(command, line):
    """Fail unless *command* prints 16 lines, the last of them *line*."""
    program = check50.run(command)
    lines = program.stdout().splitlines()

    if len(lines) != 16:
        raise check50.Failure(
            f"expected 16 lines of output (the tournament and third place), not {len(lines)}"
        )

    if lines[-1] != line:
        raise check50.Failure(f'expected "{line}" as last line, not "{lines[-1]}"')

    if program.exitcode != 0:
        raise check50.Failure(f"expected exit code 0, not {program.exitcode}")
