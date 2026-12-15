"""Geometry of the site's metro map (metro_page.py draws it): routes, crossings, interchanges, stations.

Each pattern folder is a line whose route is drawn by hand in metro_lines.json: a start point and legs in the
eight compass directions, so every segment is horizontal, vertical or at 45 degrees, as on a metro map.
Everything else is computed, so new notes never need the map redrawn:
* where two routes cross, the crossing becomes an interchange when a note of one line is tagged with the
  other line's pattern or links to one of its notes (the strongest such note, once per pair of lines);
  otherwise the lines just cross, and no station is put on the crossing;
* every line's stations (its notes, easiest first, as on the pattern page) are spread evenly along its
  route between those fixed points, an interchange's note taking the slot at its crossing.
Coordinates are in map units; metro_page.py scales them.
"""
import math

BADGE = (4.8, 2.7)  # terminus badge width and height
BADGE_GAP = 1.0  # between a route's end and its badge
DIRS = {"E": (1, 0), "W": (-1, 0), "N": (0, -1), "S": (0, 1),
        "NE": (1, -1), "NW": (-1, -1), "SE": (1, 1), "SW": (-1, 1)}
EPS = 1e-9


def route(start, legs):
    """The points of a route: `legs` are [direction, steps]; a diagonal step moves one unit on both axes."""
    points = [tuple(map(float, start))]
    for direction, steps in legs:
        dx, dy = DIRS[direction]
        x, y = points[-1]
        points.append((x + dx * steps, y + dy * steps))
    return points


def segments(points):
    """[(start, end, arc length at start)] of a route."""
    out, s = [], 0.0
    for a, b in zip(points, points[1:]):
        out.append((a, b, s))
        s += math.dist(a, b)
    return out


def length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def point_at(points, s):
    """(x, y) at arc length `s` along the route."""
    for a, b, start in segments(points):
        seg = math.dist(a, b)
        if s <= start + seg + EPS:
            t = 0.0 if seg == 0 else max(0.0, min(1.0, (s - start) / seg))
            return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    return points[-1]


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def intersect(p1, p2, q1, q2):
    """(t, u) where segment p1p2 at t meets q1q2 at u; None when they miss. Collinear overlap raises."""
    r = (p2[0] - p1[0], p2[1] - p1[1])
    d = (q2[0] - q1[0], q2[1] - q1[1])
    den = r[0] * d[1] - r[1] * d[0]
    if abs(den) < EPS:
        if abs(_cross(p1, p2, q1)) < EPS:
            rr = r[0] ** 2 + r[1] ** 2
            t0 = ((q1[0] - p1[0]) * r[0] + (q1[1] - p1[1]) * r[1]) / rr
            t1 = ((q2[0] - p1[0]) * r[0] + (q2[1] - p1[1]) * r[1]) / rr
            if max(min(t0, t1), 0) < min(max(t0, t1), 1) - EPS:
                raise ValueError(f"routes overlap between {p1}-{p2} and {q1}-{q2}")
        return None
    w = (q1[0] - p1[0], q1[1] - p1[1])
    t = (w[0] * d[1] - w[1] * d[0]) / den
    u = (w[0] * r[1] - w[1] * r[0]) / den
    return (t, u) if -EPS <= t <= 1 + EPS and -EPS <= u <= 1 + EPS else None


def crossings(routes):
    """[(point, line a, arc on a, line b, arc on b)] for every pair of lines, sorted by line names then arc."""
    names = sorted(routes)
    out = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for p1, p2, sa in segments(routes[a]):
                for q1, q2, sb in segments(routes[b]):
                    hit = intersect(p1, p2, q1, q2)
                    if hit:
                        t, u = hit
                        point = (p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t)
                        if not any(math.dist(point, c[0]) < EPS and {c[1], c[3]} == {a, b} for c in out):
                            out.append((point, a, sa + math.dist(p1, p2) * t, b, sb + math.dist(q1, q2) * u))
    return out


def choose_interchanges(cross, bridges, order, lengths):
    """{crossing index: (owner line, note)}: the strongest bridging note per crossing, one per pair of lines.

    `bridges[(a, b)]` is [(weight, note)] for notes on line a that relate to line b; `order[line]` lists the
    line's notes easiest first. Among equal weights, the note whose place on its line is nearest the crossing
    wins, so interchanges barely disturb the easiest-first order."""
    ranked = []
    for k, (_, a, sa, b, sb) in enumerate(cross):
        for owner, other, s in ((a, b, sa), (b, a, sb)):
            notes = order[owner]
            for weight, note in bridges.get((owner, other), []):
                drift = abs(notes.index(note) / max(1, len(notes) - 1) - s / lengths[owner])
                ranked.append((-weight, drift, k, owner, note))
    chosen, pairs, used = {}, set(), set()
    for _, _, k, owner, note in sorted(ranked, key=lambda r: r[:4]):
        _, a, _, b, _ = cross[k]
        pair = frozenset((a, b))
        if k in chosen or pair in pairs or note in used:
            continue
        chosen[k] = (owner, note)
        pairs.add(pair)
        used.add(note)
    return chosen


def slot_positions(total, line_length, anchors):
    """Arc positions of `total` evenly spread slots whose anchor slots sit exactly at the given arcs.

    `anchors` is [arc] sorted; returns (positions, anchor slot indexes)."""
    if total == 1:
        return [line_length / 2], []
    index = []
    for s in anchors:
        k = round(s / line_length * (total - 1)) if line_length else 0
        k = max(k, index[-1] + 1 if index else 1)
        index.append(k)
    # Push anchors back from the far end when they ran out of room.
    for j in range(len(index) - 1, -1, -1):
        limit = (index[j + 1] - 1) if j + 1 < len(index) else total - 2
        index[j] = min(index[j], limit)
    fixed = [(0, 0.0)] + list(zip(index, anchors)) + [(total - 1, line_length)]
    pos = [0.0] * total
    for (k0, s0), (k1, s1) in zip(fixed, fixed[1:]):
        for i in range(k0, k1 + 1):
            pos[i] = s0 if k1 == k0 else s0 + (s1 - s0) * (i - k0) / (k1 - k0)
    return pos, index


def place(routes, order, bridges):
    """Stations and crossings of the whole map.

    Returns {"stations": [(line, note, (x, y), interchange other line or None)],
             "crossings": [((x, y), a, b, owner line or None, note or None)], "gaps": {line: smallest spacing}}."""
    cross = crossings(routes)
    chosen = choose_interchanges(cross, bridges, order, {line: length(p) for line, p in routes.items()})
    stations, gaps = [], {}
    for line, points in routes.items():
        anchors = []  # (arc, note or None, other line)
        for k, (_, a, sa, b, sb) in enumerate(cross):
            if line in (a, b):
                owner, note = chosen.get(k, (None, None))
                other = b if line == a else a
                anchors.append((sa if line == a else sb, note if owner == line else None, other))
        anchors.sort(key=lambda x: x[0])
        owned = {note for _, note, _ in anchors if note is not None}
        rest = [n for n in order[line] if n not in owned]
        total = len(rest) + len(anchors)
        pos, index = slot_positions(total, length(points), [a[0] for a in anchors])
        at = {k: anchors[j] for j, k in enumerate(index)}
        queue = iter(rest)
        for i, s in enumerate(pos):
            if i in at:
                _, note, other = at[i]
                if note is not None:
                    stations.append((line, note, point_at(points, s), other))
            else:
                stations.append((line, next(queue), point_at(points, s), None))
        gaps[line] = min((b - a for a, b in zip(pos, pos[1:])), default=math.inf)
    out = [(c[0], c[1], c[3], *chosen.get(k, (None, None))) for k, c in enumerate(cross)]
    return {"stations": stations, "crossings": out, "gaps": gaps}


def clearance(routes, stations, crossing_points):
    """Smallest distance from a station to another line's route, ignoring stations on a crossing."""
    worst = math.inf
    for line, _, (x, y), _ in stations:
        if any(math.dist((x, y), c) < 0.5 for c in crossing_points):
            continue
        for other, points in routes.items():
            if other == line:
                continue
            for a, b, _ in segments(points):
                worst = min(worst, _point_segment((x, y), a, b))
    return worst


def arc_of(points, xy):
    """Arc length along the route of the route point nearest `xy`."""
    best = min(segments(points), key=lambda seg: _point_segment(xy, seg[0], seg[1]))
    a, b, start = best
    d = math.dist(a, b)
    t = 0.0 if d == 0 else ((xy[0] - a[0]) * (b[0] - a[0]) + (xy[1] - a[1]) * (b[1] - a[1])) / d ** 2
    return start + d * max(0.0, min(1.0, t))


def termini(points):
    """Centres of the two terminus badges, just past each end of the route along its last segment."""
    out = []
    for end, prev in ((points[0], points[1]), (points[-1], points[-2])):
        d = math.dist(prev, end) or 1.0
        ux, uy = (end[0] - prev[0]) / d, (end[1] - prev[1]) / d
        reach = BADGE_GAP + (BADGE[0] / 2 if abs(ux) > abs(uy) else BADGE[1] / 2) * (1.0 if ux * uy == 0 else 1.2)
        out.append((end[0] + ux * reach, end[1] + uy * reach))
    return out


def badge_clashes(routes, margin=0.4):
    """[(line, what it hits)] for every terminus badge that overlaps another badge or another line's route."""
    boxes = [(line, c) for line, points in routes.items() for c in termini(points)]
    w, h = BADGE[0] / 2 + margin, BADGE[1] / 2 + margin
    out = []
    for i, (line, (x, y)) in enumerate(boxes):
        for other, (ox, oy) in boxes[i + 1:]:
            if abs(x - ox) < 2 * w and abs(y - oy) < 2 * h:
                out.append((line, f"badge of {other}"))
        for other, points in routes.items():
            if other != line and any(_box_segment((x, y), w, h, a, b) for a, b, _ in segments(points)):
                out.append((line, other))
    return out


def _box_segment(c, w, h, a, b, steps=24):
    """Whether segment ab passes through the box of half-size (w, h) around c (sampled; segments are short)."""
    return any(abs(a[0] + (b[0] - a[0]) * k / steps - c[0]) < w and abs(a[1] + (b[1] - a[1]) * k / steps - c[1]) < h
               for k in range(steps + 1))


def point_segment(p, a, b):
    """Distance from point p to segment ab."""
    return _point_segment(p, a, b)


def _point_segment(p, a, b):
    ab = (b[0] - a[0], b[1] - a[1])
    den = ab[0] ** 2 + ab[1] ** 2
    t = 0.0 if den == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / den))
    return math.dist(p, (a[0] + ab[0] * t, a[1] + ab[1] * t))
