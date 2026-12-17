"""Certify exact robust support in three dimensions using dyadic subdivision."""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product


@dataclass(frozen=True)
class Leaf:
    witnesses: tuple[int, ...]


@dataclass(frozen=True)
class Node:
    children: tuple


@dataclass(frozen=True)
class Cover:
    roots: tuple


@dataclass(frozen=True)
class Gap:
    direction: tuple[Q, Q, Q]
    deleted: tuple[int, ...]


def _data(points, threshold, k):
    pts = tuple(tuple(x) for x in points)
    if any(len(x) != 3 or any(type(v) is not int for v in x) for x in pts):
        raise ValueError("points must have three exact integer coordinates")
    if type(threshold) not in (int, Q) or type(k) is not int or k < 0:
        raise ValueError("threshold must be exact and k a nonnegative integer")
    return pts, Q(threshold)


def _roots():
    for a, b, c in product((-1, 1), repeat=3):
        yield ((a, 0, 0), (0, b, 0), (0, 0, c))


def _average(a, b):
    return tuple(Q(x + y, 2) for x, y in zip(a, b))


def _children(triangle):
    a, b, c = triangle
    ab, bc, ca = _average(a, b), _average(b, c), _average(c, a)
    return ((a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca))


def _score(p, direction):
    return sum(x * d for x, d in zip(p, direction))


def certify(points, threshold, k=0, depth=3):
    """Return Cover, Gap, or None (bound exhausted, not a counterexample)."""
    pts, t = _data(points, threshold, k)
    if type(depth) is not int or depth < 0:
        raise ValueError("depth must be a nonnegative integer")

    def search(triangle, d):
        passed = [tuple(i for i, p in enumerate(pts) if _score(p, v) >= t)
                  for v in triangle]
        for direction, hits in zip(triangle, passed):
            if len(hits) <= k:
                return Gap(tuple(map(Q, direction)), hits)
        common = set(passed[0]).intersection(*passed[1:])
        if len(common) > k:
            return Leaf(tuple(sorted(common)[:k+1]))
        if not d:
            return None
        records = tuple(search(t2, d-1) for t2 in _children(triangle))
        gap = next((r for r in records if isinstance(r, Gap)), None)
        if gap is not None:
            return gap
        return None if None in records else Node(records)

    records = tuple(search(t, depth) for t in _roots())
    gap = next((r for r in records if isinstance(r, Gap)), None)
    if gap is not None:
        return gap
    return None if None in records else Cover(records)


def verify(points, threshold, k, certificate):
    """Replay a certificate independently of search; do not accept None."""
    pts, t = _data(points, threshold, k)

    def indices(v):
        return (type(v) is tuple and
                all(type(i) is int and 0 <= i < len(pts) for i in v) and
                len(set(v)) == len(v))

    def replay(triangle, record):
        if type(record) is Leaf:
            s = record.witnesses
            return (indices(s) and len(s) > k and
                    all(_score(pts[i], a) >= t for i in s for a in triangle))
        if type(record) is not Node:
            return False
        cs = record.children
        return (type(cs) is tuple and len(cs) == 4 and
                all(replay(t2, r) for t2, r in zip(_children(triangle), cs)))

    if type(certificate) is Gap:
        v, d = certificate.direction, certificate.deleted
        return (type(v) is tuple and len(v) == 3 and
                all(type(x) in (int, Q) for x in v) and sum(map(abs, v)) == 1 and
                indices(d) and len(d) <= k and
                all(_score(p, v) < t for i, p in enumerate(pts) if i not in d))
    if type(certificate) is not Cover:
        return False
    rs = certificate.roots
    return (type(rs) is tuple and len(rs) == 8 and
            all(replay(triangle, record) for triangle, record in zip(_roots(), rs)))
