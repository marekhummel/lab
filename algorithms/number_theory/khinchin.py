# Khinchin's constant is the limiting geometric mean of the continued fraction coefficients
# of almost every irrational number.
# https://www.youtube.com/watch?v=-mXaU3N9e8Y

from collections.abc import Iterator
from itertools import islice
from math import exp, log, modf, pi

# x = 2 ** (1 / 3)
x = exp(2 * pi)


def cont_frac(x) -> Iterator[int]:
    while True:
        f, i = modf(x)
        yield int(i)
        x = 1.0 / f


def geo_mean(ns):
    return exp(sum(log(n) for n in ns) / len(ns))


ns = list(islice(cont_frac(x), 1000000))
print(geo_mean(ns))
