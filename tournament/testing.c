
// Test harness, appended to the student's tournament.c (whose main is renamed).
// Walks the tree guided by the expected shape, so it never follows a pointer
// that should be NULL.

#include <string.h>

int t_shape(node *n, int count)
{
    if (n == NULL)
    {
        return 0;
    }

    if (count == 1)
    {
        return n->previous[0] == NULL && n->previous[1] == NULL;
    }

    if (n->previous[0] == NULL || n->previous[1] == NULL || n->previous[0] == n->previous[1])
    {
        return 0;
    }

    return t_shape(n->previous[0], count / 2) && t_shape(n->previous[1], count / 2);
}

int t_same(team a, team b)
{
    return a.name == b.name && a.strength == b.strength;
}

int t_slots(node *n, int first, int count)
{
    if (count == 1)
    {
        return t_same(n->winner, teams[first]);
    }

    return t_slots(n->previous[0], first, count / 2) &&
           t_slots(n->previous[1], first + count / 2, count / 2);
}

int t_winners(node *n, int count)
{
    if (count == 1)
    {
        return 1;
    }

    team a = n->previous[0]->winner;
    team b = n->previous[1]->winner;
    team stronger = a.strength > b.strength ? a : b;

    return t_same(n->winner, stronger) && t_winners(n->previous[0], count / 2) &&
           t_winners(n->previous[1], count / 2);
}

// ./tournament_test final|shape|slots|winners first count
// final prints the winner in the node that create_tournament(first, count) returns,
// or NULL. The other tests end with exit code 0 if they hold, and 1 if not.
int main(int argc, char *argv[])
{
    if (argc != 4)
    {
        return 2;
    }

    char *test = argv[1];
    int first = atoi(argv[2]);
    int count = atoi(argv[3]);

    // The teams, as main fills them
    fill_teams();

    node *n = create_tournament(first, count);

    // Only reads the node that was returned, and none of its pointers
    if (strcmp(test, "final") == 0)
    {
        char *final = n == NULL ? "NULL" : "?";
        for (int i = 0; n != NULL && i < TEAM_COUNT; i++)
        {
            if (t_same(n->winner, teams[i]))
            {
                final = teams[i].name;
            }
        }

        printf("%s\n", final);
        return 0;
    }

    // The other tests walk the tree, so it needs the right shape first
    if (!t_shape(n, count))
    {
        return 1;
    }

    if (strcmp(test, "shape") == 0)
    {
        return 0;
    }

    if (strcmp(test, "slots") == 0)
    {
        return !t_slots(n, first, count);
    }

    if (strcmp(test, "winners") == 0)
    {
        return !t_winners(n, count);
    }

    return 2;
}
