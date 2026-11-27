
// Test harness, appended to the student's tournament.c (whose main is renamed).
// Walks the tree guided by the expected shape, so it never follows a pointer
// that should be NULL.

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
        return t_same(n->winner, TEAMS[first]);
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

int main(int argc, char *argv[])
{
    if (argc != 3)
    {
        return 2;
    }
    int first = atoi(argv[1]);
    int count = atoi(argv[2]);

    node *n = create_tournament(first, count);

    // Only reads the node that was returned, and none of its pointers
    char *final = n == NULL ? "NULL" : "?";
    for (int i = 0; n != NULL && i < TEAM_COUNT; i++)
    {
        if (t_same(n->winner, TEAMS[i]))
        {
            final = TEAMS[i].name;
        }
    }
    printf("final=%s ", final);

    int shape = t_shape(n, count);
    printf(shape ? "shape_true " : "shape_false ");
    printf(shape && t_slots(n, first, count) ? "slots_true " : "slots_false ");
    printf(shape && t_slots(n, first, count) && t_winners(n, count) ? "winners_true\n"
                                                                     : "winners_false\n");
}
