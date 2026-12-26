"""Independently assign 30M initializations and practice permutations."""

from .reader_address import SEEDS

CELLS = ("packet_route", "packet_route_shift", "sequence_route", "sequence_route_shift")


def assignments(seed):
    i = SEEDS.index(seed)
    return tuple((SEEDS[(i+k) % 3], cell) for cell in CELLS[i:]+CELLS[:i] for k in (1, -1))


def schedule(rounds):
    if type(rounds) is not int or not 1 <= rounds <= 8:
        raise ValueError("Wrong factorial block")
    return [(s, *assignments(s)[j]) for j in range(rounds) for s in SEEDS]
