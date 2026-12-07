"""
Problem 1: Linear Congruential Generator (LCG)

X(n+1) = (a * X(n) + c) mod m
with m = 2**32, a = 22695477, c = 1.
"""

M = 2 ** 32
A = 22695477
C = 1


class RndSeq:
    """Iterator that produces n pseudo-random numbers from seed x0.

    If n < 0 the sequence is infinite.
    """

    def __init__(self, x0, n):
        self.x = x0
        self.n = n
        self.count = 0

    def __iter__(self):
        return self

    def __next__(self):
        if 0 <= self.n <= self.count:
            raise StopIteration
        self.x = (A * self.x + C) % M
        self.count += 1
        return self.x


def rnd_gen(x0, n):
    """Generator that yields n pseudo-random numbers from seed x0.

    If n < 0 the sequence is infinite.
    """
    x = x0
    count = 0
    while n < 0 or count < n:
        x = (A * x + C) % M
        count += 1
        yield x


def main():
    print("RndSeq(2, 10): ", [i for i in RndSeq(2, 10)])
    print("rnd_gen(2, 10):", [i for i in rnd_gen(2, 10)])


if __name__ == "__main__":
    main()
