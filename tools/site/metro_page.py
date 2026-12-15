"""The site's Metro map page: every pattern a line, every problem a station (data from metro_data.py).

build_site.py writes it into site_src/ as metro.md; it is never committed. The map is one inline SVG, so it
works without JavaScript (every station is a link to its note); tools/site/assets/javascripts/metro.js adds
panning, zooming, a hover card, line focus and search. Stations are drawn after all the lines, and each
line over the ones before it with a casing in the page colour, so crossings read as one line passing over
another.
"""
import html
import json
import math

import metro_data
import metro_layout

PAGE = "metro.md"
SCALE = 10  # pixels per map unit
PAD = 8  # map units around the routes
CORNER = 2.2  # map units: radius of a route's bends
BADGE = metro_layout.BADGE
CARTOUCHE = (30, 16)  # map units: the title box's width and height


def light(color):
    """Whether dark text reads better than white on `color`."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return 0.299 * r + 0.587 * g + 0.114 * b > 165


def unit(a, b):
    d = math.dist(a, b) or 1.0
    return (b[0] - a[0]) / d, (b[1] - a[1]) / d


def path_d(points, at):
    """SVG path data for a route with rounded bends."""
    pts = [at(p) for p in points]
    out = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        k = min(CORNER * SCALE, math.dist(a, b) / 2, math.dist(b, c) / 2)
        u, v = unit(b, a), unit(b, c)
        out.append(f"L{b[0] + u[0] * k:.1f} {b[1] + u[1] * k:.1f}"
                   f"Q{b[0]:.1f} {b[1]:.1f} {b[0] + v[0] * k:.1f} {b[1] + v[1] * k:.1f}")
    out.append(f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}")
    return "".join(out)


def normal_at(points, xy):
    """The side a station's label goes on: below a horizontal track, right of a vertical one."""
    best = min(zip(points, points[1:]), key=lambda s: metro_layout.point_segment(xy, *s))
    dx, dy = unit(*best)
    nx, ny = -dy, dx
    return (nx, ny) if nx + ny > 0 or (nx + ny == 0 and ny > 0) else (-nx, -ny)


def badge(x, y, line):
    w, h = BADGE[0] * SCALE, BADGE[1] * SCALE
    ink = "#1d1d1b" if light(line["color"]) else "#fff"
    return (f'<g class="mm-badge" data-line="{line["code"]}"><rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" '
            f'width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" fill="{line["color"]}"/>'
            f'<text x="{x:.1f}" y="{y:.1f}" fill="{ink}">{line["code"]}</text></g>')


def title_box(model, at):
    """The map's title and key, like the box in a corner of a printed metro map."""
    x, y = at(model["cartouche"])
    w, h = CARTOUCHE[0] * SCALE, CARTOUCHE[1] * SCALE
    solved = sum(st["solved"] for st in model["stations"])
    key = [("mm-key", 3.6, "to solve"), ("mm-key mm-st--solved", 3.6, "solved"), ("mm-key mm-st--x", 6.2, "interchange")]
    out = [f'<g class="mm-title"><rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="8"/>',
           f'<text class="mm-title__name" x="{x + 16:.0f}" y="{y + 38:.0f}">Pattern Metro</text>',
           f'<text class="mm-title__sub" x="{x + 16:.0f}" y="{y + 66:.0f}">{len(model["stations"])} problems on '
           f'{len(model["lines"])} lines · {solved} solved</text>']
    for k, (cls, r, label) in enumerate(key):
        cx, cy = x + 24 + k * 92, y + h - 34
        out.append(f'<g class="{cls}" style="--c:#7A8B99"><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}"/></g>'
                   f'<text class="mm-title__key" x="{cx + 12:.0f}" y="{cy + 5:.0f}">{label}</text>')
    return "".join(out) + "</g>"


def svg(model):
    xs = [p[0] for line in model["lines"] for p in line["points"]]
    ys = [p[1] for line in model["lines"] for p in line["points"]]
    x0, y0 = min(xs) - PAD, min(ys) - PAD
    width, height = (max(xs) - x0 + PAD) * SCALE, (max(ys) - y0 + PAD) * SCALE

    def at(p):
        return (p[0] - x0) * SCALE, (p[1] - y0) * SCALE

    out = [f'<svg class="nb-metro__map" viewBox="0 0 {width:.0f} {height:.0f}" role="img" '
           f'aria-label="Metro map of {len(model["stations"])} problems on {len(model["lines"])} pattern lines">']
    out.append('<g class="mm-lines">')
    for line in model["lines"]:
        d = path_d(line["points"], at)
        out.append(f'<g class="mm-line" data-line="{line["code"]}" style="--c:{line["color"]}">'
                   f'<path class="mm-casing" d="{d}"/><path class="mm-track" d="{d}"/></g>')
    out.append('</g><g class="mm-badges">')
    for line in model["lines"]:
        for centre in metro_layout.termini(line["points"]):
            out.append(badge(*at(centre), line))
    out.append("</g>" + title_box(model, at) + '<g class="mm-stations">')
    points = {line["code"]: line["points"] for line in model["lines"]}
    color = {line["code"]: line["color"] for line in model["lines"]}
    for st in model["stations"]:
        x, y = at(st["xy"])
        # Below a horizontal track, right of a vertical one; at an interchange, between the two lines.
        nx, ny = (0.75, 0.75) if st["via"] else normal_at(points[st["line"]], st["xy"])
        anchor = "start" if nx > 0.5 else "middle"
        reach = 9 if st["via"] else 8
        lx, ly = x + nx * reach, y + ny * reach + (3 if anchor == "start" and not st["via"] else 6 if st["via"] else 0)
        cls = "mm-st" + (" mm-st--solved" if st["solved"] else "") + (" mm-st--x" if st["via"] else "")
        status = "solved" if st["solved"] else "to solve"
        via = f" data-via=\"{st['via']}\"" if st["via"] else ""
        label = html.escape(f"{st['number']}. {st['title']} ({st['difficulty']}, {status})", quote=True)
        # xlink:href, not href: the theme rewrites every a[href] for instant navigation, and an SVG link's
        # href cannot be set, which breaks the theme's script on this page.
        out.append(f'<a class="{cls}" xlink:href="../{st["href"]}" style="--c:{color[st["line"]]}" '
                   f'data-line="{st["line"]}" data-n="{st["number"]}" data-t="{html.escape(st["title"], quote=True)}" '
                   f'data-d="{st["difficulty"]}"{via} aria-label="{label}">'
                   f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6.2 if st["via"] else 3.6}"/>'
                   f'<text class="mm-num" x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}">{st["number"]}</text></a>')
    out.append("</g></svg>")
    return "".join(out)


def legend(model):
    keys = []
    for line in model["lines"]:
        share = round(100 * line["solved"] / line["total"]) if line["total"] else 0
        ink = "#1d1d1b" if light(line["color"]) else "#fff"
        keys.append(f'<button type="button" class="nb-metro__key" data-line="{line["code"]}" '
                    f'style="--c:{line["color"]};--ink:{ink};--share:{share}%" aria-pressed="false">'
                    f'<b>{line["code"]}</b><span>{html.escape(line["name"])}</span>'
                    f'<i>{line["solved"]}/{line["total"]}</i></button>')
    return '<div class="nb-metro__legend">' + "".join(keys) + "</div>"


def render(model):
    lines = {line["code"]: {"name": line["name"], "folder": line["folder"], "color": line["color"]}
             for line in model["lines"]}
    solved = sum(st["solved"] for st in model["stations"])
    interchanges = sum(1 for st in model["stations"] if st["via"])
    data = html.escape(json.dumps(lines, separators=(",", ":")), quote=True)
    return "\n".join([
        "---", "hide:", "  - navigation", "  - toc", "---", "", "# Metro map", "",
        f"Every pattern is a line and every problem a station: {len(model['stations'])} stations on "
        f"{len(model['lines'])} lines, easiest first from the terminus marked with the line's code. The "
        f"{interchanges} interchanges are problems that belong to both lines that meet there. Lit stations are "
        f"the {solved} you have solved. Drag to move, scroll or pinch to zoom (station numbers appear up close), "
        "and pick a line below to follow it.", "",
        f'<div class="nb-metro" data-lines="{data}">'
        '<div class="nb-metro__bar"><input type="search" class="nb-metro__find" '
        'placeholder="Find a problem: number or title" aria-label="Find a problem on the map">'
        '<span class="nb-metro__count"></span>'
        '<button type="button" data-zoom="in" aria-label="Zoom in">+</button>'
        '<button type="button" data-zoom="out" aria-label="Zoom out">&minus;</button>'
        '<button type="button" data-zoom="reset">Whole map</button></div>'
        f'<div class="nb-metro__frame">{svg(model)}</div><div class="nb-metro__card" hidden></div></div>', "",
        legend(model), ""])


def write(out):
    """Write the page into the staged site directory `out`."""
    from notebook.model import load_notes, taxonomy
    notes, _ = load_notes()
    path = out / PAGE
    path.write_text(render(metro_data.build(notes, taxonomy())), encoding="utf-8", newline="\n")
    return path
