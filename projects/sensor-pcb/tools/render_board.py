"""Usage: python3 render_board.py <PCB json> <out dir>

Render the sensor PCB from its EasyEDA JSON: bare top, bottom, and an angled assembled view."""
import json, re, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
d = json.load(open(SRC))
U = 0.254  # EasyEDA unit -> mm
X0, Y0, X1, Y1 = 3760.158, 3049.099, 3957.008, 3147.524
W, H = (X1 - X0) * U, (Y1 - Y0) * U  # 50 x 25 mm
R = 2.0

MASK = (24, 96, 56)
MASK_TRACE = (44, 132, 76)
MASK_EDGE = (16, 70, 40)
HASL = (214, 216, 218)
SILK = (246, 246, 240)
HOLE = (0, 0, 0, 0)


def mm(x, y):
    return ((float(x) - X0) * U, (float(y) - Y0) * U)


def nums(s):
    return [float(v) for v in re.findall(r'-?\d+\.?\d*', s)]


def path_polys(path):
    """M/L-only path -> list of polylines (mm)."""
    out = []
    for part in re.split(r'M', path):
        v = nums(part)
        if len(v) >= 4:
            out.append([mm(v[i], v[i + 1]) for i in range(0, len(v) - 1, 2)])
    return out


# ---------- collect geometry ----------
tracks, silk_lines, silk_polys, pads, npth = [], [], [], [], []
parts = []
for s in d['shape']:
    p = s.split('~')
    if p[0] == 'TRACK' and p[2] == '1':
        v = nums(p[4]); tracks.append((float(p[1]) * U, [mm(v[i], v[i + 1]) for i in range(0, len(v), 2)]))
    elif p[0] == 'TEXT' and p[7] == '3':
        silk_lines += [(float(p[4]) * U, pl) for pl in path_polys(p[11])]
    elif p[0] == 'HOLE':
        npth.append((mm(p[1], p[2]), float(p[3]) * U))
    elif p[0] == 'LIB':
        segs = s.split('#@$')
        pkg = re.search(r'package`([^`]*)', segs[0]).group(1)
        part = {'pkg': pkg, 'pads': []}
        for seg in segs[1:]:
            q = seg.split('~')
            if q[0] == 'TEXT' and q[7] == '3' and q[12] != 'none':
                silk_lines += [(float(q[4]) * U, pl) for pl in path_polys(q[11])]
            elif q[0] == 'TRACK' and q[2] == '3':
                v = nums(q[4]); silk_lines.append((float(q[1]) * U, [mm(v[i], v[i + 1]) for i in range(0, len(v), 2)]))
            elif q[0] == 'SOLIDREGION' and q[1] == '3':
                silk_polys += path_polys(q[3])
            elif q[0] == 'CIRCLE' and q[5] == '101':
                pass
            elif q[0] == 'PAD':
                shape, cx, cy, w, h, layer, net, num, hole = q[1], q[2], q[3], float(q[4]) * U, float(q[5]) * U, q[6], q[7], q[8], float(q[9]) * U
                poly = None
                if shape == 'RECT' and q[10]:
                    v = nums(q[10]); poly = [mm(v[i], v[i + 1]) for i in range(0, len(v), 2)]
                pd = dict(shape=shape, c=mm(cx, cy), w=w, h=h, layer=layer, hole=hole, poly=poly, num=num)
                pads.append(pd); part['pads'].append(pd)
        parts.append(part)


# ---------- 2D layer renderer ----------
def render_side(side, ppm, margin=0.0):
    """side='top' or 'bottom'. Returns RGBA image, board viewed from that side (bottom mirrored)."""
    Wp, Hp = int((W + 2 * margin) * ppm), int((H + 2 * margin) * ppm)
    def T(pt):
        x, y = pt
        if side == 'bottom':
            x = W - x
        return ((x + margin) * ppm, (y + margin) * ppm)
    img = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    bx0, by0 = T((0, 0)); bx1, by1 = T((W, H))
    box = [min(bx0, bx1), by0, max(bx0, bx1), by1]
    dr.rounded_rectangle(box, radius=R * ppm, fill=MASK + (255,))
    # mask sheen: subtle vertical gradient
    grad = Image.linear_gradient('L').resize((Wp, Hp)).point(lambda v: int(v * 0.10))
    shade = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 255)); shade.putalpha(grad)
    boardmask = Image.new('L', (Wp, Hp), 0); ImageDraw.Draw(boardmask).rounded_rectangle(box, radius=R * ppm, fill=255)
    img = Image.composite(Image.alpha_composite(img, shade), img, boardmask); dr = ImageDraw.Draw(img)
    # copper under mask (top layer only on the top side)
    if side == 'top':
        for w, pts in tracks:
            q = [T(p) for p in pts]
            dr.line(q, fill=MASK_TRACE, width=max(1, int(w * ppm)))
            r = w * ppm / 2
            for x, y in q:
                dr.ellipse([x - r, y - r, x + r, y + r], fill=MASK_TRACE)
    # silkscreen (top only; bottom has none)
    if side == 'top':
        for w, pts in silk_lines:
            q = [T(p) for p in pts]
            if len(q) > 1:
                dr.line(q, fill=SILK, width=max(1, int(w * ppm)), joint='curve')
                r = w * ppm / 2
                for x, y in (q[0], q[-1]):
                    dr.ellipse([x - r, y - r, x + r, y + r], fill=SILK)
        for pl in silk_polys:
            dr.polygon([T(p) for p in pl], fill=SILK)
    # pads
    for pd in pads:
        if pd['layer'] == '1' and side != 'top':
            continue
        cx, cy = T(pd['c'])
        if pd['poly']:
            dr.polygon([T(p) for p in pd['poly']], fill=HASL)
        elif pd['shape'] == 'RECT':
            dr.rectangle([cx - pd['w'] * ppm / 2, cy - pd['h'] * ppm / 2, cx + pd['w'] * ppm / 2, cy + pd['h'] * ppm / 2], fill=HASL)
        else:
            r = pd['w'] * ppm / 2
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=HASL)
    # drills
    for pd in pads:
        if pd['hole'] > 0:
            cx, cy = T(pd['c']); r = pd['hole'] * ppm / 2  # hole field is radius in EasyEDA
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=HOLE)
    for c, r in npth:
        cx, cy = T(c); r *= ppm
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=HOLE)
    return img


def flat_image(side, ppm, margin, bg=(255, 255, 255)):
    board = render_side(side, ppm, margin)
    Wp, Hp = board.size
    a = board.split()[3]
    sh = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 0))
    sa = a.point(lambda v: int(v * 0.35)).filter(ImageFilter.GaussianBlur(ppm * 0.9))
    sh.putalpha(sa)
    sh = sh.transform(sh.size, Image.AFFINE, (1, 0, -ppm * 0.4, 0, 1, -ppm * 0.8))
    out = Image.new('RGBA', (Wp, Hp), bg + (255,))
    out = Image.alpha_composite(out, sh)
    out = Image.alpha_composite(out, board)
    return out.convert('RGB')


SS = 3
for side in ('top', 'bottom'):
    im = flat_image(side, 40 * SS, 4)
    im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
    im.save(f'{OUT}/sensor-pcb-rev1-{side}.png', optimize=True)

# ---------- angled assembled view ----------
PPM_T = 60
tex = render_side('top', PPM_T, 0)  # board top texture
THK = 1.6

# camera (world: x right, y up the layout, z up)
cam_target = np.array([W / 2, -H / 2, 3.0])
yaw, pitch, dist, f = math.radians(-28), math.radians(42), 95.0, 1.0
fwd = np.array([math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), -math.sin(pitch)])
cam = cam_target - fwd * dist
up0 = np.array([0, 0, 1.0])
right = np.cross(fwd, up0); right /= np.linalg.norm(right)
up = np.cross(right, fwd)
OW, OH = 2000 * SS, 1500 * SS
FOCAL = OW * 1.25


def proj(P):
    P = np.asarray(P, float) * np.array([1, -1, 1])  # layout (y down) -> world (y up)
    v = P - cam
    x, y, z = v @ right, v @ up, v @ fwd
    return (OW / 2 + FOCAL * x / z, OH / 2 - FOCAL * y / z), z


canvas = Image.new('RGBA', (OW, OH), (255, 255, 255, 255))

corners = [(0, 0), (W, 0), (W, H), (0, H)]
top_px = [proj((x, y, THK))[0] for x, y in corners]
bot_px = [proj((x, y, 0))[0] for x, y in corners]

# soft ground shadow
shadow = Image.new('L', (OW, OH), 0)
gpx = [proj((x + 1.5, y + 1.0, -0.01))[0] for x, y in [(-1, -1), (W + 1, -1), (W + 1, H + 1), (-1, H + 1)]]
ImageDraw.Draw(shadow).polygon(gpx, fill=110)
shadow = shadow.filter(ImageFilter.GaussianBlur(28 * SS))
canvas = Image.composite(Image.new('RGBA', (OW, OH), (40, 40, 40, 255)), canvas, shadow.point(lambda v: int(v * 0.55)))
dr = ImageDraw.Draw(canvas)

# board edges: extrude the rounded outline
EDGE = (168, 172, 120)
outline = []
for (cx_, cy_, a0) in [(W - R, R, -90), (W - R, H - R, 0), (R, H - R, 90), (R, R, 180)]:
    for k in range(13):
        a = math.radians(a0 + 90 * k / 12)
        outline.append((cx_ + R * math.cos(a), cy_ + R * math.sin(a)))
quads = []
for i in range(len(outline)):
    (ax_, ay_), (bx_, by_) = outline[i], outline[(i + 1) % len(outline)]
    mx, my = (ax_ + bx_) / 2, (ay_ + by_) / 2
    nl = np.array([by_ - ay_, -(bx_ - ax_)])  # outward in layout (clockwise on screen)
    if np.dot(nl, [mx - W / 2, my - H / 2]) < 0:
        nl = -nl
    nw = np.array([nl[0], -nl[1], 0.0]); nw /= np.linalg.norm(nw)
    midw = np.array([mx, -my, THK / 2])
    if np.dot(nw, cam - midw) <= 0:
        continue
    lam = 0.62 + 0.38 * max(0.0, float(np.dot(nw, [-0.45, 0.35, 0.0]) / 0.57))
    q = [proj((ax_, ay_, THK))[0], proj((bx_, by_, THK))[0], proj((bx_, by_, 0))[0], proj((ax_, ay_, 0))[0]]
    dr.polygon(q, fill=tuple(int(c * lam) for c in EDGE))
# thin mask lip on top edge
# board top: perspective-warp the texture
src = [(0, 0), (tex.width, 0), (tex.width, tex.height), (0, tex.height)]


def persp_coeffs(dst, src):
    A, B = [], []
    for (x, y), (X, Y) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); B.append(X)
        A.append([0, 0, 0, x, y, 1, -Y * x, -Y * y]); B.append(Y)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

warped = tex.transform((OW, OH), Image.PERSPECTIVE, persp_coeffs(top_px, src), Image.BICUBIC)
canvas = Image.alpha_composite(canvas, warped)

# ---------- 3D parts as shaded boxes ----------
LIGHT = np.array([-0.45, 0.35, 0.82]); LIGHT /= np.linalg.norm(LIGHT)
faces = []  # (depth, poly2d, color)


def box(x0, y0, z0, x1, y1, z1, col, top_col=None, bias=0.0):
    V = {}
    for i, x in enumerate((x0, x1)):
        for j, y in enumerate((y0, y1)):
            for k, z in enumerate((z0, z1)):
                V[i, j, k] = np.array([x, y, z])
    F = [((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1)),   # top
         ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1), (0, 1, 0)),   # +y
         ((0, 0, 0), (0, 0, 1), (1, 0, 1), (1, 0, 0), (0, -1, 0)),  # -y
         ((1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0), (1, 0, 0)),   # +x
         ((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1), (-1, 0, 0))]  # -x
    for f in F:
        n = np.array(f[4], float) * np.array([1, -1, 1])
        pts = [V[k] for k in f[:4]]
        c = sum(pts) / 4
        cw = c * np.array([1, -1, 1])
        if np.dot(n, cam - cw) <= 0:
            continue
        lam = 0.55 + 0.45 * max(0, float(np.dot(n, LIGHT)))
        base = top_col if (n[2] > 0 and top_col) else col
        colr = tuple(min(255, int(ch * lam)) for ch in base)
        faces.append((np.linalg.norm(cw - cam) - bias, [proj(p)[0] for p in pts], colr))


z = THK
BLACK = (34, 34, 36)
GOLD = (222, 178, 74)
# J1: male 1x6, housing 2.54 tall, pins 6 mm above housing
j1 = [pd for pd in pads if pd['layer'] == '11' and abs(pd['c'][1] - mm(0, 3069.5)[1]) < 0.1]
h1 = [pd for pd in pads if pd['layer'] == '11' and abs(pd['c'][1] - mm(0, 3125)[1]) < 0.1]
for row, hgt, male in ((j1, 2.5, True), (h1, 8.5, False)):
    xs = sorted(pd['c'][0] for pd in row); yc = row[0]['c'][1]
    if male:
        for i, x in enumerate(xs):
            box(x - 1.24, yc - 1.24, z, x + 1.24, yc + 1.24, z + hgt, BLACK)
    else:
        box(xs[0] - 1.27, yc - 1.27, z, xs[-1] + 1.27, yc + 1.27, z + hgt, BLACK)
    for x in xs:
        if male:
            box(x - 0.32, yc - 0.32, z + hgt, x + 0.32, yc + 0.32, z + hgt + 6.0, GOLD)
        else:
            box(x - 0.55, yc - 0.55, z + hgt - 0.02, x + 0.55, yc + 0.55, z + hgt + 0.001, (12, 12, 12), bias=3.0)

# SMD parts: group pads by part
for part in parts:
    sp = [pd for pd in part['pads'] if pd['layer'] == '1']
    if len(sp) != 2:
        continue
    (ax, ay), (bx, by) = sp[0]['c'], sp[1]['c']
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    L, Wd = 1.6, 0.8
    hx, hy = (L / 2, Wd / 2) if abs(ax - bx) > abs(ay - by) else (Wd / 2, L / 2)
    pkg = part['pkg']
    if pkg.startswith('LED'):
        lens = (230, 60, 50) if 'RED' in pkg else (70, 200, 90)
        box(cx - hx, cy - hy, z, cx + hx, cy + hy, z + 0.25, (235, 232, 222))
        box(cx - hx * 0.62, cy - hy * 0.9, z + 0.25, cx + hx * 0.62, cy + hy * 0.9, z + 0.55, lens)
        # end terminations
        if hx > hy:
            for sx in (-1, 1):
                box(cx + sx * hx - (0.18 if sx > 0 else 0), cy - hy, z, cx + sx * hx + (0.0 if sx > 0 else 0.18), cy + hy, z + 0.26, HASL)
    else:
        box(cx - hx, cy - hy, z, cx + hx, cy + hy, z + 0.45, (40, 40, 42))
        if hx > hy:
            for sx in (-1, 1):
                x0 = cx + sx * hx
                box(min(x0, x0 - sx * 0.3), cy - hy, z, max(x0, x0 - sx * 0.3), cy + hy, z + 0.47, (200, 202, 205))

faces.sort(key=lambda t: -t[0])
dr = ImageDraw.Draw(canvas)
for _, poly, col in faces:
    dr.polygon(poly, fill=col)

# crop to content
rgb = canvas.convert('RGB')
arr = np.asarray(rgb).astype(int)
nonwhite = np.where((arr.sum(axis=2) < 750))
y0, y1, x0, x1 = nonwhite[0].min(), nonwhite[0].max(), nonwhite[1].min(), nonwhite[1].max()
pad = 40 * SS
rgb = rgb.crop((max(0, x0 - pad), max(0, y0 - pad), min(OW, x1 + pad), min(OH, y1 + pad)))
rgb = rgb.resize((rgb.width // SS, rgb.height // SS), Image.LANCZOS)
rgb.save(f'{OUT}/sensor-pcb-rev1-3d.png', optimize=True)
print('ok', rgb.size)
