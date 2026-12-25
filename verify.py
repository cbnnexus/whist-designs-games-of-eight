"""Generalized whist designs with games of eight and one player resting:
builds and checks 24 schedules on v = 8n + 1 players.

Every schedule has v rounds.  In each round one player rests and the other
8n players are split into n games of eight.  A game is two teams of four,
and each team of four is two pairs:  [[a, b, c, d], [e, f, g, h]]  has the
pairs [a, b], [c, d], [e, f], [g, h].

  (4,8) GWhD(v): every two players are in the same team of four exactly 3
                 times and in the same game on opposite teams exactly 4 times.
  (2,8) GWhD(v): every two players are in the same pair exactly once and in
                 the same game in different pairs exactly 6 times.

Each schedule built here is both at once, except those on 33, 161, 321 and
545 players, which are (4,8) GWhD(v) only.

  python -I -S verify.py                 build and check all 24 schedules
  python -I -S verify.py 177 553         only these orders
  python -I -S verify.py --export DIR    also write DIR/<v>.json

Standard library only, Python 3.9 or later.  About a minute for all.
"""
import json
import os
import sys

# ----------------------------------------------------------------------------
# The exact check, from the definition
# ----------------------------------------------------------------------------


def check_gwhd(rounds, v, t, k=8):
    """Is this a (t,k) generalized whist design on players 0..v-1, v = 1 (mod k)?
    rounds -> games -> teams -> players.  Returns (ok, message, distinct games)."""
    if type(v) is not int or k % t or v % k != 1:
        return False, "bad parameters", 0
    if len(rounds) != v:
        return False, "expected %d rounds, found %d" % (v, len(rounds)), 0
    same = [(a, b) for a in range(k) for b in range(a + 1, k) if a // t == b // t]
    other = [(a, b) for a in range(k) for b in range(a + 1, k) if a // t != b // t]
    partner = [0] * (v * v)
    opponent = [0] * (v * v)
    rests = [0] * v
    games = set()
    for ri, rd in enumerate(rounds):
        if len(rd) != (v - 1) // k:
            return False, "round %d has %d games" % (ri, len(rd)), 0
        seen = bytearray(v)
        for game in rd:
            if len(game) != k // t or any(len(team) != t for team in game):
                return False, "round %d has a game of the wrong shape" % ri, 0
            p = [x for team in game for x in team]
            for x in p:
                if type(x) is not int or not 0 <= x < v:
                    return False, "round %d has a bad label" % ri, 0
                if seen[x]:
                    return False, "player %d is twice in round %d" % (x, ri), 0
                seen[x] = 1
            for a, b in same:
                x, y = p[a], p[b]
                partner[x * v + y if x < y else y * v + x] += 1
            for a, b in other:
                x, y = p[a], p[b]
                opponent[x * v + y if x < y else y * v + x] += 1
            games.add(frozenset(p))
        absent = [x for x in range(v) if not seen[x]]
        if len(absent) != 1:
            return False, "round %d rests %d players" % (ri, len(absent)), 0
        rests[absent[0]] += 1
    if any(c != 1 for c in rests):
        return False, "some player does not rest exactly once", 0
    for x in range(v):
        for y in range(x + 1, v):
            if partner[x * v + y] != t - 1 or opponent[x * v + y] != k - t:
                return False, "players %d and %d: partners %d times, opponents %d times" % (
                    x, y, partner[x * v + y], opponent[x * v + y]), 0
    return True, "ok", len(games)


def as_pairs(rounds):
    """The same schedule with every team of four read as its two pairs."""
    return [[[pair for team in game for pair in (team[0:2], team[2:4])] for game in rd] for rd in rounds]


# ----------------------------------------------------------------------------
# Finite fields of prime or prime-square order; elements are 0 .. q-1
# ----------------------------------------------------------------------------


class GF:
    def __init__(self, q):
        p = next(d for d in range(2, q + 1) if q % d == 0)
        if q not in (p, p * p):
            raise ValueError("q must be a prime or the square of a prime")
        self.q, self.p, self.ext = q, p, q != p
        if self.ext:   # elements a + b*w with w*w = r, r a non-square; coded as a + p*b
            squares = {(x * x) % p for x in range(p)}
            self.r = next(x for x in range(2, p) if x not in squares)

    def add(self, a, b):
        p = self.p
        if not self.ext:
            return (a + b) % p
        return (a % p + b % p) % p + p * ((a // p + b // p) % p)

    def neg(self, a):
        p = self.p
        if not self.ext:
            return (-a) % p
        return (-(a % p)) % p + p * ((-(a // p)) % p)

    def mul(self, a, b):
        p = self.p
        if not self.ext:
            return (a * b) % p
        a0, a1, b0, b1 = a % p, a // p, b % p, b // p
        return (a0 * b0 + self.r * a1 * b1) % p + p * ((a0 * b1 + a1 * b0) % p)

    def primitive(self):
        for e in range(2, self.q):
            x, n = e, 1
            while x != 1:
                x, n = self.mul(x, e), n + 1
            if n == self.q - 1:
                return e

    def half_system(self):
        """One of each pair {e, -e} of nonzero elements."""
        T, seen = [], set()
        for e in range(1, self.q):
            if e not in seen:
                seen.update((e, self.neg(e)))
                T.append(e)
        return T


_small = {}


def field_design(q):
    """Schedule on a field of order q = 8n + 1 (Abel, Finizio, Greig and Morales 2009,
    Theorem 3.8): with x a primitive element, the n games
      x^i * [[1, x^4n, x^2n, x^6n], [x^n, x^5n, x^3n, x^7n]],  0 <= i < n,
    and their translates.  Round g rests player g."""
    if q not in _small:
        F, n = GF(q), (q - 1) // 8
        x = F.primitive()
        pw = [1]
        for _ in range(q - 2):
            pw.append(F.mul(pw[-1], x))
        base = [[[pw[i], pw[i + 4 * n], pw[i + 2 * n], pw[i + 6 * n]],
                 [pw[i + n], pw[i + 5 * n], pw[i + 3 * n], pw[i + 7 * n]]] for i in range(n)]
        _small[q] = [[[[F.add(y, g) for y in team] for team in game] for game in base] for g in range(q)]
    return _small[q]


# ----------------------------------------------------------------------------
# Frames of type 8^q and 16^q (Theorems 1 and 2 of the README)
# ----------------------------------------------------------------------------


def dot(u, x):
    return bin(u & x).count("1") & 1


def pair_up(S, v):
    """Split the set S of labels into pairs {a, a xor v}."""
    out, used = [], set()
    for a in sorted(S):
        if a not in used:
            assert (a ^ v) in S and a ^ v != a
            used.update((a, a ^ v))
            out.append((a, a ^ v))
    return out


def lift_eight(F, Q, R, v, d):
    """A block of eight labels, teams Q and R, pairs of difference v: one game for each nonzero x."""
    (q1, q2), (q3, q4) = pair_up(Q, v)
    (r1, r2), (r3, r4) = pair_up(R, v)
    n, m = F.neg, F.mul
    base = [[(q1, d[0]), (q2, n(d[0])), (q3, d[1]), (q4, n(d[1]))],
            [(r1, d[2]), (r2, n(d[2])), (r3, d[3]), (r4, n(d[3]))]]
    return [[[(a, m(c, x)) for a, c in team] for team in base] for x in range(1, F.q)]


def lift_four(F, S, v, way, d, T):
    """A block of four labels, each used twice, pairs {a,b}, {c,e} of difference v:
    one game for each s in the half-system T."""
    (a, b), (c, e) = pair_up(S, v)
    n, m = F.neg, F.mul
    d1, d2, d3, d4 = d
    if way == "A1":     # teams {a,a,b,b}, {c,c,e,e}; a pair is one label with both signs
        base = [[(a, d1), (a, n(d1)), (b, d2), (b, n(d2))], [(c, d3), (c, n(d3)), (e, d4), (e, n(d4))]]
    elif way == "A2":   # the same teams; a pair is two labels with one sign
        base = [[(a, d1), (b, d2), (a, n(d1)), (b, n(d2))], [(c, d3), (e, d4), (c, n(d3)), (e, n(d4))]]
    else:               # "B": one team for each sign
        base = [[(a, d1), (b, d2), (c, d3), (e, d4)], [(a, n(d1)), (b, n(d2)), (c, n(d3)), (e, n(d4))]]
    return [[[(lab, m(co, s)) for lab, co in team] for team in base] for s in T]


T1_SPLIT = {1: ("A1", 2), 2: ("A2", 4), 4: ("A2", 1), 3: ("B", 7), 5: ("B", 2), 6: ("B", 6), 7: ("B", 5)}


def labels_8():
    """Theorem 1: eight classes on the labels 0..7 (bit vectors).  A block is
    ("8", team Q, team R, pair difference) or ("4", labels, pair difference, arrangement)."""
    L = range(8)
    out = [[("8", [a for a in L if dot(7, a) == 0], [a for a in L if dot(7, a) == 1], 3)]]
    for u in range(1, 8):
        way, v = T1_SPLIT[u]
        out.append([("4", [a for a in L if dot(u, a) == bit], v, way) for bit in (0, 1)])
    return out


def lift(F, classes):
    """The partial rounds missing the hole 0, one for each class of labels."""
    T = F.half_system()
    d = T[:4]
    return [[g for blk in cls for g in (lift_eight(F, blk[1], blk[2], blk[3], d) if blk[0] == "8"
                                        else lift_four(F, blk[1], blk[2], blk[3], d, T))] for cls in classes]


def label_conditions(h, classes):
    """The conditions on the labels under which the lifted classes form a frame for
    every odd prime power q >= 9 (README, 'Conditions on the labels')."""
    if len(classes) != h:
        return False
    game = [[0] * h for _ in range(h)]
    team = [[0] * h for _ in range(h)]
    pair = [[0] * h for _ in range(h)]
    fours = [[0, 0, 0] for _ in range(h)]   # through each label: all, arrangement A1 or A2, A1
    for cls in classes:
        if sorted(a for blk in cls for a in (blk[1] + blk[2] if blk[0] == "8" else blk[1])) != list(range(h)):
            return False
        for blk in cls:
            if blk[0] == "8":
                _, Q, R, v = blk
                pair_up(Q, v), pair_up(R, v)
                for a in Q + R:
                    for b in Q + R:
                        if a != b:
                            game[a][b] += 1
                            team[a][b] += (a in Q) == (b in Q)
                            pair[a][b] += a ^ b == v
            else:
                _, S, v, way = blk
                pair_up(S, v)
                for a in S:
                    fours[a][0] += 1
                    fours[a][1] += way != "B"
                    fours[a][2] += way == "A1"
                    for b in S:
                        if a != b:
                            game[a][b] += 2
                            if way == "B":
                                team[a][b] += 1
                                pair[a][b] += a ^ b == v
                            else:
                                team[a][b] += 2 * (a ^ b == v)
                                pair[a][b] += way == "A2" and a ^ b == v
    return all(f == [7, 3, 1] for f in fours) and all(
        (game[a][b], team[a][b], pair[a][b]) == (7, 3, 1) for a in range(h) for b in range(h) if a != b)


T2_LINES = [([1, 2, 3], "A1", 1), ([4, 8, 12], "A2", 4), ([5, 10, 15], "A2", 5), ([6, 11, 13], "B", 6),
            ([7, 9, 14], "B", 7), ([1, 4, 5], "B", 1), ([2, 8, 10], "B", 8)]
T2_PLANES = [(3, [3, 8, 11], 11), (6, [6, 9, 15], 9), (7, [3, 8, 11], 3), (9, [2, 13, 15], 2), (11, [7, 9, 14], 14),
             (12, [3, 12, 15], 15), (13, [2, 12, 14], 12), (14, [7, 10, 13], 13), (15, [6, 10, 12], 10)]


def cosets16(sub):
    sub = sorted(set(sub) | {0})
    out, seen = [], set()
    for x in range(16):
        if x not in seen:
            out.append(sorted(x ^ s for s in sub))
            seen.update(out[-1])
    return out


def labels_16():
    """Theorem 2: sixteen classes on the labels 0..15 (bit vectors)."""
    out = []
    for line, way, v in T2_LINES:
        out.append([("4", co, v, way) for co in cosets16(line)])
    for u, U, v in T2_PLANES:
        cls = []
        for co in cosets16([x for x in range(16) if dot(u, x) == 0]):
            Q = sorted(co[0] ^ x for x in [0] + U)
            cls.append(("8", Q, [x for x in co if x not in Q], v))
        out.append(cls)
    return out


def frame_from_classes(F, h, classes):
    """rest[p] = the games played, outside its hole, in the round where p = y*h + a rests."""
    return {y * h + a: [[[F.add(x, y) * h + lab for lab, x in team] for team in game] for game in classes[a]]
            for y in range(F.q) for a in range(h)}


# ----------------------------------------------------------------------------
# Frames of type 24^q, q = 11, 23, 31 (Theorem 3 of the README): labels 8*c + b
# for (b, c) in Z_8 x Z_3, points (label, x) with x modulo q.
# z, two games developed by (q-1)/2 steps, two games developed by q-1 steps.
# ----------------------------------------------------------------------------

T3 = {
    11: (2,
         [[[[0, 8], [0, 3], [5, 4], [7, 7]], [[7, 9], [13, 10], [5, 2], [15, 1]]],
          [[[10, 1], [14, 10], [1, 8], [3, 3]], [[19, 2], [1, 4], [17, 9], [3, 7]]]],
         [[[[11, 6], [18, 3], [6, 8], [18, 7]], [[15, 2], [14, 9], [4, 4], [17, 10]]],
          [[[9, 6], [6, 4], [23, 2], [8, 1]], [[20, 8], [12, 3], [16, 5], [21, 7]]]]),
    23: (5,
         [[[[0, 10], [0, 13], [5, 4], [7, 19]], [[7, 12], [13, 2], [5, 11], [15, 21]]],
          [[[10, 6], [14, 17], [1, 15], [3, 8]], [[19, 13], [1, 1], [17, 10], [3, 22]]]],
         [[[[11, 9], [18, 5], [6, 10], [18, 13]], [[15, 3], [14, 2], [4, 20], [17, 16]]],
          [[[9, 4], [6, 12], [23, 15], [8, 3]], [[20, 19], [12, 8], [16, 1], [21, 21]]]]),
    31: (3,
         [[[[0, 21], [0, 10], [5, 7], [7, 24]], [[7, 25], [13, 17], [5, 6], [15, 14]]],
          [[[10, 25], [14, 6], [1, 17], [3, 14]], [[19, 15], [1, 9], [17, 16], [3, 22]]]],
         [[[[11, 13], [18, 12], [6, 24], [18, 14]], [[15, 11], [14, 9], [4, 3], [17, 15]]],
          [[[9, 24], [6, 9], [23, 5], [8, 20]], [[20, 17], [12, 4], [16, 28], [21, 10]]]]),
}


def frame_24(q):
    z, half, full = T3[q]

    def step(game, k):   # k times the map (b, c, x) -> (3b, c, z*x)
        zk = pow(z, k, q)
        return [[(8 * (a // 8) + (3 * (a % 8)) % 8 if k % 2 else a, (x * zk) % q) for a, x in team] for team in game]

    start = [step(g, k) for g in half for k in range((q - 1) // 2)] + [step(g, k) for g in full for k in range(q - 1)]

    def shift(a, s):
        return 8 * ((a // 8 + s // 8) % 3) + (a % 8 + s % 8) % 8

    return {y * 24 + s: [[[((x + y) % q) * 24 + shift(a, s) for a, x in team] for team in game] for game in start]
            for y in range(q) for s in range(24)}


# ----------------------------------------------------------------------------
# Putting schedules together
# ----------------------------------------------------------------------------


def fill(v, rest, groups, designs):
    """Players 0..v-2 in the given groups, player v-1 alone.  rest[p] = the games
    outside the group of p in the round where p rests.  Each group with player v-1
    added plays the schedule designs[group size + 1], whose round i rests its
    player i; its player 0 is v-1."""
    rounds = [None] * v
    last = []
    for grp in groups:
        pts = [v - 1] + list(grp)
        small = designs(len(pts))
        last.extend([[pts[x] for x in team] for team in game] for game in small[0])
        for i in range(1, len(pts)):
            rounds[pts[i]] = list(rest[pts[i]]) + [[[pts[x] for x in team] for team in game] for game in small[i]]
    rounds[v - 1] = last
    return rounds


def from_frame(h, q, rest):
    return fill(h * q + 1, rest, [[y * h + a for a in range(h)] for y in range(q)], field_design)


def design_8q(q):
    F = GF(q)
    return from_frame(8, q, frame_from_classes(F, 8, lift(F, labels_8())))


def design_16q(q):
    F = GF(q)
    return from_frame(16, q, frame_from_classes(F, 16, lift(F, labels_16())))


def design_24q(q):
    return from_frame(24, q, frame_24(q))


def blocks_8_9():
    """Blocks of nine on 9 groups of 8 (the plane of order 8 less a point); points 8*group + i."""
    def mul8(a, b):
        r = 0
        for i in range(3):
            if (b >> i) & 1:
                r ^= a << i
        for i in (4, 3):
            if (r >> i) & 1:
                r ^= 0b1011 << (i - 3)
        return r
    return [[x * 8 + (mul8(m, x) ^ c) for x in range(8)] + [64 + m] for m in range(8) for c in range(8)]


def blocks_8_10():
    """Blocks of nine on 10 groups of 8 (the affine plane of order 9 less a point)."""
    F = GF(9)
    groups = [[(x, F.mul(m, x)) for x in range(1, 9)] for m in range(9)] + [[(0, y) for y in range(1, 9)]]
    num = {pt: 8 * gi + i for gi, grp in enumerate(groups) for i, pt in enumerate(grp)}
    blocks = [[num[(x, F.add(F.mul(m, x), c))] for x in range(9)] for m in range(9) for c in range(1, 9)]
    return blocks + [[num[(c, y)] for y in range(9)] for c in range(1, 9)]


def add_blocks_of_nine(rest, blocks):
    """Each block of nine plays the schedule on nine players; its round resting p joins rest[p]."""
    nine = field_design(9)
    for blk in blocks:
        for i, p in enumerate(blk):
            rest.setdefault(p, []).extend([[blk[x] for x in team] for team in game] for game in nine[i])


def design_897():
    """Lines of the affine plane of order 11 in 10 directions, two further directions as points."""
    f10 = {}
    add_blocks_of_nine(f10, blocks_8_10())
    F = GF(11)
    f11 = frame_from_classes(F, 8, lift(F, labels_8()))
    rest = {}
    for a in range(11):
        for b in range(11):
            blk = [g * 11 + (a * g + b) % 11 for g in range(10)] + ([110 + a] if a < 2 else [])
            fr = f11 if len(blk) == 11 else f10
            for i, p in enumerate(blk):
                for r in range(8):
                    rest.setdefault(p * 8 + r, []).extend(
                        [[blk[x // 8] * 8 + x % 8 for x in team] for team in game] for game in fr[i * 8 + r])
    groups = [[(g * 11 + x) * 8 + r for x in range(11) for r in range(8)] for g in range(10)]
    groups.append([(110 + x) * 8 + r for x in range(2) for r in range(8)])
    return fill(897, rest, groups, field_design)


_big = {}


def design_lemma67(r):
    """Nine groups of 23 and one of r, every point replaced by eight, one more point
    (compare Abel et al. 2009, Lemma 6.7)."""
    v = (207 + r) * 8 + 1
    nine, ten = blocks_8_9(), blocks_8_10()
    rest = {}
    for a in range(23):
        for b in range(23):
            td = [g * 23 + (a * g + b) % 23 for g in range(9)] + ([207 + a] if a < r else [])
            add_blocks_of_nine(rest, [[td[p // 8] * 8 + p % 8 for p in blk] for blk in (ten if len(td) == 10 else nine)])
    groups = [[(g * 23 + x) * 8 + k for x in range(23) for k in range(8)] for g in range(9)]
    groups.append([(207 + x) * 8 + k for x in range(r) for k in range(8)])

    def designs(size):
        if size not in _big:
            _big[size] = design_8q((size - 1) // 8) if size in (105, 185) else field_design(size)
        return _big[size]
    return fill(v, rest, groups, designs)


# ----------------------------------------------------------------------------
# Schedules from groups that are not abelian: v = 33, 161, 321, 385, 545
# ----------------------------------------------------------------------------

# Five games on the group of order 160.  The first is mapped to itself by phi^2; with its image
# under phi and the images of the other four under phi, phi^2, phi^3 they miss only the 16
# elements (i, j, 0) with j even.
S160 = [[[131, 134, 26, 39], [22, 103, 77, 68]],
        [[35, 33, 119, 27], [12, 21, 96, 108]], [[85, 82, 156, 58], [71, 43, 29, 57]],
        [[75, 41, 86, 137], [142, 54, 3, 139]], [[155, 143, 157, 116], [24, 61, 92, 59]]]

# Four games on Q_32 and one fixed player (-1); together they miss only the identity.
S33 = [[[-1, 16, 19, 1], [2, 8, 22, 30]], [[31, 7, 26, 14], [10, 17, 11, 12]],
       [[13, 3, 9, 18], [24, 4, 27, 15]], [[6, 5, 20, 29], [23, 25, 28, 21]]]
# Four games on Z_9 : Z_4; together they miss only the subgroup {0, 1, 2, 3}.
S36 = [[[31, 14, 15, 20], [9, 18, 6, 5]], [[17, 4, 29, 12], [28, 32, 16, 26]],
       [[23, 34, 33, 25], [19, 10, 24, 30]], [[8, 11, 7, 21], [27, 22, 13, 35]]]
# Three games on the group of order 384; with their images under alpha they miss only {0, ..., 23}.
S384 = [[[354, 174, 360, 133], [90, 253, 100, 274]], [[33, 188, 370, 153], [320, 347, 203, 235]],
        [[130, 194, 351, 311], [243, 25, 317, 182]]]


def q32(a, b):
    """Product in Q_32 = <x, y : x^16 = 1, y^2 = x^8, y x = x^-1 y>; x^k y^e is 16e + k."""
    e1, k1, e2, k2 = a // 16, a % 16, b // 16, b % 16
    k = k1 - k2 if e1 else k1 + k2
    return (k + 8) % 16 if e1 and e2 else 16 * (e1 + e2) + k % 16


def design_33():
    """Schedule on Q_32 and one fixed player.  Player 0 is the fixed one and player g + 1 is
    the group element g; round i rests player i."""
    if 33 not in _big:
        V = [0, 4, 8, 12]
        first = [[[q32(u, r) + 1 for u in V], [q32(q32(u, 16), r) + 1 for u in V]] for r in range(4)]
        _big[33] = [first] + [[[[0 if u < 0 else q32(u, g) + 1 for u in team] for team in game] for game in S33]
                              for g in range(32)]
    return _big[33]


def z8z4z5(a, b):
    """Product (i1, j1, y1)(i2, j2, y2) = (i1 + 3^j1 i2, j1 + j2, y1 + y2), i modulo 8, j modulo 4,
    y modulo 5; (i, j, y) is 5(4i + j) + y."""
    i1, j1, y1, i2, j2, y2 = a // 20, a // 5 % 4, a % 5, b // 20, b // 5 % 4, b % 5
    return (4 * ((i1 + 3 ** j1 * i2) % 8) + (j1 + j2) % 4) * 5 + (y1 + y2) % 5


def phi160(u):
    """The automorphism (i, j, y) -> (3i + s_j, 2i + j, 2y) with s = (0, 1, 4, 5); its order is 4."""
    i, j, y = u // 20, u // 5 % 4, u % 5
    return (4 * ((3 * i + (0, 1, 4, 5)[j]) % 8) + (2 * i + j) % 4) * 5 + 2 * y % 5


def design_161():
    """Frame of type 16^10 on the group of order 160, holes filled with the schedule on 17 players."""
    starter = []
    for k, game in enumerate(S160):
        for _ in range(2 if k == 0 else 4):
            starter.append(game)
            game = [[phi160(u) for u in team] for team in game]
    rest = {g: [[[z8z4z5(u, g) for u in team] for team in game] for game in starter] for g in range(160)}
    holes = [[(4 * i + j) * 5 + y for i in range(8) for j in (p, p + 2)] for p in range(2) for y in range(5)]
    return fill(161, rest, holes, field_design)


def z9z4(a, b):
    """Product (x1, y1)(x2, y2) = (x1 + (-1)^y1 x2, y1 + y2), x modulo 9, y modulo 4; (x, y) is 4x + y."""
    x1, y1, x2, y2 = a // 4, a % 4, b // 4, b % 4
    return ((x1 - x2 if y1 % 2 else x1 + x2) % 9) * 4 + (y1 + y2) % 4


def design_321():
    """Ten groups of 8 (the affine plane of order 9 less a point), every point replaced by four;
    each block of nine carries the frame of type 4^9 on Z_9 : Z_4."""
    rest = {}
    for blk in blocks_8_10():
        def name(u, blk=blk):   # the coset {0,1,2,3} u, which is (x, even), (-x, odd), sits on one point
            return blk[(-(u // 4) if u % 2 else u // 4) % 9] * 4 + u % 4
        for g in range(36):
            rest.setdefault(name(g), []).extend(
                [[name(z9z4(u, g)) for u in team] for team in game] for game in S36)
    return fill(321, rest, [list(range(32 * i, 32 * i + 32)) for i in range(10)], lambda size: design_33())


def group_384():
    """The elements (x, y, c, d), x in GF(16) = F_2[t]/(t^4 + t + 1), y in GF(4) = {0, 1, t^5, t^10},
    c modulo 2, d modulo 3, coded ((4x + i) 2 + c) 3 + d with y the i-th element of GF(4).
    Product: (x1 + x2, y1 + y2 + pi(x1 x2^4), c1 + c2, d1 + d2), where pi(a + b t) = a for a, b in GF(4).
    alpha: (t x, t^5 y, c, d).  Returns the product and alpha."""
    exp = [1]
    for _ in range(14):
        exp.append(exp[-1] * 2 ^ (0b10011 if exp[-1] & 8 else 0))
    log = {e: i for i, e in enumerate(exp)}

    def mul(a, b):
        return exp[(log[a] + log[b]) % 15] if a and b else 0
    F4 = [0, 1, exp[5], exp[10]]
    pi = {a ^ mul(b, 2): a for a in F4 for b in F4}

    def dec(u):
        return u // 24, F4[u // 6 % 4], u // 3 % 2, u % 3

    def enc(x, y, c, d):
        return ((4 * x + F4.index(y)) * 2 + c) * 3 + d

    def times(u, w):
        (x1, y1, c1, d1), (x2, y2, c2, d2) = dec(u), dec(w)
        x4 = mul(mul(x2, x2), mul(x2, x2))
        return enc(x1 ^ x2, y1 ^ y2 ^ pi[mul(x1, x4)], (c1 + c2) % 2, (d1 + d2) % 3)

    def alpha(u):
        x, y, c, d = dec(u)
        return enc(mul(2, x), mul(exp[5], y), c, d)
    return times, alpha


def design_385():
    """Frame of type 24^16 on the group of order 384, holes filled with the schedule on 25 players."""
    times, alpha = group_384()
    starter = []
    for game in S384:
        for _ in range(15):
            starter.append(game)
            game = [[alpha(u) for u in team] for team in game]
    rest = {g: [[[times(u, g) for u in team] for team in game] for game in starter] for g in range(384)}
    return fill(385, rest, [list(range(24 * x, 24 * x + 24)) for x in range(16)], field_design)


def design_545():
    """Seventeen groups of 32 with blocks {(i, a i + b)} over GF(32) = F_2[x]/(x^5 + x^2 + 1); each
    block plays the schedule on 17 players, each group with one more player the schedule on 33."""
    def mul32(a, b):
        r = 0
        for i in range(5):
            if (b >> i) & 1:
                r ^= a << i
        for i in (8, 7, 6, 5):
            if (r >> i) & 1:
                r ^= 0b100101 << (i - 5)
        return r
    s17 = field_design(17)
    rest = {}
    for a in range(32):
        for b in range(32):
            blk = [32 * i + (mul32(a, i) ^ b) for i in range(17)]
            for i, p in enumerate(blk):
                rest.setdefault(p, []).extend([[blk[x] for x in team] for team in game] for game in s17[i])
    return fill(545, rest, [list(range(32 * i, 32 * i + 32)) for i in range(17)], lambda size: design_33())


FOURS_ONLY = (33, 161, 321, 545)   # schedules for teams of four only; all others are also schedules for pairs

CASES = [
    (33, "Q_32 + 1", design_33),
    (161, "16^10", design_161),
    (177, "16^11", lambda: design_16q(11)), (185, "8^23", lambda: design_8q(23)),
    (249, "8^31", lambda: design_8q(31)), (265, "24^11", lambda: design_24q(11)),
    (297, "8^37", lambda: design_8q(37)), (305, "16^19", lambda: design_16q(19)),
    (321, "32^10", design_321),
    (377, "8^47", lambda: design_8q(47)), (385, "24^16", design_385),
    (465, "16^29", lambda: design_16q(29)),
    (473, "8^59", lambda: design_8q(59)), (489, "8^61", lambda: design_8q(61)),
    (497, "16^31", lambda: design_16q(31)), (537, "8^67", lambda: design_8q(67)),
    (545, "32^17", design_545),
    (553, "24^23", lambda: design_24q(23)), (745, "24^31", lambda: design_24q(31)),
    (897, "88^10 16^1", design_897),
    (1705, "184^9 48^1", lambda: design_lemma67(6)), (1745, "184^9 88^1", lambda: design_lemma67(11)),
    (1761, "184^9 104^1", lambda: design_lemma67(13)), (1793, "184^9 136^1", lambda: design_lemma67(17)),
]


def main(argv):
    export = None
    if "--export" in argv:
        export = argv[argv.index("--export") + 1]
        argv = [a for a in argv if a not in ("--export", export)]
        os.makedirs(export, exist_ok=True)
    wanted = {int(a) for a in argv}
    # the check refuses a damaged schedule
    small = field_design(17)
    bad = [[[list(team) for team in game] for game in rd] for rd in small]
    bad[0][0][0][0], bad[0][0][1][0] = bad[0][0][1][0], bad[0][0][0][0]
    assert check_gwhd(small, 17, 4)[0] and check_gwhd(as_pairs(small), 17, 2)[0]
    assert not check_gwhd(bad, 17, 4)[0] and not check_gwhd(as_pairs(bad), 17, 2)[0]
    good = label_conditions(8, labels_8()) and label_conditions(16, labels_16())
    print("conditions on the labels for types 8^q and 16^q:", "ok" if good else "FAIL")
    for q in (9, 17, 25, 49, 89, 137):
        ok = check_gwhd(field_design(q), q, 4)[0] and check_gwhd(as_pairs(field_design(q)), q, 2)[0]
        good = good and ok
        print("field schedule on %d players:" % q, "ok" if ok else "FAIL")
    print("   n     v  type           games  distinct  fours  pairs")
    for v, kind, build in CASES:
        if wanted and v not in wanted:
            continue
        rounds = build()
        ok4, msg4, distinct = check_gwhd(rounds, v, 4)
        if v in FOURS_ONLY:
            ok2, msg2 = True, "not a schedule for pairs, and not claimed as one"
        else:
            ok2, msg2, _ = check_gwhd(as_pairs(rounds), v, 2)
        good = good and ok4 and ok2 and distinct == v * (v - 1) // 8
        print("%4d  %4d  %-12s %7d  %8d  %-5s  %-5s" % (
            (v - 1) // 8, v, kind, v * (v - 1) // 8, distinct, "ok" if ok4 else "FAIL",
            "-" if v in FOURS_ONLY else "ok" if ok2 else "FAIL"))
        if not (ok4 and ok2):
            print("      ", msg4, "|", msg2)
        if export:
            with open(os.path.join(export, "%d.json" % v), "w", encoding="utf-8") as fp:
                json.dump(rounds, fp, separators=(",", ":"))
    print("ALL SCHEDULES PASS" if good else "FAILED")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
