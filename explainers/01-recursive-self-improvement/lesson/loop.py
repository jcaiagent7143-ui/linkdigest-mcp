"""The whole idea in one function. Bring your own answer, test and improver."""

def improve(answer, habits, change, rewrite, score, tries, watch=None):
    best = score(answer)
    for n in range(tries):
        mine = rewrite(habits)            # 1. the improver changes one of its own habits
        new = change(answer, mine)        # 2. it makes a new version of the answer
        points = score(new)               # 3. the test
        better = points > best
        if better:                        # 4. better? keep both. If not, forget both.
            answer, habits, best = new, mine, points
        if watch: watch(n + 1, new, mine, points, better, answer, habits, best)
    return answer, habits, best

# Without recursion, `rewrite` gives the habits back unchanged:   rewrite = lambda habits: habits
