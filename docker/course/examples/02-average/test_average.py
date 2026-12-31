# Run with:  agc test test_average.py          (add a file name to test another version)
# Fly the same cases again:  CSF_SEED=12345 agc test test_average.py
import random, sys
from collections import Counter
from agctest import run_vectors, to_word, to_int, random_word, new_seed, MAXPOS
program = sys.argv[1] if len(sys.argv) > 1 else "average.agc"

# 1. THE MODEL. Written from the specification, never from the AGC code.
def model(x, y):
    return int((x + y) / 2)                      # int() rounds toward zero

# 2. DIRECTED TESTS. The cases a person thinks of.
directed = [(0, 0), (2, 4), (100, 200), (-6, -8), (50, -50), (7, 8), (1000, 3000)]

# 3. CONSTRAINED RANDOM TESTS. The constraint is a claim about the mission:
#    "two readings of one sensor never differ by more than 200 counts."
seed = new_seed(); rng = random.Random(seed)
def pair():
    x = random_word(rng)
    v = to_int(x)
    return x, random_word(rng, max(-MAXPOS, v - 200), min(MAXPOS, v + 200))
rand = [pair() for _ in range(1000)]

# 4. COVERAGE. Did the random cases reach the places that matter?
def bin_of(x, y):
    s = x + y
    return ("sum overflows +" if s > MAXPOS else "sum overflows -" if s < -MAXPOS else
            "sum is zero" if s == 0 else "sum positive" if s > 0 else "sum negative")

def fly(name, words):
    fails = []
    for (a, l), (ra, _) in zip(words, run_vectors(program, "AVERAGE", words)):
        want = model(to_int(a), to_int(l))
        if to_int(ra) != want: fails.append((to_int(a), to_int(l), want, to_int(ra)))
    print(f"{'PASS' if not fails else 'FAIL'}  {name}: {len(words) - len(fails)} of {len(words)} correct")
    for x, y, want, got in fails[:3]: print(f"      average of {x} and {y}: expected {want}, got {got}")
    return not fails

ok = fly("directed tests", [(to_word(x), to_word(y)) for x, y in directed])
ok &= fly(f"constrained random tests, seed {seed}", rand)
cover = Counter(bin_of(to_int(a), to_int(l)) for a, l in rand)
print("Coverage:", ", ".join(f"{b} {cover[b]}" for b in
      ("sum positive", "sum negative", "sum is zero", "sum overflows +", "sum overflows -")))
ok &= len(cover) == 5
print("GO" if ok else "NO-GO"); sys.exit(not ok)
