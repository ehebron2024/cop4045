"""
Problem 2: generators, lambdas, itertools and functools with the LCG
random number generator rnd_gen() from Problem 1.
"""

import functools
import itertools

from p1_hebron_eden import rnd_gen


# ---------------------------------------------------------------- part a)
def gen_rndtup(m):
    """Infinite generator of tuples (a, b) of random integers with
    0 <= a <= b < m, using rnd_gen(1, -1) as the source of randomness."""
    rnd = rnd_gen(1, -1)
    while True:
        x = next(rnd) % m
        y = next(rnd) % m
        yield (min(x, y), max(x, y))


def part_a():
    print("a) first 8 tuples from gen_rndtup(10):")
    print("  ", list(itertools.islice(gen_rndtup(10), 8)))


# ---------------------------------------------------------------- part b)
def part_b():
    # filterfalse keeps the tuples for which the predicate is False,
    # i.e. drops those with a + b < 6.
    tuples = itertools.islice(
        itertools.filterfalse(lambda t: t[0] + t[1] < 6, gen_rndtup(10)), 8)
    print("b) first 8 tuples from gen_rndtup(10) with a + b >= 6:")
    print("  ", ", ".join(str(t) for t in tuples))


# ---------------------------------------------------------------- part c)
def part_c():
    print("c) first 8 tuples (a, b) with 0 <= a <= b <= 100:")
    a_gen = (x % 101 for x in rnd_gen(1, -1))
    b_gen = (x % 101 for x in rnd_gen(2, -1))
    pairs = ((a, b) for a, b in zip(a_gen, b_gen) if a <= b)
    count = 0
    for t in pairs:
        print("  ", t)
        count += 1
        if count == 8:
            break


# ---------------------------------------------------------------- part d)
def part_d():
    nums = itertools.islice(
        filter(lambda x: x % 13 == 0,
               map(lambda x: x % 101, rnd_gen(1, -1))), 10)
    print("d) first 10 random numbers in [0, 100] divisible by 13:")
    print("  ", list(nums))


# ---------------------------------------------------------------- part e)
def part_e():
    selected = list(itertools.islice(
        filter(lambda t: t[0] + t[1] >= 5, gen_rndtup(m=10)), 10))
    total = functools.reduce(
        lambda acc, t: tuple(map(lambda p: p[0] + p[1], zip(acc, t))),
        selected, (0, 0))
    print("e) first 10 tuples from gen_rndtup(10) with a + b >= 5:")
    print("  ", selected)
    print("   component-wise sum:", total)


def main():
    part_a()
    part_b()
    part_c()
    part_d()
    part_e()


if __name__ == "__main__":
    main()
