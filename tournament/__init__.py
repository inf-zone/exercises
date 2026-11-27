import re

import check50
import check50.c

EXPECTED = """Finale: Sieger Spanien
    Halbfinale: Sieger Spanien
        Viertelfinale: Sieger Frankreich
            Frankreich (89)
            Marokko (82)
        Viertelfinale: Sieger Spanien
            Spanien (95)
            Belgien (84)
    Halbfinale: Sieger Argentinien
        Viertelfinale: Sieger England
            England (91)
            Norwegen (78)
        Viertelfinale: Sieger Argentinien
            Argentinien (93)
            Schweiz (80)
"""


STILL_NULL = "does create_tournament still return NULL?"


@check50.check()
def exists():
    """tournament.c exists"""
    check50.exists("tournament.c")
    check50.include("testing.c")


@check50.check(exists)
def compiles():
    """tournament.c compiles"""
    check50.c.compile("tournament.c", lcs50=True)

    # A second program for the tests of create_tournament: the student's file with
    # its main renamed, followed by the test harness.
    tournament = re.sub(r"int\s+main", "int distro_main", open("tournament.c").read())
    testing = open("testing.c").read()
    with open("tournament_test.c", "w") as f:
        f.write(tournament)
        f.write("\n")
        f.write(testing)
    check50.c.compile("tournament_test.c", lcs50=True)


@check50.check(compiles)
def final_winner():
    """the node that create_tournament(0, 8) returns holds Spanien as winner"""
    out = check50.run("./tournament_test 0 8").stdout()
    if "final=NULL" in out:
        raise check50.Failure("create_tournament(0, 8) returned NULL", help=STILL_NULL)
    if "final=Spanien " not in out:
        raise check50.Failure("the winner in the node that create_tournament(0, 8) returns "
                              "is not Spanien")


@check50.check(compiles)
def correct_size():
    """create_tournament(0, 8) creates a tree of 15 nodes"""
    expect(0, 8, "shape", "create_tournament(0, 8) did not create 15 nodes: 7 matches with two "
           "previous nodes each and 8 starting slots whose previous pointers are NULL")


@check50.check(correct_size)
def starting_slots():
    """starting slots hold the teams in the order of TEAMS"""
    expect(0, 8, "slots", "the starting slots do not hold TEAMS[0], TEAMS[1], … TEAMS[7] "
           "from left to right")


@check50.check(correct_size)
def winners():
    """the stronger team wins every match"""
    expect(0, 8, "winners", "in at least one match the winner is not the stronger of the two "
           "winners before")


@check50.check(correct_size)
def smaller_tournaments():
    """create_tournament works for 1, 2 and 4 teams, also from the middle of TEAMS"""
    for first, count in [(0, 1), (5, 1), (0, 2), (6, 2), (0, 4), (4, 4)]:
        for part in ["shape", "slots", "winners"]:
            expect(first, count, part,
                   f"create_tournament({first}, {count}) does not create a correct tournament")


@check50.check(compiles)
def output():
    """prints the tournament of the 2026 World Cup"""
    compare("./tournament", EXPECTED)


def compare(command, text):
    """Fail unless *command* prints exactly *text* and exits with 0."""
    program = check50.run(command)
    out = program.stdout()
    expected, actual = text.splitlines(), out.splitlines()
    for number, line in enumerate(expected, start=1):
        if number > len(actual):
            raise check50.Failure(
                f"the output ends after {len(actual)} of {len(expected)} lines",
                help=STILL_NULL if not actual else None,
            )
        if actual[number - 1] != line:
            raise check50.Failure(f'line {number}: expected "{line}", not "{actual[number - 1]}"')
    if len(actual) > len(expected):
        raise check50.Failure(f"expected {len(expected)} lines of output, not {len(actual)}")
    status = program.exitcode
    if status != 0:
        raise check50.Failure(
            f"the output is correct, but the program then ended with exit code {status}, not 0",
            help="does free_tournament read a node after freeing it?",
        )


@check50.check(compiles)
def frees_memory():
    """runs without memory errors, and free_tournament frees all memory"""
    memory("./tournament")


def memory(command):
    """Fail unless *command* runs under valgrind without errors and leaks."""
    # Not check50.c.valgrind: with valgrind 3.26 its XML report of a leak is malformed,
    # and check50 then reports an error of its own instead of a failed check.
    status = check50.run(
        "valgrind -q --leak-check=full --show-leak-kinds=all --errors-for-leak-kinds=all "
        f"--error-exitcode=99 {command}"
    ).exit(timeout=20)
    if status == 99:
        raise check50.Failure(
            "valgrind found a memory error or memory that was never freed",
            help=f"run valgrind {command} and read its report",
        )
    if status == 1:
        raise check50.Failure("the program ended with exit code 1", help=STILL_NULL)
    if status != 0:
        raise check50.Failure(
            f"the program crashed (exit code {status}) before its memory could be checked",
            help=f"run valgrind {command} and read its report",
        )


def expect(first, count, part, message):
    """Run the test program for create_tournament(first, count); fail unless *part* holds."""
    out = check50.run(f"./tournament_test {first} {count}").stdout()
    if f"{part}_true" not in out:
        raise check50.Failure(message)
