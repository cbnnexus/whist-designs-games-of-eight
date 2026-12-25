# Whist designs with games of eight and one resting player: thirty-six open cases

Christopher Nelson · Multitude Observatory - Multipass AI LLC · [ORCID](https://orcid.org/0009-0008-1359-2574)

A (t,8) generalized whist design on v = 8n + 1 players, written (t,8) GWhD(v), is a schedule of v rounds. In each round one player rests and the other 8n play in n games of eight, each game split into teams of t. Every player rests once. Every two players are on the same team exactly t - 1 times and in the same game on different teams exactly 8 - t times. For teams of four that is 3 and 4, and for pairs it is 1 and 6.

[R. J. R. Abel, N. J. Finizio, M. Greig and L. B. Morales, Designs, Codes and Cryptography 51 (2009), 79-97](https://doi.org/10.1007/s10623-008-9245-z), Theorem 6.8 with Tables 3 to 5, leave the existence of a (2,8) GWhD(8n+1) open for twelve values of n and of a (4,8) GWhD(8n+1) open for twenty-four. This repository gives schedules for all twelve and for all twenty-four. Twenty of the twenty-four schedules are both designs at once: every game is two teams of four, each team of four is two pairs, and the counts hold for the fours and for the pairs. The schedules on 33, 161, 321 and 545 players are for teams of four only; for pairs those four orders were not open.

So every case that the 2009 paper leaves open for v = 8n + 1 has a schedule here. If its two lists are complete, as the paper states, a (2,8) GWhD(v) and a (4,8) GWhD(v) exist for every v ≡ 1 (mod 8) with v ≥ 9. That conclusion rests on the theorems of the 2009 paper and of the earlier papers it cites, which this repository does not check again.

The orders v = 385 and v = 553 are also the two orders that [R. J. R. Abel, Australasian Journal of Combinatorics 67 (2017), 25-45](https://ajc.maths.uq.edu.au/pdf/67/ajc_v67_p025.pdf) records as unresolved for near-resolvable 2-(v,8,7) designs; forgetting the teams, the schedules on 385 and on 553 players are such designs.

The lists are the ones printed in 2009. We know of no later work that settles any of these cases, and we make no claim of priority.

## Reproduction

Run `python -I -S verify.py` with Python 3.9 or later. It uses only the standard library and takes about a minute. It builds every schedule from the data below and checks, for each one, that every round is a partition of all players but one into games of the right shape, that every player rests exactly once, and that all v(v-1)/2 pairs of players have the exact counts, once with teams of four and, except for v = 33, 161, 321 and 545, once with pairs. `python -I -S verify.py --export DIR` also writes each schedule to `DIR/<v>.json` as rounds, games, two teams of four players; the pairs of a team `[a, b, c, d]` are `[a, b]` and `[c, d]`.

| n | v | pairs: open in 2009 | fours: open in 2009 | games | construction |
|---:|---:|:---:|:---:|---:|---|
|4|33| |yes, fours only|132|Q_32 and a fixed player|
|20|161| |yes, fours only|3,220|Type 16^10 on a group of order 160|
|22|177|yes|yes|3,894|Theorem 2, q = 11|
|23|185| |yes|4,255|Theorem 1, q = 23|
|31|249|yes|yes|7,719|Theorem 1, q = 31|
|33|265| |yes|8,745|Type 24^11|
|37|297| |yes|10,989|Theorem 1, q = 37|
|38|305|yes|yes|11,590|Theorem 2, q = 19|
|40|321| |yes, fours only|12,840|Type 32^10|
|47|377|yes|yes|17,719|Theorem 1, q = 47|
|48|385|yes|yes|18,480|Type 24^16 on a group of order 384|
|58|465|yes|yes|26,970|Theorem 2, q = 29|
|59|473|yes|yes|27,907|Theorem 1, q = 59|
|61|489|yes|yes|29,829|Theorem 1, q = 61|
|62|497|yes|yes|30,814|Theorem 2, q = 31|
|67|537|yes|yes|35,979|Theorem 1, q = 67|
|68|545| |yes, fours only|37,060|Type 32^17|
|69|553|yes|yes|38,157|Type 24^23|
|93|745| |yes|69,285|Type 24^31|
|112|897|yes|yes|100,464|Ten groups of 88 and one of 16|
|213|1705| |yes|363,165|Nine groups of 184 and one of 48|
|218|1745| |yes|380,410|Nine groups of 184 and one of 88|
|220|1761| |yes|387,420|Nine groups of 184 and one of 104|
|224|1793| |yes|401,632|Nine groups of 184 and one of 136|

In every schedule all games are different as sets of eight players. "Fours only" marks a schedule that is a (4,8) GWhD(v) and not a (2,8) GWhD(v). Every case of the two 2009 lists is in the table.

## Frames

Take h labels and a field F of odd order q. The points are (a, y) with a a label and y in F, and the hole of a point is y. A partial round missing the hole y is a set of games that partition the points outside that hole. A frame of type h^q is a set of h partial rounds for each hole such that two points in different holes are in the same game 7 times, in the same team of four 3 times and in the same pair once, and two points of one hole are never in a game.

Add one player, called infinity. For each hole take a schedule on its h points and infinity. In the round where (a, y) rests, play a partial round missing the hole y together with the round of that hole's schedule in which (a, y) rests. In the round where infinity rests, every hole plays the round of its schedule in which infinity rests. This is a schedule on hq + 1 players with all the counts.

For h + 1 = 9, 17, 25 (and 49, 89, 137 below) the small schedule is the usual one on a field of order 8n + 1 with primitive element x: the games x^i · [[1, x^4n, x^2n, x^6n], [x^n, x^5n, x^3n, x^7n]] for 0 ≤ i < n and their translates. `verify.py` checks each of the six.

## Lifting blocks of labels

Let q be an odd prime power with q ≥ 9, let T contain one of y and -y for each nonzero y in F, and let d1, d2, d3, d4 be four different elements of T.

**A block of eight.** Eight different labels in teams Q and R with pairs {q1, q2}, {q3, q4}, {r1, r2}, {r3, r4} get the coefficients d1, -d1, d2, -d2, d3, -d3, d4, -d4 in this order. For each nonzero x the game consists of the points (a, c_a x), in the same teams and pairs as the labels. The eight coefficients are different, so for two labels a, b of the block and a nonzero difference there is exactly one x with (c_a - c_b) x equal to it. After translation by all of F, two points in different holes whose labels are different labels of the block are in exactly one of these games, and two points with the same label in none.

**A block of four.** Four labels a, b, c, e are each used twice, with coefficients ±d1, ±d2, ±d3, ±d4, in one game for each s in T. There are three arrangements.

- A1: teams [(a, d1 s), (a, -d1 s), (b, d2 s), (b, -d2 s)] and [(c, d3 s), (c, -d3 s), (e, d4 s), (e, -d4 s)]. A pair is one label with both signs.
- A2: teams [(a, d1 s), (b, d2 s), (a, -d1 s), (b, -d2 s)] and [(c, d3 s), (e, d4 s), (c, -d3 s), (e, -d4 s)]. The teams are those of A1, and a pair is two labels with one sign.
- B: teams [(a, d1 s), (b, d2 s), (c, d3 s), (e, d4 s)] and the same with all signs changed. A team is one sign.

After translation by all of F, two points in different holes with the same label of the block are in exactly one game, whose translation is their midpoint: the differences ±2 d_i s run through the nonzero elements once as s runs through T. Two points in different holes with different labels u, w of the block are in exactly two games: the differences ±(d_u - d_w) s cover the nonzero elements once, and so do ±(d_u + d_w) s, and neither d_u - d_w nor d_u + d_w is zero. Splitting these by team and pair gives the following counts of (games, teams of four, pairs).

| arrangement | same label | labels {a, b} or {c, e} | any other two labels of the block |
|---|:---:|:---:|:---:|
| A1 | 1, 1, 1 | 2, 2, 0 | 2, 0, 0 |
| A2 | 1, 1, 0 | 2, 2, 1 | 2, 0, 0 |
| B | 1, 0, 0 | 2, 1, 1 | 2, 1, 0 |

**Conditions on the labels.** Call a class a partition of the h labels into blocks of eight and of four. Lifting every block of a class gives a partial round missing the hole 0, since each label then occurs with every nonzero field element once, and its translates miss the other holes. No game has two points in one hole, because the coefficients in a game are all different. So h classes give a frame of type h^q, for every odd prime power q ≥ 9, as soon as

1. every label is in 7 blocks of four, of which 3 have arrangement A1 or A2 and 1 has A1;
2. for every two labels, (blocks of eight containing both) + 2 (blocks of four containing both) = 7;
3. for every two labels, (eights with both in one team) + 2 (A1 and A2 fours having the two as {a, b} or {c, e}) + (B fours containing both) = 3;
4. for every two labels, (eights having the two as a pair) + (A2 and B fours having the two as {a, b} or {c, e}) = 1.

`verify.py` checks the four conditions for the two sets of classes below (`label_conditions`).

## Theorem 1: type 8^q, hence v = 8q + 1, for every odd prime power q ≥ 9

The labels are the bit vectors 0, ..., 7 of length three, with u·a the parity of the common bits and a + b the sum without carry. All pairs of a block are {a, a + w} for one difference w.

- One class is the single block of eight, with teams by the value of 7·a and w = 3.
- For each u = 1, ..., 7 one class has the two blocks of four {a : u·a = 0} and {a : u·a = 1}, with

| u | 1 | 2 | 4 | 3 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| arrangement | A1 | A2 | A2 | B | B | B | B |
| w | 2 | 4 | 1 | 7 | 2 | 6 | 5 |

Each w has u·w = 0, and 7·3 = 0, so the pairs stay inside the blocks and teams. Condition 1 is plain. Two labels with difference δ are together in the eight and in the fours of the three u with u·δ = 0, which is condition 2. For condition 3, the three terms are, for δ = 1, ..., 7: 0+2+1, 0+2+1, 1+0+2, 0+2+1, 1+0+2, 1+0+2, 0+0+3. For condition 4, the eight and the A2 and B classes use the differences 3, 4, 1, 7, 2, 6, 5, each nonzero δ once.

## Theorem 2: type 16^q, hence v = 16q + 1, for every odd prime power q ≥ 9

The labels are the bit vectors 0, ..., 15 of length four.

Seven classes consist of blocks of four, the four cosets of a subgroup {0, x, y, x + y}:

| subgroup less 0 | 1, 2, 3 | 4, 8, 12 | 5, 10, 15 | 6, 11, 13 | 7, 9, 14 | 1, 4, 5 | 2, 8, 10 |
|---|---|---|---|---|---|---|---|
| arrangement | A1 | A2 | A2 | B | B | B | B |
| w | 1 | 4 | 5 | 6 | 7 | 1 | 8 |

Nine classes consist of blocks of eight, the two cosets of {a : u·a = 0}. The teams are the cosets of a subgroup U inside it, and the pairs have difference w in U:

| u | 3 | 6 | 7 | 9 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|
| U less 0 | 3, 8, 11 | 6, 9, 15 | 3, 8, 11 | 2, 13, 15 | 7, 9, 14 | 3, 12, 15 | 2, 12, 14 | 7, 10, 13 | 6, 10, 12 |
| w | 11 | 9 | 3 | 2 | 14 | 15 | 12 | 13 | 10 |

The first five subgroups of order four partition the nonzero labels, and the last two meet only in 0. The nine values of u are those for which {a : u·a = 0} contains neither of the last two subgroups. A nonzero δ in one of the last two subgroups is in two of the seven subgroups and in three of the nine sets {a : u·a = 0}; any other δ is in one subgroup and in five of the sets. Both give 7, which is condition 2. The fifteen differences w of the nine classes of eights and of the six classes with arrangement A2 or B are all different, which is condition 4. Conditions 1 and 3 are checked by `label_conditions`.

## Type 24^q for q = 11, 23, 31

Here the labels are (b, c) with b modulo 8 and c modulo 3, written 8c + b, and the points are (label, x) with x modulo a prime q. Let z be a primitive root modulo q and let f map (b, c, x) to (3b, c, zx). For each of q = 11, 23, 31, `verify.py` lists z and four games (`T3`). Two of them are mapped to themselves by f^((q-1)/2), which is (b, c, x) → (3b, c, -x), and are developed by f^k for 0 ≤ k < (q-1)/2. The other two are developed by f^k for 0 ≤ k < q-1. The 3(q-1) games together are a partial round missing the hole x = 0, and its 24q translates under the group of labels and the field are the frame. The holes are filled with the schedule on 25 players.

The four games were found by a computer search. For these three q the frame is established only by the exhaustive count in `verify.py`; no statement for general q is made.

## v = 897

Take the points (g, x) with g = 0, ..., 9 and x modulo 11, and two more points P0, P1. The blocks are {(g, ag + b) : g} for a, b modulo 11, with Pa added when a is 0 or 1. Two points in different groups are in exactly one block, where the groups are the ten sets of constant g and {P0, P1}. Replace each point by eight. On every block put a frame whose holes are the points of the block: of type 8^11 from Theorem 1, or of type 8^10. The frame of type 8^10 comes from the affine plane of order 9 with the origin removed: the ten lines through the origin are the holes, each of the other 80 lines plays the schedule on nine players, and the round of a line in which a point rests belongs to the partial rounds of that point. Collecting, for each new point, its partial rounds from all blocks gives partial rounds missing its whole group. The groups of 88 and of 16, each with infinity, are filled with the field schedules on 89 and on 17 players.

## v = 1705, 1745, 1761, 1793

This is the usual construction from a transversal design with one short group (compare Lemma 6.7 of the 2009 paper). It needs a design on 185 players; that order was open and is supplied by Theorem 1 with q = 23. Take points (g, x) with g = 0, ..., 8 and x modulo 23 and further points P0, ..., P(r-1), with r = 6, 11, 13, 17. The blocks are {(g, ag + b) : g} for a, b modulo 23, with Pa added when a < r. Replace each point by eight. On every block of 9 or 10 points put blocks of nine that meet each of its 9 or 10 groups of eight at most once and cover every two points in different groups once: the projective plane of order 8 less a point, or the affine plane of order 9 less a point. Every block of nine plays the schedule on nine players. Each group of 184 with infinity plays the schedule on 185 players, and the last group of 8r with infinity plays a schedule on 49, 89, 105 or 137 players (a field schedule, or Theorem 1 with q = 13 for 105). In the round where a player rests, every block and group containing that player plays its round in which that player rests.

## Groups that are not abelian: v = 33, 385, 161, 321, 545

In the schedules above a round is a translate of one partial round by an abelian group. For the orders below that cannot work as simply. If a group element d of order two lies outside the hole, a team containing u and du gives the quotient d in both orders, so the number of teams whose players differ by d, counted in order, is even, while 3 is needed. Hence every element of order two must lie in a hole, or be dealt with by an extra round. The four groups used here have very few elements of order two. Products are written in the given order, a round is a set of games multiplied on the right by a group element g, and the games are listed in `verify.py` (`S33`, `S384`, `S160`, `S36`). They were found by a computer search, and each schedule is established by the exhaustive count in `verify.py`.

**v = 33, teams of four.** Let Q be the generalized quaternion group of order 32, generated by x and y with x^16 = 1, y^2 = x^8 and y x = x^-1 y; the element x^k y^e has the label 16e + k, and x^8 is the only element of order two. Add one player, infinity. The four games of `S33` contain infinity and every element of Q except the identity. In the round of g the four games are multiplied by g on the right, with infinity fixed, and g rests. In the last round infinity rests: with V = {1, x^4, x^8, x^12} and W the union of V and Vy, a quaternion group of order 8, the games are the cosets W x^r for r = 0, 1, 2, 3, with teams V x^r and V y x^r. Two players u, w of Q are partners in that round exactly when u w^-1 is in V and opponents exactly when it is in W but not in V; the 32 other rounds supply everything else.

**v = 385, teams of four and pairs.** Let GF(16) = F_2[t]/(t^4 + t + 1), which contains GF(4) = {0, 1, t^5, t^10}, and let π(a + bt) = a for a, b in GF(4). The group consists of (x, y, c, d) with x in GF(16), y in GF(4), c modulo 2 and d modulo 3, with the product

(x1, y1, c1, d1)(x2, y2, c2, d2) = (x1 + x2, y1 + y2 + π(x1 x2^4), c1 + c2, d1 + d2).

It has order 384 and is not abelian. The square of (x, y, 0, 0) is (0, x^5, 0, 0), and x^5 is a nonzero element of GF(4) when x is not 0, so its seven elements of order two all lie in the subgroup H of the 24 elements with x = 0. The holes are the sixteen cosets Hg, the sets of constant x. The map α(x, y, c, d) = (tx, t^5 y, c, d) is an automorphism of order 15. The three games of `S384` and their images under α, α^2, ..., α^14 are 45 games that contain every element outside H exactly once. Multiplying them by g on the right gives a partial round missing the hole Hg, and these 384 partial rounds are a frame of type 24^16 in which fours and pairs have the counts 3 and 1. The holes are filled with the schedule on 25 players.

**v = 161, teams of four.** The group consists of (i, j, y) with i modulo 8, j modulo 4 and y modulo 5, labelled 5(4i + j) + y, with the product

(i1, j1, y1)(i2, j2, y2) = (i1 + 3^j1 i2, j1 + j2, y1 + y2).

It has order 160 and is not abelian. Its three elements of order two, (4, 0, 0), (0, 2, 0) and (4, 2, 0), lie in the subgroup H of the 16 elements with j even and y = 0, which is normal. The holes are the ten cosets Hg, the sets with a fixed parity of j and a fixed y. The map φ(i, j, y) = (3i + s_j, 2i + j, 2y) with (s_0, s_1, s_2, s_3) = (0, 1, 4, 5) is an automorphism of order 4 that maps H to itself and moves every element outside H. The first game of `S160` is mapped to itself by φ^2, teams included. This game and its image under φ, together with the other four games of `S160` and their images under φ, φ^2 and φ^3, are 18 games that contain every element outside H exactly once. Multiplying them by g on the right gives a partial round missing the hole Hg, and these 160 partial rounds are a frame of type 16^10 for teams of four: two points in different cosets are in one team 3 times and in opposite teams 4 times, and two points of one coset never meet. The holes are filled with the schedule on 17 players.

**A frame of type 4^9 for teams of four.** Take the pairs (x, y) with x modulo 9 and y modulo 4, labelled 4x + y, with the product (x1, y1)(x2, y2) = (x1 + (-1)^y1 x2, y1 + y2). This group of order 36 has one element of order two, (0, 2), which lies in the subgroup H = {(0, y)}. The four games of `S36` contain every element outside H once, and multiplying them by g on the right gives a partial round missing the coset Hg = {(x, y), (-x, y+1), (x, y+2), (-x, y+3)}. The 36 partial rounds are a frame of type 4^9: two points in different cosets are in one team 3 times and in opposite teams 4 times, and two points of one coset never meet.

**v = 321, teams of four.** The affine plane of order 9 with the origin removed has ten groups of 8 points, the lines through the origin, and 80 blocks of nine, the other lines. Replace each point by four. On every block put the frame of type 4^9 with its nine holes on the nine points of the block. Collecting, for each new point, its partial rounds from the nine blocks through it gives a frame of type 32^10. Each group of 32 with infinity plays the schedule on 33 players.

**v = 545, teams of four.** Take the points (i, y) with i = 0, ..., 16 and y in GF(32) = F_2[x]/(x^5 + x^2 + 1), where i is also read as the field element with that binary expansion. The blocks {(i, a i + b) : i} for a, b in GF(32) meet every group of constant i once, and two points in different groups are in exactly one block. Every block plays the schedule on 17 players, and the round of a block in which a point rests belongs to that point. This is a frame of type 32^17. Each group of 32 with infinity plays the schedule on 33 players.

## Scope

These are finite existence certificates, together with two constructions (Theorems 1 and 2) proved above for every odd prime power q ≥ 9. The verification is an exhaustive Python count, with no formal proof in a proof assistant. Nothing is claimed for q outside 11, 23, 31 in the construction of type 24^q, and the schedules from groups that are not abelian are single examples, not families.

**Project credit** - [Christopher Nelson](https://orcid.org/0009-0008-1359-2574), Multitude Observatory - Multipass AI LLC. The constructions, code, documentation and computational checks were produced by AI sessions using Gemini and Claude. The constructions were found by Gemini sessions; Claude sessions rebuilt every schedule with their own programs and checked each with a checker written from the definition, and the schedules written by `verify.py` also pass a second, separately written checker. This repository is a public collection of certificates without external peer review.
