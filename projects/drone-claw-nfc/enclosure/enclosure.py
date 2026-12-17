"""
Drone Claw + NFC Controller - enclosure (base + lid)
Board: Drone_CandNFC_Sol_V1, 127.71 x 83.11 mm, 3 mm corner radius.
All X/Y coordinates are board coordinates (origin = board bottom-left corner,
as seen in KiCad's top view), extracted from the Gerber/drill files.
Z = 0 is the underside of the base. Units: mm.

Edit the PARAMETERS block and re-run to regenerate STEP/STL files.
"""
import cadquery as cq

# ---------------- PARAMETERS ----------------
BW, BH = 127.71, 83.11      # board size
PCB_T = 1.6                 # board thickness
GAP = 1.0                   # clearance board edge -> inner wall
WALL = 2.4                  # wall thickness
FLOOR = 2.4                 # floor thickness
LID_T = 2.4                 # lid plate thickness
STANDOFF_H = 6.0            # board underside height above floor (raise for more room)
HEADROOM = 22.0             # board top -> lid underside (tallest part: 16 mm caps + Dupont plugs)
CORNER_R = 4.5              # radius of the corner screw columns
COL_OFF = 3.5               # column centre offset from cavity corner (each axis)
INSERT_D = 4.0              # M3 heat-set insert hole (use 4.2 if your inserts need it)
INSERT_DEPTH = 8.0
CLEAR_D = 3.4               # M3 clearance hole
LID_FIT = 0.3               # lid skirt clearance to wall

# Board features (from Gerbers)
PCB_HOLES = [(24.59, 5.28), (117.75, 12.04), (117.70, 73.86)]   # H1, H2, H3
SUPPORT_POST = (4.0, 78.5)        # no hole at top-left corner -> plain support post
USB_X = 39.01                     # ESP32 module centreline (between J1/J2)
J3_Y = 41.55                      # screw terminal centre (right edge)
J3_SCREWS = [(121.92, 39.01), (121.92, 44.09)]
LEDS = [(40.36, 16.92, "ESP 5V"), (40.40, 12.14, "5V"),
        (40.40, 7.37, "7.5V"), (40.36, 2.90, "BATT")]

# ---------------- DERIVED ----------------
CX0, CY0 = -GAP, -GAP
CX1, CY1 = BW + GAP, BH + GAP
OX0, OY0 = CX0 - WALL, CY0 - WALL
OX1, OY1 = CX1 + WALL, CY1 + WALL
PCB_BOT = FLOOR + STANDOFF_H
PCB_TOP = PCB_BOT + PCB_T
H = PCB_TOP + HEADROOM            # base rim height
COLS = [(CX0 - COL_OFF, CY0 - COL_OFF), (CX1 + COL_OFF, CY0 - COL_OFF),
        (CX0 - COL_OFF, CY1 + COL_OFF), (CX1 + COL_OFF, CY1 + COL_OFF)]


def rrect(x0, y0, x1, y1, r, z0, h):
    """Rounded rectangle prism from (x0,y0)-(x1,y1), bottom z0, height h."""
    return (cq.Workplane("XY").workplane(offset=z0)
            .center((x0 + x1) / 2, (y0 + y1) / 2)
            .sketch().rect(x1 - x0, y1 - y0).vertices().fillet(r).finalize()
            .extrude(h))


def outline(z0, h):
    """Outer footprint: rounded box + four corner screw columns."""
    s = rrect(OX0, OY0, OX1, OY1, 4.0, z0, h)
    for (x, y) in COLS:
        s = s.union(cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(CORNER_R).extrude(h))
    return s


# ================= BASE =================
base = outline(0, H)
base = base.cut(rrect(CX0, CY0, CX1, CY1, 3.5, FLOOR, H))

# PCB standoffs with M3 heat-set inserts
for (x, y) in PCB_HOLES:
    post = cq.Workplane("XY").workplane(offset=FLOOR - 0.01).center(x, y).circle(3.5).extrude(STANDOFF_H + 0.01)
    post = post.cut(cq.Workplane("XY").workplane(offset=PCB_BOT - 6.0).center(x, y).circle(INSERT_D / 2).extrude(6.0))
    base = base.union(post)
# corner support post (no screw)
base = base.union(cq.Workplane("XY").workplane(offset=FLOOR - 0.01)
                  .center(*SUPPORT_POST).circle(2.5).extrude(STANDOFF_H + 0.01))

# Corner columns: insert from top (lid) and from bottom (frame mount)
for (x, y) in COLS:
    base = base.cut(cq.Workplane("XY").workplane(offset=H - INSERT_DEPTH).center(x, y)
                    .circle(INSERT_D / 2).extrude(INSERT_DEPTH))
    base = base.cut(cq.Workplane("XY").center(x, y).circle(INSERT_D / 2).extrude(INSERT_DEPTH))

# USB opening (top wall) with an outside recess so thick plugs seat fully
usb_z0, usb_z1 = PCB_TOP + 8.0, PCB_TOP + 19.5
base = base.cut(cq.Workplane("XZ", origin=(0, OY1 + 1, 0)).center(USB_X, (usb_z0 + usb_z1) / 2)
                .sketch().rect(14, usb_z1 - usb_z0).vertices().fillet(2).finalize()
                .extrude(WALL + 3))
base = base.cut(cq.Workplane("XZ", origin=(0, OY1 + 1, 0)).center(USB_X, (usb_z0 + usb_z1) / 2)
                .sketch().rect(18, usb_z1 - usb_z0 + 4).vertices().fillet(3).finalize()
                .extrude(1 + 1.2))

# Battery screw-terminal opening (right wall)
j3_z0, j3_z1 = PCB_TOP + 0.5, PCB_TOP + 11.5
base = base.cut(cq.Workplane("YZ", origin=(CX1 - 1, 0, 0)).center(J3_Y, (j3_z0 + j3_z1) / 2)
                .sketch().rect(14, j3_z1 - j3_z0).vertices().fillet(2).finalize()
                .extrude(WALL + 3))


def wall_slots_x(xc_list, plane_y, z0, length, w=2.2):
    """Vertical slots through a Y-facing wall."""
    s = None
    for xc in xc_list:
        sl = (cq.Workplane("XZ", origin=(0, plane_y, 0)).center(xc, z0 + length / 2)
              .slot2D(length, w, angle=90).extrude(-(WALL + 2)))
        s = sl if s is None else s.union(sl)
    return s


def wall_slots_y(yc_list, plane_x, z0, length, w=2.2):
    """Vertical slots through an X-facing wall."""
    s = None
    for yc in yc_list:
        sl = (cq.Workplane("YZ", origin=(plane_x, 0, 0)).center(yc, z0 + length / 2)
              .slot2D(length, w, angle=90).extrude(WALL + 2))
        s = sl if s is None else s.union(sl)
    return s


vz0, vlen = PCB_TOP + 3.0, 14.0
# bottom wall (y-) vents along the regulator half
base = base.cut(wall_slots_x([72 + 5 * i for i in range(9)], CY0 + 1, vz0, vlen))
# top wall (y+) vents along the regulator half
base = base.cut(wall_slots_x([72 + 5 * i for i in range(9)], OY1 + 1, vz0, vlen))
# right wall (x+) vents above and below the J3 opening
base = base.cut(wall_slots_y([8 + 5 * i for i in range(5)] + [54 + 5 * i for i in range(5)], CX1 - 1, vz0, vlen))
# left wall (x-) vents
base = base.cut(wall_slots_y([10 + 5 * i for i in range(6)], OX0 - 1, vz0, vlen))

# floor intake vents under the regulators (chimney flow up through the lid)
for x in [74 + 5 * i for i in range(7)]:
    for (y0, y1) in [(6, 30), (36, 64)]:
        base = base.cut(cq.Workplane("XY").workplane(offset=-1).center(x, (y0 + y1) / 2)
                        .slot2D(y1 - y0, 2.2, angle=90).extrude(FLOOR + 2))

# soften outer vertical/top edges
try:
    base = base.edges("|Z").fillet(1.0)
except Exception:
    pass

# ================= LID =================
lid = outline(H, LID_T)
# alignment skirt that drops inside the walls
skirt_o = rrect(CX0 + LID_FIT, CY0 + LID_FIT, CX1 - LID_FIT, CY1 - LID_FIT, 3.2, H - 3.0, 3.0)
skirt_i = rrect(CX0 + LID_FIT + 1.6, CY0 + LID_FIT + 1.6, CX1 - LID_FIT - 1.6, CY1 - LID_FIT - 1.6, 1.8, H - 3.1, 3.2)
skirt = skirt_o.cut(skirt_i)
# notch skirt over the USB connector and the J3 terminal
skirt = skirt.cut(cq.Workplane("XY").workplane(offset=H - 3.2).center(USB_X, CY1).rect(26, 6).extrude(3.4))
lid = lid.union(skirt)

# screw holes with counterbores for M3 button-head screws
for (x, y) in COLS:
    lid = lid.cut(cq.Workplane("XY").workplane(offset=H - 1).center(x, y).circle(CLEAR_D / 2).extrude(LID_T + 2))
    lid = lid.cut(cq.Workplane("XY").workplane(offset=H + LID_T - 1.0).center(x, y).circle(3.3).extrude(2))

# cable windows above the header groups
WINDOWS = [
    (4.0, 52.5, 21.5, 81.5),    # NFC1-3 + CLAW1 headers
    (6.5, 4.0, 15.0, 48.5),     # left GPIO breakout column
    (58.8, 3.8, 67.0, 62.8),    # right GPIO breakout column
]
for (x0, y0, x1, y1) in WINDOWS:
    lid = lid.cut(rrect(x0, y0, x1, y1, 1.5, H - 3.5, LID_T + 5))

# LED viewing holes
for (x, y, _) in LEDS:
    lid = lid.cut(cq.Workplane("XY").workplane(offset=H - 1).center(x, y).circle(1.6).extrude(LID_T + 2))
# screwdriver access to the battery terminal screws
for (x, y) in J3_SCREWS:
    lid = lid.cut(cq.Workplane("XY").workplane(offset=H - 1).center(x, y).circle(2.0).extrude(LID_T + 2))

# exhaust vents over the regulators / inductors
for x in [72 + 5 * i for i in range(9)]:
    for (y0, y1) in [(6, 36), (44, 76)]:
        lid = lid.cut(cq.Workplane("XY").workplane(offset=H - 1).center(x, (y0 + y1) / 2)
                      .slot2D(y1 - y0, 2.2, angle=90).extrude(LID_T + 2))

# engraved labels (0.6 mm deep)
TOP = H + LID_T


def engrave(obj, txt, x, y, size, halign="center", angle=0):
    t = (cq.Workplane("XY").workplane(offset=TOP - 0.6).center(x, y)
         .transformed(rotate=(0, 0, angle))
         .text(txt, size, 1.0, combine=False, halign=halign, valign="center", kind="bold"))
    return obj.cut(t)


lid = engrave(lid, "DRONE CLAW", 39.0, 66, 4.5)
lid = engrave(lid, "+ NFC CTRL", 39.0, 59, 4.5)
lid = engrave(lid, "REV A", 39.0, 52, 3.0)
lid = engrave(lid, "USB", USB_X, 80.0, 3.0)
for (x, y, name) in LEDS:
    lid = engrave(lid, name, x + 3.0, y, 2.4, halign="left")
lid = engrave(lid, "BATT IN 13-21V", 126.0, 41.55, 2.6, angle=90)
lid = engrave(lid, "GPIO", 10.75, 50.5, 2.2)
lid = engrave(lid, "GPIO", 62.9, 64.8, 2.2)

try:
    lid = lid.faces(">Z").edges().fillet(0.6)
except Exception:
    pass


# ================= PCB REFERENCE (for fit checking only) =================
def pcb_model():
    p = rrect(0, 0, BW, BH, 3.0, PCB_BOT, PCB_T)
    for (x, y) in PCB_HOLES:
        p = p.cut(cq.Workplane("XY").workplane(offset=PCB_BOT - 1).center(x, y).circle(1.6).extrude(4))
    tall = [(75.38, 61.24, 5, 17.5), (81.95, 8.91, 5, 17.5), (111.25, 21.91, 5, 17.5),   # C2,C4,C1
            (104.4, 65.43, 4, 12.5), (6.29, 76.91, 3.15, 7.7)]                          # C3,C7
    for (x, y, r, h) in tall:
        p = p.union(cq.Workplane("XY").workplane(offset=PCB_TOP).center(x, y).circle(r).extrude(h))
    p = p.union(rrect(26.0, 18.5, 52.0, 82.5, 0.5, PCB_TOP, 16.0))     # ESP32 module in sockets
    p = p.union(rrect(117.5, 36.0, 127.0, 47.0, 0.5, PCB_TOP, 10.0))   # J3 terminal
    return p


pcb = pcb_model()

if __name__ == "__main__":
    import os
    out = os.environ.get("OUT", ".")
    cq.exporters.export(base, f"{out}/Enclosure_Base.step")
    cq.exporters.export(lid, f"{out}/Enclosure_Lid.step")
    cq.exporters.export(base, f"{out}/Enclosure_Base.stl", tolerance=0.05, angularTolerance=0.2)
    # lid exported flipped (flat top on the bed) for printing
    lid_print = lid.rotate((0, 0, 0), (1, 0, 0), 180)
    cq.exporters.export(lid_print, f"{out}/Enclosure_Lid_print.stl", tolerance=0.05, angularTolerance=0.2)
    asm = (cq.Assembly(name="Drone_Claw_NFC_Enclosure")
           .add(base, name="Base", color=cq.Color(0.18, 0.18, 0.2))
           .add(lid, name="Lid", color=cq.Color(0.55, 0.57, 0.6, 0.6))
           .add(pcb, name="PCB_reference", color=cq.Color(0.1, 0.45, 0.2)))
    asm.save(f"{out}/Enclosure_Assembly.step")
    print("Outer size: %.1f x %.1f x %.1f mm" % (OX1 - OX0 + 2 * 0, OY1 - OY0, H + LID_T))
    print("Corner screw pattern: %.2f x %.2f mm" % (COLS[1][0] - COLS[0][0], COLS[2][1] - COLS[0][1]))
