# Octahedral Cover

Exact certificates for a finite list of integer vectors in three dimensions.
Given a rational threshold and an erasure budget, ask whether every direction
of unit L1 norm still has a vector scoring at least the threshold after any
allowed deletion. Repeated vectors at different indices count separately.

    >>> from octahedral_cover import certify, verify, Gap, Cover
    >>> from itertools import product
    >>> cube = list(product((-1, 1), repeat=3))
    >>> proof = certify(cube, 1)
    >>> isinstance(proof, Cover) and verify(cube, 1, 0, proof)
    True
    >>> failure = certify(cube, 1, k=1)
    >>> isinstance(failure, Gap) and verify(cube, 1, 1, failure)
    True

The eight sign faces of the unit L1 sphere are triangles. If the same k+1
point indices pass at the three vertices of a triangle, they also pass at
every interpolated direction. Otherwise midpoint subdivision yields four
smaller triangles; separate lists can certify those. A checked Gap gives
a rational direction and an explicit allowed deletion. None means the
subdivision budget was exhausted, not that the claim is false.

The verifier checks the supplied tree and witnesses without any search.
At most O(8 * 4**depth) triangles are visited, each evaluating three scores
per point. Fraction arithmetic and certificate size can be expensive.
Intended for small inputs. Python 3.10+, no dependencies.
Run python -B -m unittest and python -B -m doctest README.md. MIT licensed.
