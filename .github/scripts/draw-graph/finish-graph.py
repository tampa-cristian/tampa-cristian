import datetime as dt
import json
import math
import os
import re
import time
import urllib.request
import xml.etree.ElementTree as ET

SOURCE = os.environ["RUNNER_TEMP"] + "/graph/gitblock.svg"
TARGET = "profile/gitblock.svg"
NS = "http://www.w3.org/2000/svg"
API = os.environ["GITHUB_API_URL"]
TOKEN = os.environ["LANGUAGES_TOKEN"].strip()
COLORS = "https://raw.githubusercontent.com/github-linguist/linguist/ebda35ed17a8c60935e25f0a9845507b1417e479/lib/linguist/languages.yml"
ALLOWED = {"svg", "style", "defs", "pattern", "g", "rect", "line", "path", "polygon",
           "text", "title", "animate", "animateTransform"}
LIGHT = {"stone": "#f3f4f6", "front": "#dadde2", "side": "#c6cad1", "ink": "#1f2328", "soft": "#59636e", "month": "#59636e", "cut": "#ffffff", "shade": "#1b2230", "plaque": "#ffffff", "edge": "#c3c9d1"}
DARK = {"stone": "#1a1f28", "front": "#262d38", "side": "#10141b", "ink": "#f0f3f6", "soft": "#9aa3ae", "month": "#9aa3ae", "cut": "#07090d", "shade": "#000000", "plaque": "#1a1f28", "edge": "#465060"}
FONT = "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"

def fetch(url, token=None):
    request = urllib.request.Request(url)
    if token:
        request.add_unredirected_header("Authorization", "Bearer " + token)
    for wait in (5, 20, None):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read().decode()
        except OSError as error:
            if wait is None or getattr(error, "code", 500) < 500:
                raise
        time.sleep(wait)

def languages():
    if not re.fullmatch(r"\w+", TOKEN, re.ASCII):
        raise ValueError
    totals, page = {}, 1
    while repos := json.loads(fetch(f"{API}/user/repos?affiliation=owner&per_page=100&page={page}", TOKEN)):
        for repo in repos:
            if not repo["fork"]:
                for name, size in json.loads(fetch(f"{API}/repos/{repo['full_name']}/languages", TOKEN)).items():
                    totals[name] = totals.get(name, 0) + size
        page += 1
    ranked = sorted(totals.items(), key=lambda item: -item[1])
    every = sum(totals.values())
    top = [item for item in ranked[:6] if item[1] >= every * 0.01]
    rest = every - sum(size for _, size in top)
    colors = dict(re.findall(r'^(\S[^\n]*):\n(?:  [^\n]*\n)*?  color: "(#\w+)"', fetch(COLORS), re.MULTILINE))
    slices = [(name, colors.get(name, "#8b949e"), size) for name, size in top]
    return slices + ([("other", "#8b949e", rest)] if rest else [])

with open(SOURCE, encoding="utf-8") as file:
    source = file.read()
if "<!DOCTYPE" in source or "<!ENTITY" in source:
    raise SystemExit("Unexpected content in the image, nothing was published.")
root = ET.fromstring(source)
for node in root.iter():
    if node.tag.removeprefix(f"{{{NS}}}") not in ALLOWED or any(k.startswith("on") or "href" in k for k in node.attrib):
        raise SystemExit("Unexpected content in the image, nothing was published.")

groups = root.findall(f"{{{NS}}}g")
facts = [node.text or "" for group in groups[-1:] for node in group.iter(f"{{{NS}}}text")] or [""]
total, first = facts[0], re.match(r"\d{4}-\d\d-\d\d", facts[-1])
if len(groups) < 3 or not first or not re.fullmatch(r"\d[\d ]*", total):
    raise SystemExit("The image has a new layout, nothing was published.")
for group in groups:
    root.remove(group)

def add(parent, tag, text=None, **attributes):
    node = ET.SubElement(parent, f"{{{NS}}}{tag}", {k.rstrip("_").replace("_", "-"): str(v) for k, v in attributes.items()})
    node.text = text
    return node

def write(parent, text, x, y, size, name="ink", **more):
    return add(parent, "text", text, x=f"{x:.1f}", y=f"{y:.1f}", font_size=f"{size}px", class_=f"x-{name}", **more)

def appear(node, delay):
    add(node, "animate", attributeName="opacity", values="0;0;1", keyTimes=f"0;{delay / (delay + .6):.2f};1", dur=f"{delay + .6}s")

def css(colors):
    return "".join(f".x-{name}{{fill:{color};stop-color:{color}}}.xs-{name}{{stroke:{color}}}" for name, color in colors.items())

add(root, "style", f"@font-face{{font-family:x;font-weight:400 700;font-display:swap;src:url(data:font/woff2;base64,{FONT})}}text{{font-family:x,-apple-system,BlinkMacSystemFont,Segoe UI,Noto Sans,Helvetica,Arial,sans-serif;font-weight:500}}"
    + css(LIGHT) + "@media (prefers-color-scheme:dark){" + css(DARK) + "}")

defs = root.find(f"{{{NS}}}defs")
def light(name, stops, **line):
    ramp = add(defs, "linearGradient", id=name, **line)
    for offset, color, opacity in stops:
        add(ramp, "stop", offset=offset, stop_color=color, stop_opacity=opacity)
light("x-sheen", ((0, "#fff", .34), (.45, "#fff", .06), (1, "#000", .08)), x1=1, y1=0, x2=0, y2=1)
light("x-stud", ((0, "#fff", .5), (.6, "#fff", .24), (1, "#fff", .1)), x1=1, y1=0, x2=0, y2=1)
light("x-left", ((0, "#fff", .16), (1, "#fff", 0)), x1=0, y1=0, x2=1, y2=0)
light("x-right", ((0, "#000", 0), (1, "#000", .16)), x1=0, y1=0, x2=1, y2=0)
for name, size in (("x-near", 2.2), ("x-far", 10)):
    add(add(defs, "filter", id=name, x="-10%", y="-10%", width="120%", height="130%"), "feGaussianBlur", stdDeviation=size)

for pattern in defs.findall(f"{{{NS}}}pattern"):
    _, level, side = pattern.get("id").split("_")
    for extra in list(pattern)[1:]:
        pattern.remove(extra)
    tall = 32 if side == "top" else 16
    if side == "top":
        add(pattern, "rect", width=32, height=32, fill="url(#x-sheen)")
        studs = add(pattern, "g", opacity=.5 if level == "0" else 1)
        for cx, cy in ((22.5, 7.5), (7.5, 7.5), (22.5, 22.5), (7.5, 22.5)):
            add(studs, "circle", cx=cx + 1.8, cy=cy + 1.8, r=5, fill="#000", opacity=.16)
            add(studs, "path", d=f"M{cx + 3.4} {cy + 3.4}A4.8 4.8 0 0 1 {cx - 3.4} {cy - 3.4}l3.4-3.4L{cx + 6.8} {cy}z", class_=f"cont-right-bg-{level}")
            add(studs, "circle", cx=cx + 3.4, cy=cy - 3.4, r=4.8, class_=f"cont-top-bg-{level}")
            add(studs, "circle", cx=cx + 3.4, cy=cy - 3.4, r=4.8, fill="url(#x-stud)")
        add(pattern, "path", d="M.7 0V31.3H32", fill="none", stroke="#fff", stroke_opacity=.42, stroke_width=1.4)
    else:
        add(pattern, "rect", width=32, height=tall, fill=f"url(#x-{side})")
        add(pattern, "rect", width=32, height=1.1, fill="#fff", opacity=.3)
        add(pattern, "rect", y=tall - 1.3, width=32, height=1.3, fill="#000", opacity=.22)

DY = 20 * math.tan(math.radians(30))
bricks, start = list(groups[0]), dt.date.fromisoformat(first[0])
offset = (start.weekday() + 1) % 7
weeks = math.ceil((len(bricks) + offset) / 7)

def ground(week, day):
    return 158 + (week - day) * 20, 850 - (weeks + 7 - week - day) * DY

def shape(parent, points, **more):
    return add(parent, "polygon", points=" ".join(f"{x:.1f},{y:.1f}" for x, y in points), **more)

slab, thick = add(root, "g"), 17
corners = [ground(-1.05, -1.05), ground(weeks + .05, -1.05), ground(weeks + .05, 8.1), ground(-1.05, 8.1)]
_, right, low, left = corners
drop = lambda point, by=thick: (point[0], point[1] + by)
shape(slab, [drop(left, 14), drop(corners[0], 40), drop(right, 14), drop(low, 24)], class_="x-shade", opacity=.3, filter="url(#x-far)")
shape(slab, [left, low, drop(low), drop(left)], class_="x-front xs-front", stroke_linejoin="round", stroke_width=2)
shape(slab, [low, right, drop(right), drop(low)], class_="x-side xs-side", stroke_linejoin="round", stroke_width=2)
shape(slab, corners, class_="x-stone xs-stone", stroke_linejoin="round", stroke_width=2)
for index in range(len(bricks)):
    date = start + dt.timedelta(index)
    week = (index + offset) / 7
    if date.day == 1 and week < weeks - 2:
        x, y = ground(week - .4, 7.74)
        for move, name in ((1.1, "cut"), (0, "month")):
            write(slab, date.strftime("%b").upper(), 0, 0, 20, name, letter_spacing=1.6, font_weight=600, transform=f"matrix(.866 .5 -.866 .5 {x:.1f} {y + move:.1f})")

days = []
for index, brick in enumerate(bricks):
    week, day = divmod(index + offset, 7)
    x, y = map(float, re.findall(r"-?[\d.]+", brick.get("transform")))
    days.append((ground(week, day)[1] - y, x + 18, y, brick))
shape(add(defs, "clipPath", id="x-slab"), corners)
tiles, cast, tower = add(root, "g"), add(root, "g", clip_path="url(#x-slab)"), add(root, "g")
shadows = add(cast, "g", class_="x-shade", opacity=.34, filter="url(#x-near)")
solid = []
for height, x, y, brick in days:
    if height < 3.1:
        tiles.append(brick)
        continue
    tower.append(brick)
    solid.append((x - 16, y - 12, x + 16, y + height + 8))
    base, far = y + height, min(6 + height * .55, 60)
    shape(shadows, [(x - 18, base), (x, base - 10.4), (x + far, base - 10.4 + far * .2), (x + 18 + far, base + far * .2), (x + far, base + 10.4 + far * .2), (x, base + 10.4)])
appear(cast, 2.2)

notes = add(root, "g")
_, x, y, _ = days[-1]
width, bottom = 206, y - 54
left = min(x - width / 2, 1250 - width)
while any(left < b[2] + 4 and b[0] < left + width + 4 and bottom - 46 < b[3] + 6 and b[1] < bottom + 6 for b in solid):
    bottom -= 6
plaque = add(notes, "g")
add(plaque, "path", d=f"M{x:.1f} {y - 46:.1f}V{bottom:.1f}", class_="xs-edge", stroke_width=2)
add(plaque, "rect", x=f"{left:.1f}", y=f"{bottom - 46:.1f}", width=width, height=46, rx=10, class_="x-plaque xs-edge", stroke_width=2)
write(plaque, "you are here", left + width / 2, bottom - 14, 27, text_anchor="middle")
appear(plaque, 3)
pin = add(notes, "g")
drawn = add(pin, "g", transform=f"translate({x:.1f} {y:.1f})")
add(drawn, "path", d="M0 0C-2-11-14-17-14-30A14 14 0 1 1 14-30C14-17 2-11 0 0Z", class_="x-ink")
add(drawn, "circle", cy=-30, r=5.4, class_="x-plaque")
add(pin, "animateTransform", attributeName="transform", type="translate", values="0 -46;0 -46;0 0", keyTimes="0;.72;1", calcMode="spline", keySplines="0 0 1 1;.16 1 .3 1", dur="3.6s")
appear(pin, 2.5)

top = min([90, bottom - 60] + [box[1] - 14 for box in solid])
write(root, total, 1250, top + 78, 96, text_anchor="end", font_weight=650, letter_spacing=-3)
write(root, "contributions, brick by brick", 1250, top + 122, 29, "soft", text_anchor="end")
y = top + 187
write(root, "quiet", 873, y, 26, "soft")
write(root, "busy", 1250, y, 26, "soft", text_anchor="end")
for level in range(5):
    height = 4 + level * 6
    brick = add(root, "g", transform=f"translate({951.5 + level * 47} {y - 3 - height})")
    for side, move, tall in (("top", "skewY(-30) skewX(40.89)", 32), ("left", "skewY(30)", height / .65), ("right", "translate(18 10.39) skewY(-30)", height / .65)):
        add(brick, "rect", width=32, height=f"{tall:.1f}", transform=f"{move} scale(.56 .65)", fill=f"url(#pattern_{level}_{side})")

try:
    slices = languages()
except Exception as error:
    slices = []
    reason = getattr(error, "code", type(error).__name__)
    print(f"::warning::Donut skipped, the languages or their colors could not be read ({reason}). Check GRAPH_LANGUAGES_TOKEN and COLORS.")
every = sum(size for *_, size in slices)
if every:
    drawn = [max(size / every, .025) for *_, size in slices]
    donut = add(root, "g", transform="translate(156 748)")
    radius, width, gap = 100, 34, 5 if len(slices) > 1 else 0
    around, turned = 2 * math.pi * radius, 0
    longest, size, column = max(len(name) for name, *_ in slices), 28, 999
    while size > 17 and column > 142 + (748 - len(slices) * size * .67 - 174) / DY * 20 - 324 - 156:
        size -= 1
        column = 180 + size * (.57 * longest + 2.9)
    for row, ((name, color, amount), share) in enumerate(zip(slices, drawn)):
        share /= sum(drawn)
        add(donut, "circle", r=radius, fill="none", stroke=color, stroke_width=width,
            stroke_dasharray=f"{share * around - gap:.2f} {around:.2f}", transform=f"rotate({turned * 360 - 90:.2f})")
        y = (row - (len(slices) - 1) / 2) * size * 1.4
        add(donut, "circle", cx=156, cy=f"{y:.1f}", r=f"{size * .31:.1f}", fill=color)
        write(donut, name, 180, y + size * .34, size)
        percent = amount / every * 100
        write(donut, f"{percent:.0f}%" if percent >= 1 else "<1%", column, y + size * .34, size, "soft", text_anchor="end")
        turned += share

root.set("viewBox", f"-46 {top:.0f} 1312 {914 - top:.0f}")
root.set("width", "1312")
root.set("height", f"{914 - top:.0f}")
ET.register_namespace("", NS)
os.makedirs(os.path.dirname(TARGET), exist_ok=True)
ET.ElementTree(root).write(TARGET, encoding="utf-8")
