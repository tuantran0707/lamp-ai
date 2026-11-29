"""Lamp-AI base: a white pebble-shaped desk base that reuses the APEX APE-01LED lamp's gooseneck and head.

A stadium in plan (two round ends), its top edge rounded deep, the walls leaning in a little: a pen
cup sunk into each end, a speaker grille either side of the screen, the gooseneck rising from a raised
collar at the back centre, its head reaching over the screen.
Inside: Raspberry Pi 4 in its aluminium case, an ESP32 DevKit, a Seeed reSpeaker Lite (USB 2-mic)
flat against the front's inside above the screen (its two mics at two round holes), a Pi Camera V2
hidden behind the front top edge (only its lens hole shows), a 5" HDMI touch screen (LCDwiki MPI5001) in the front
face with "Lamp AI" engraved under it, two 40 mm speakers, a 12 V round DC jack in the back. One colour:
white. FDM printed (PETG): the body prints standing on its open bottom (its ceiling needs support),
the bottom plate flat.

Check: cad model dfm "$ID" --process printing --technology fdm --material petg; cad run src/check_screen.py; cad run src/check_sensors.py

Origin: centre of the body's bottom face (the plinth sits below it); +Z up; the screen faces -Y.
Every component size below is an assumption unless noted: measure your parts and edit the constants.
"""

from __future__ import annotations

import math

from bd_materials import FinishedMaterial, plastics
from threejs_materials import PbrProperties

import build123d as bd
from cad import model

# ---------------------------------------------------------------- enclosure
W = 290.0  # outer width (X) at the bottom: a stadium, round ends of diameter D
D = 150.0  # outer depth (Y) at the bottom
H = 142.0  # outer height, without the collar and the cup rims: the screen, then the reSpeaker flat above it
TAPER = 4.0  # the back and the round ends lean in this much from bottom to top
FRONT_LEAN = 18.0  # degrees: the front leans back, the screen tilted up towards the user
FRONT_TAPER = H * math.tan(math.radians(FRONT_LEAN))  # how far the front's top sits back of its foot
TOP_EDGE_R = 24.0  # the deep rounded top edge: the pebble
BOTTOM_EDGE_R = 2.0
WALL = 3.0
TOP_T = 3.0
PLATE_T = 3.0  # bottom plate, sits inside the walls
PLATE_GAP = 0.3  # FDM fit between plate and walls
PLINTH_H = 4.0  # plinth under the body ...
PLINTH_INSET = 5.0  # ... set back from the body's edge: the shadow gap

BOSS_D = 10.0  # screw columns (M3 self-tapping, pilot 2.5)
BOSS_XY = ((-70.0, 55.0), (70.0, 55.0), (-74.0, -10.0), (74.0, -10.0))  # front pair behind the leaning front's top edge

# ---------------------------------------------------------------- pen cups, one sunk into each round end
CUP_POS = (104.0, 10.0)  # +/- X
CUP_D = 52.0  # inside
CUP_WALL = 2.5
CUP_DEPTH = 58.0  # from the top: its floor stays above the speaker behind the grille
CUP_RIM_D = 62.0
CUP_RIM_H = 2.0  # rim above the top
# ---------------------------------------------------------------- speakers either side of the screen (40 mm, 3 W)
SPK_ANGLE = 42.0  # round the end, from straight ahead
SPK_Z = 42.0
SPK_D = 40.0
SPK_DEPTH = 20.0
GRILLE_R = 15.0
GRILLE_HOLE_D = 2.0
GRILLE_PITCH = 4.2
PILOT_D = 2.5
PILOT_DEPTH = 14.0
PLATE_HOLE_D = 3.4

# ---------------------------------------------------------------- 5" HDMI screen: LCDwiki 5inch HDMI Display-B, MPI5001
# From LCDwiki's drawing MPI5001-size.pdf (2025-09-04), +/-0.2 mm. Seen from the front: HDMI, 2 micro USB
# and the earphone terminal on the right edge (+X), the 5 OSD buttons on the left edge (-X).
SCREEN_GLASS = (120.5, 75.55, 4.1)  # cover glass + panel: width, height, thickness to the PCB
SCREEN_PCB = (121.32, 77.93, 1.61)
SCREEN_TOTAL_DEPTH = 13.57  # glass front to the tallest part on the back
SCREEN_VIEW = (109.1, 65.95)  # visible area (active area 108 x 64.8)
SCREEN_VIEW_DZ = 2.1  # the visible area sits 2.1 mm above the glass centre (2.7 top / 6.9 bottom border)
SCREEN_HOLES = (113.11, 85.92)  # 4 x d3 holes in ear tabs
SCREEN_EAR_SPAN = 95.44  # ear tip to ear tip
SCREEN_EAR_W = 8.0  # ear tab width (read off the drawing)
SCREEN_Z = 51.0  # height of the module's centre (hole pattern centre)
SCREEN_PORTS_Z = {"hdmi": 26.9, "usb1": 9.0, "usb2": -4.1, "earphone": -20.9}  # above module centre
SCREEN_BUTTONS_Z = (27.8, 17.2, 6.6, -4.0, -14.6)  # Power, Return, Right/Down, Left/Up, Menu
WINDOW_MARGIN = 1.0  # window larger than the visible area each side, so touch reaches the edges
WINDOW_CHAMFER = 2.5  # the window opens out towards the front by this much each side
SCREEN_WINDOW_R = 3.0
SCREEN_BOSS_D = 6.5  # ear bosses, M2.5 self-tapping (pilot 2.2) or the kit's M2.5 screws
SCREEN_PILOT_D = 2.2
LOGO = "Lamp AI"
LOGO_SIZE = 12.0  # font size, mm: smaller leaves the letters' counters too thin to print
LOGO_DEPTH = 0.6  # engraved
LOGO_GAP = 8.0  # from the bezel's bottom edge to the text's centre

# ---------------------------------------------------------------- Raspberry Pi 4 in aluminium case
PI_CASE = (97.0, 68.0, 30.0)  # X, Y, Z (typical armour case: measure yours)
PI_POS = (0.0, 20.0)
# ---------------------------------------------------------------- ESP32 DevKit, lying along X
ESP = (55.0, 28.0, 13.0)
ESP_POS = (-25.0, -35.0)
# ---------------------------------------------------------------- reSpeaker Lite: 35 x 86 mm (Seeed wiki)
MIC = (86.0, 35.0, 1.6)
MIC_PARTS_H = 7.0  # components hanging under the board
# Its two mics are on the underside (Seeed's photo: mic 2 about 5 mm in from its end, on the long centre
# line), as are the Usr/Mute buttons and the LEDs; the USB-C, 3.5 mm jack and speaker JST are on top, at one end.
MIC_GAP = 2.5  # its underside off the front's inside: room for the buttons and a 1 mm foam gasket on each mic
MIC_S = 57.5  # its centre, up the leaning front from the screen's centre
MIC_SPACING = 76.0  # between the two mics: read off the photo, mic 1 assumed symmetric -- measure yours
MIC_HOLE_D = 2.0
MIC_COLLAR = (6.0, 1.0)  # ring round each hole on the inside, the gasket's seat: diameter, height
MIC_PLUG_END = -1  # the end (X side) its USB-C, jack and JST are at: away from the screen's HDMI
# ---------------------------------------------------------------- Pi Camera V2, to Raspberry Pi's drawing RPI-CAM-V2_1
# Board 25 x 23.862, 4 x d2.2 holes 21 x 12.5 apart, 2 mm in from the edges. The 8.5 mm square lens housing sits
# on the board's centre line across, its centre 9.462 mm from the edge with the 15-way FFC socket (20.8 x 5.5,
# same side as the lens), so 14.4 mm from the far edge: in line (0.1 mm off) with the holes nearer the socket.
CAM_BOARD = (25.0, 23.862, 1.0)  # across, along, thickness
CAM_LENS_TO_SOCKET_EDGE = 9.462
CAM_HOLES_X = 10.5
CAM_HOLES_Z = (-12.4, 0.1)  # hole rows from the lens centre, the board socket-up (see camera_frame)
CAM_HOUSING = (8.5, 5.0)  # lens housing: square, height off the board (not on the drawing: allowed generously)
CAM_SOCKET = (20.8, 5.5, 2.7)  # FFC socket: width, depth along the board, height off it
CAM_FOV = (62.2, 48.8)  # degrees, horizontal x vertical (Camera Module 2)
CAM_ELEV = 0.0  # degrees above horizontal the camera looks: 0 = straight ahead, level
CAM_LENS_S = 77.5  # lens centre, up the leaning front from the screen centre: just above the reSpeaker
CAM_LENS_DEPTH = 3.8  # the lens housing's front behind the front's inside: the leaning wall comes closer at its top
CAM_APERTURE_R = 1.0  # the lens's own opening; the hole flares from it to clear the whole field
# ---------------------------------------------------------------- touch pad (a TTP223 under a dimple, read by the ESP32)
TOUCH_POS = (45.0, 0.0)
TOUCH_DIMPLE_D = 14.0
TOUCH_DIMPLE_DEPTH = 1.2
# ---------------------------------------------------------------- lamp arm (gooseneck) from the APEX APE-01LED
LAMP_HOLE_D = 12.0  # measure the gooseneck's threaded end / nut
LAMP_POS = (0.0, 30.0)  # back centre
LAMP_YAW = 0.0  # the whole lamp turned about its post (0: the head reaches straight over the screen)
LAMP_COLLAR_D = 34.0  # raised collar, rising out of the dome
LAMP_COLLAR_H = 6.0  # above the top
LAMP_COLLAR_ROOT = 14.0  # how far below the top it starts, to grow out of the rounded edge
GOOSE_D = LAMP_HOLE_D - 0.6  # post diameter
# Shape read from the product photo (no published dimensions): white smooth gooseneck rising from a
# flared foot, arcing forward into a flat oval head that tilts nose-up. Measure yours and edit.
FOOT_H = 35.0  # flared foot on the collar
FOOT_TOP_D = 14.0
GOOSE_END = (0.0, -80.0, 380.0)  # where the neck enters the head's rear end: from the post, before the yaw; z absolute
HEAD_L = 190.0  # oval head, length x width x thickness
HEAD_W = 78.0
HEAD_T = 13.0
HEAD_TILT = 8.0  # nose up, degrees
HEAD_SOCKET = 10.0  # neck length inside the head
# ---------------------------------------------------------------- lamp driver / 12 V->5 V buck (size unknown)
DRIVER = (50.0, 35.0, 18.0)
DRIVER_POS = (35.0, -35.0)
# ---------------------------------------------------------------- 12 V DC jack (panel DC-022, M8 thread)
DC_HOLE_D = 8.0
DC_POS = (50.0, 35.0)  # X, Z on the back wall

WHITE = "#f4f4f1"
PRINT_MATERIAL = FinishedMaterial(
    plastics.petg().material,
    pbr=PbrProperties.create("PETG, FDM printed, white", color="#f2f0ebff", metalness=0.0, roughness=0.45),
)

ALIGN_BOTTOM = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
ALIGN_TOP = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)
WALL_ANGLE = math.degrees(math.atan2(FRONT_TAPER, H))  # the front wall's lean


def at(x: float, y: float, z: float) -> bd.Location:
    return bd.Location((x, y, z))


def rounded_block(w: float, d: float, h: float, r: float, top_r: float = 0.0) -> bd.Part:
    block = bd.extrude(bd.RectangleRounded(w, d, r), h)
    if top_r > 0:
        block = bd.fillet(block.edges().group_by(bd.Axis.Z)[-1], top_r)
    return block


def stadium(w: float, d: float) -> bd.Sketch:
    """A w x d outline with round ends of diameter d."""
    return bd.RectangleRounded(w, d, d / 2 - 0.01)


def section_size(z: float, inset: float = 0.0) -> tuple[float, float, float]:
    """The outline at height z, `inset` in from the outer skin: width, depth and the centre's Y.

    The front leans back FRONT_TAPER over the height, the back and the ends TAPER.
    """
    f = z / H
    w = W - 2 * TAPER * f - 2 * inset
    d = D - (FRONT_TAPER + TAPER) * f - 2 * inset
    cy = (FRONT_TAPER - TAPER) * f / 2
    return w, d, cy


def end_centre(z: float, sx: int) -> tuple[float, float]:
    """Centre of the round end on side sx at height z."""
    w, d, cy = section_size(z)
    return sx * (w - d) / 2, cy


def end_radius(z: float, inset: float = 0.0) -> float:
    """Radius of a round end at height z, `inset` in from the outer skin."""
    return section_size(z, inset)[1] / 2


def tapered_block(inset: float, z0: float, z1: float, top_r: float, bottom_r: float = 0.0) -> bd.Part:
    """The body's outline, `inset` in from the outer skin, lofted between heights z0 and z1."""

    def section(z: float) -> bd.Sketch:
        w, d, cy = section_size(z, inset)
        return at(0, cy, z) * stadium(w, d)

    block = bd.loft([section(z0), section(z1)])
    if top_r > 0:
        block = bd.fillet(block.edges().group_by(bd.Axis.Z)[-1], top_r)
    if bottom_r > 0:
        block = bd.fillet(block.edges().group_by(bd.Axis.Z)[0], bottom_r)
    return block


def wall_y(z: float, inner: bool = False) -> float:
    """Front wall's face at height z (negative Y), leaning back FRONT_TAPER over the height."""
    return -(D / 2 - FRONT_TAPER * z / H - (WALL if inner else 0.0))


def back_y(z: float, inner: bool = False) -> float:
    """Back wall's face at height z (positive Y)."""
    return D / 2 - TAPER * z / H - (WALL if inner else 0.0)


def front_frame(z: float) -> bd.Location:
    """Frame on the front wall's inner face at height z: x across, y inward, z up the leaning wall."""
    return bd.Location((0, wall_y(z, inner=True), z), (-WALL_ANGLE, 0, 0))


def camera_frame() -> bd.Location:
    """Frame at the lens's front centre: x across, y in (the camera looks out along -y), z up the board.

    The camera looks straight ahead, CAM_ELEV above horizontal: tilted that much less than the leaning front. Its board is socket-up, so the FFC leaves upwards clear of the reSpeaker; the picture
    comes out upside down: turn it in software (rpicam-* --rotation 180, Picamera2 Transform(hflip=1, vflip=1)).
    """
    return front_frame(SCREEN_Z) * bd.Location((0, CAM_LENS_DEPTH, CAM_LENS_S), (WALL_ANGLE - CAM_ELEV, 0, 0))


def xz_block(w: float, h: float, depth: float, r: float) -> bd.Part:
    """A rounded rectangle w (X) by h (Z), extruded `depth` along +Y."""
    return bd.Location((0, 0, 0), (-90, 0, 0)) * rounded_block(w, h, depth, r)


def screen_window() -> bd.Part:
    """The window, in the front frame: visible area plus margin at the inner face, wider at the outer face."""
    w, h = SCREEN_VIEW[0] + 2 * WINDOW_MARGIN, SCREEN_VIEW[1] + 2 * WINDOW_MARGIN
    c = WINDOW_CHAMFER

    def section(y: float, grow: float) -> bd.Sketch:
        plane = bd.Plane(origin=(0, y, SCREEN_VIEW_DZ), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        return plane * bd.RectangleRounded(w + 2 * grow, h + 2 * grow, SCREEN_WINDOW_R + grow)

    # straight through 1 mm of land at the glass, then flaring out over the rest of the wall
    land = 1.0
    straight = bd.loft([section(0.5, 0), section(-land, 0)])
    flare = bd.loft([section(-land, 0), section(-WALL - 0.01, c)])
    out = bd.loft([section(-WALL - 0.01, c), section(-WALL - 3, c)])
    return straight + flare + out


def speaker_frame(sx: int):
    """Outward normal, horizontal tangent, and the outer and inner wall points at a speaker's centre."""
    a = math.radians(SPK_ANGLE)
    n = bd.Vector(sx * math.sin(a), -math.cos(a), 0)
    t = bd.Vector(math.cos(a), sx * math.sin(a), 0) * sx
    c = bd.Vector(*end_centre(SPK_Z, sx), SPK_Z)
    return n, t, c + n * end_radius(SPK_Z), c + n * end_radius(SPK_Z, WALL)


def grille_points() -> list:
    """Hex-packed hole centres (along the tangent, up) inside a circle of GRILLE_R."""
    pts = []
    rows = int(GRILLE_R / (GRILLE_PITCH * 0.866)) + 1
    for j in range(-rows, rows + 1):
        v = j * GRILLE_PITCH * 0.866
        for i in range(-rows - 1, rows + 2):
            u = (i + 0.5 * (j % 2)) * GRILLE_PITCH
            if math.hypot(u, v) <= GRILLE_R:
                pts.append((u, v))
    return pts


def body_shape() -> bd.Part:
    ceiling = H - TOP_T

    outer = tapered_block(0, 0, H, TOP_EDGE_R, BOTTOM_EDGE_R)
    inner = tapered_block(WALL, -1, ceiling, TOP_EDGE_R - TOP_T)
    body = outer - inner

    # corner screw columns, floor to ceiling, pilot holes from below
    for x, y in BOSS_XY:
        body += at(x, y, PLATE_T) * bd.Cylinder(BOSS_D / 2, ceiling - PLATE_T + 1, align=ALIGN_BOTTOM)
        body -= at(x, y, PLATE_T) * bd.Cylinder(PILOT_D / 2, PILOT_DEPTH, align=ALIGN_BOTTOM)

    # front: a window over the screen's visible area, opening out towards the front (a chamfered bezel
    # the finger reaches the touch edges through), 4 bosses the module's ear tabs screw to, the logo
    front = front_frame(SCREEN_Z)
    body -= front * screen_window()
    hx, hz = SCREEN_HOLES[0] / 2, SCREEN_HOLES[1] / 2
    glass_t = SCREEN_GLASS[2]
    for sx in (-1, 1):
        for sz in (-1, 1):
            boss = front * bd.Location((sx * hx, 0, sz * hz), (-90, 0, 0))
            body += boss * at(0, 0, -0.5) * bd.Cylinder(SCREEN_BOSS_D / 2, glass_t + 0.5, align=ALIGN_BOTTOM)
            body -= boss * at(0, 0, glass_t - 5) * bd.Cylinder(SCREEN_PILOT_D / 2, 5.01, align=ALIGN_BOTTOM)
    window_bottom = SCREEN_VIEW_DZ - SCREEN_VIEW[1] / 2 - WINDOW_MARGIN - WINDOW_CHAMFER
    logo_z = window_bottom - LOGO_GAP
    logo_plane = bd.Plane(origin=(0, -WALL + LOGO_DEPTH, logo_z), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    logo = logo_plane * bd.Text(LOGO, font_size=LOGO_SIZE, font_style=bd.FontStyle.BOLD)
    body -= front * bd.extrude(logo, amount=3)

    # back: 12 V jack and rounded vent slots behind the Pi
    dx, dz = DC_POS
    body -= bd.Location((dx, back_y(dz) - WALL / 2, dz), (90, 0, 0)) * bd.Cylinder(DC_HOLE_D / 2, 4 * WALL)
    for i in range(7):
        x = -36 + i * 12
        slot = bd.Location((x, back_y(32) - WALL / 2, 32), (90, 0, 0)) * bd.extrude(
            bd.SlotOverall(36, 4, rotation=90), 4 * WALL, both=True
        )
        body -= slot

    # lamp arm: a raised collar growing out of the rounded top, reinforcing boss under the lid, through hole
    lx, ly = LAMP_POS
    collar = bd.Cylinder(LAMP_COLLAR_D / 2, LAMP_COLLAR_ROOT + LAMP_COLLAR_H, align=ALIGN_BOTTOM)
    collar = bd.fillet(collar.edges().group_by(bd.Axis.Z)[-1], 3.0)
    body += at(lx, ly, H - LAMP_COLLAR_ROOT) * collar
    boss_bottom = ceiling + 0.5 - 5.5  # the lock nut seats under this
    collar_root = H - LAMP_COLLAR_ROOT - 1
    body -= at(lx, ly, collar_root) * bd.Cylinder(LAMP_COLLAR_D / 2 - WALL, boss_bottom - collar_root, align=ALIGN_BOTTOM)
    body += at(lx, ly, ceiling + 0.5) * bd.Cylinder(LAMP_COLLAR_D / 2 - WALL + 0.5, 5.5, align=ALIGN_TOP)
    body -= at(lx, ly, 0) * bd.Cylinder(LAMP_HOLE_D / 2, 2 * H, align=ALIGN_BOTTOM)

    # pen cups sunk into the round ends, each a closed tube with a rim standing out of the dome
    cx, cy = CUP_POS
    cup_floor = H - CUP_DEPTH
    for sx in (-1, 1):
        x = sx * cx
        body += at(x, cy, cup_floor - CUP_WALL) * bd.Cylinder(CUP_D / 2 + CUP_WALL, H - cup_floor + CUP_WALL, align=ALIGN_BOTTOM)
        rim = bd.Cylinder(CUP_RIM_D / 2, 20 + CUP_RIM_H, align=ALIGN_BOTTOM)
        rim = bd.fillet(rim.edges().group_by(bd.Axis.Z)[-1], 2.0)
        body += at(x, cy, H - 20) * rim
        body -= at(x, cy, cup_floor) * bd.Cylinder(CUP_D / 2, CUP_DEPTH + 10, align=ALIGN_BOTTOM)

    # speaker grilles round the ends, either side of the screen, and a ring that locates each speaker
    skin = tapered_block(1.0, -1, H - 1.0, TOP_EDGE_R - 1.0)  # the rings stop 1 mm short of the outside
    for sx in (-1, 1):
        n, t, p_out, p_in = speaker_frame(sx)
        # all of a grille's holes in one cut: a compound of cylinders, one boolean instead of ~50
        pin = bd.Cylinder(GRILLE_HOLE_D / 2, 4 * WALL)
        holes = bd.Compound([
            bd.Plane(origin=p_out - n * (WALL / 2) + t * u + bd.Vector(0, 0, v), z_dir=n).location * pin
            for u, v in grille_points()
        ])
        body -= holes
        ring_plane = bd.Plane(origin=p_in - n * 2.0, z_dir=-n).location  # its sides bury in the curved wall
        ring = bd.Cylinder(SPK_D / 2 + 1.8, 9.0, align=ALIGN_BOTTOM) - bd.Cylinder(SPK_D / 2 + 0.3, 10, align=ALIGN_BOTTOM)
        body += (ring_plane * ring) & skin

    # camera behind the front, just under the top edge: only the lens hole shows, a cone that clears the
    # whole field from the lens's opening. It screws to 2 posts at its socket-side hole row and rests on
    # 2 pads at its top corners (its far hole row is behind the reSpeaker, out of reach of the wall).
    cam = camera_frame()
    board_front = CAM_HOUSING[1]
    keep = None
    for sx in (-1, 1):
        p = at(sx * CAM_HOLES_X, -6, CAM_HOLES_Z[1]) * bd.Box(4, board_front + 6, 4, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER))
        p += at(sx * (CAM_BOARD[0] / 2 - 1.0), -6, CAM_LENS_TO_SOCKET_EDGE - 1.2) * bd.Box(
            1.8, board_front + 6, 2.2, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.CENTER))
        keep = p if keep is None else keep + p
    body += (cam * keep) & outer
    tx, tz = (math.tan(math.radians(f / 2)) for f in CAM_FOV)
    half = math.atan(math.hypot(tx, tz))  # the field's diagonal half-angle, 37 deg
    reach = 12.0
    cone = bd.Location((0, 0.01, 0), (90, 0, 0)) * bd.Cone(
        CAM_APERTURE_R, CAM_APERTURE_R + reach * math.tan(half) + 0.5, reach, align=ALIGN_BOTTOM)
    pilots = [bd.Location((sx * CAM_HOLES_X, board_front + 0.1, CAM_HOLES_Z[1]), (90, 0, 0))
              * bd.Cylinder(0.85, 4.0, align=ALIGN_BOTTOM) for sx in (-1, 1)]
    body -= cam * bd.Compound([cone] + pilots)

    # reSpeaker Lite flat against the front's inside above the screen, mics facing two round holes:
    # 4 corner pads it rests on, 4 corner guides round its outline, a gasket collar round each hole
    bx, bz = MIC[0] / 2, MIC[1] / 2
    keep = None
    for sx in (-1, 1):
        for sz in (-1, 1):
            pad = at(sx * (bx - 2.5), -0.5 + (MIC_GAP + 0.5) / 2, MIC_S + sz * (bz - 2.5)) * bd.Box(4, MIC_GAP + 0.5, 4)
            gh = MIC_GAP + MIC[2] + 1.5  # stands 1.5 mm proud of the board
            gx, gz = sx * (bx + 0.3 + 0.8), MIC_S + sz * (bz + 0.3 + 0.8)
            # beside the end (but where its USB-C plug leaves), and over the top edge; the bottom
            # edge's guides stay clear of the screen's glass and PCB
            guide = None
            if not (sz > 0 and sx == MIC_PLUG_END):
                guide = at(gx, -0.5 + gh / 2, gz - sz * (2.2 if sz > 0 else 3.6)) * bd.Box(1.6, gh, 6)
            if sz > 0:
                arm = at(gx - sx * 2.2, -0.5 + gh / 2, gz) * bd.Box(6, gh, 1.6)
                guide = arm if guide is None else guide + arm
            keep = pad + guide if keep is None else keep + pad + guide
        collar = bd.Location((sx * MIC_SPACING / 2, -0.5, MIC_S), (-90, 0, 0)) * bd.Cylinder(
            MIC_COLLAR[0] / 2, MIC_COLLAR[1] + 0.5, align=ALIGN_BOTTOM)
        keep += collar
    body += front * keep
    body -= front * bd.Compound([
        bd.Location((sx * MIC_SPACING / 2, -WALL - 1, MIC_S), (-90, 0, 0)) * bd.Cylinder(MIC_HOLE_D / 2, WALL + 3, align=ALIGN_BOTTOM)
        for sx in (-1, 1)])

    # touch pad: a shallow spherical dimple, 1.8 mm of lid left over the sensor
    tx, ty = TOUCH_POS
    rr = TOUCH_DIMPLE_D / 2
    sphere_r = (rr**2 + TOUCH_DIMPLE_DEPTH**2) / (2 * TOUCH_DIMPLE_DEPTH)
    body -= at(tx, ty, H - TOUCH_DIMPLE_DEPTH + sphere_r) * bd.Sphere(sphere_r)

    body.label = "body"
    body.material = PRINT_MATERIAL
    return body


def plate_shape() -> bd.Part:
    """Bottom plate: a lid that fits inside the walls, on a plinth set back from the body's edge."""
    lid = tapered_block(WALL + PLATE_GAP, 0, PLATE_T, 0)
    plinth = at(0, 0, -PLINTH_H) * bd.extrude(stadium(W - 2 * PLINTH_INSET, D - 2 * PLINTH_INSET), PLINTH_H)
    plinth = bd.fillet(plinth.edges().group_by(bd.Axis.Z)[0], 1.5)
    plate = lid + plinth

    for x, y in BOSS_XY:
        loc = at(x, y, -PLINTH_H)
        plate -= loc * bd.Cylinder(PLATE_HOLE_D / 2, PLATE_T + PLINTH_H, align=ALIGN_BOTTOM)
        plate -= loc * bd.Cone(3.2, PLATE_HOLE_D / 2, 1.6, align=ALIGN_BOTTOM)  # countersink

    # rounded vent slots under the Pi
    px, py = PI_POS
    for i in range(7):
        plate -= at(px - 36 + i * 12, py, -PLINTH_H - 1) * bd.extrude(
            bd.SlotOverall(46, 4, rotation=90), PLINTH_H + PLATE_T + 2
        )

    # corner stops for the Pi case (0.5 mm play)
    cx, cy = PI_CASE[0] / 2 + 0.5, PI_CASE[1] / 2 + 0.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = px + sx * (cx + 1), py + sy * (cy + 1)
            plate += at(x, y - sy * 3, PLATE_T) * bd.Box(2, 8, 6, align=ALIGN_BOTTOM)
            plate += at(x - sx * 3, y, PLATE_T) * bd.Box(8, 2, 6, align=ALIGN_BOTTOM)

    # rails for the ESP32 board
    ex, ey = ESP_POS
    for sy in (-1, 1):
        plate += at(ex, ey + sy * (ESP[1] / 2 + 1.3), PLATE_T) * bd.Box(ESP[0] - 5, 2, 6, align=ALIGN_BOTTOM)

    plate.label = "bottom_plate"
    plate.material = PRINT_MATERIAL
    return plate


@model
def lamp_ai_body():
    return body_shape()


@model
def lamp_ai_bottom_plate():
    return plate_shape()


def placeholder(shape: bd.Part, label: str, color: str) -> bd.Part:
    shape.label = label
    shape.color = color
    return shape


def group(label: str, children: list) -> bd.Compound:
    compound = bd.Compound(children=children)
    compound.label = label
    return compound


def head_direction() -> tuple[float, float, float]:
    """Unit vector from the head's rear end to its nose: forward (-Y), tilted nose-up."""
    a = math.radians(HEAD_TILT)
    return (0.0, -math.cos(a), math.sin(a))


def gooseneck_path() -> bd.Edge:
    """In the lamp's own frame: its post on the Z axis, the head reaching towards -Y."""
    lx, ly = 0.0, 0.0
    foot_top = H + LAMP_COLLAR_H + FOOT_H
    ex, ey, ez = GOOSE_END
    points = [
        (lx, ly, foot_top - 5),
        (lx, ly + 4, foot_top + 110),  # leans back a little, as in the photo
        (lx, ly - 8, ez - 45),
        (lx, (ly + ey) / 2 - 10, ez - 8),
        GOOSE_END,
    ]
    return bd.Spline(*points, tangents=[(0, 0, 1), head_direction()])


def lamp_parts() -> list:
    """The reused APEX APE-01LED: flared foot, smooth white gooseneck, flat oval head with its LED panel.

    Built in its own frame (post on the Z axis, head towards -Y), then turned LAMP_YAW and set on LAMP_POS.
    """
    lx, ly = 0.0, 0.0
    ceiling = H - TOP_T
    r = GOOSE_D / 2

    # threaded post through the lid, held by a nut under the boss; flared foot on the collar
    collar_top = H + LAMP_COLLAR_H
    post = at(lx, ly, ceiling - 14) * bd.Cylinder(r, collar_top - ceiling + 14 + 1, align=ALIGN_BOTTOM)
    foot = at(lx, ly, collar_top) * bd.Cone(LAMP_COLLAR_D / 2 - 1.5, FOOT_TOP_D / 2, FOOT_H, align=ALIGN_BOTTOM)
    nut_top = ceiling + 0.5 - 5.5
    nut = at(lx, ly, nut_top - 6) * bd.extrude(bd.RegularPolygon(9.5, 6) - bd.Circle(r + 0.2), 6)

    # smooth gooseneck (silicone-covered in the photo)
    path = gooseneck_path()
    tube = bd.sweep(bd.Plane(origin=path @ 0, z_dir=path % 0) * bd.Circle(FOOT_TOP_D / 2 - 1.5), path)
    neck = post + foot + tube

    # head: flat oval, top edge rounded, LED panel set into its underside
    head = bd.extrude(bd.Ellipse(HEAD_W / 2, HEAD_L / 2), HEAD_T)
    head = bd.fillet(head.edges().group_by(bd.Axis.Z)[-1], HEAD_T * 0.45)
    head = bd.fillet(head.edges().group_by(bd.Axis.Z)[0], 1.5)
    led_outline = at(0, -6, 0) * bd.Ellipse(HEAD_W / 2 - 8, HEAD_L / 2 - 18)  # clear of the neck socket
    head -= bd.extrude(led_outline, 1.0)
    led = bd.extrude(led_outline, 1.0)
    # local frame: head centred on X/Y, its mid-thickness at z=0, rear end at +Y; rotate nose-up
    rear = HEAD_L / 2 - HEAD_SOCKET
    tilt = bd.Location((0, 0, 0), (-HEAD_TILT, 0, 0))
    dx, dy, dz = head_direction()
    ex, ey, ez = GOOSE_END
    origin = (ex + dx * rear, ey + dy * rear, ez + dz * rear)  # centre lies ahead of the rear end
    place = at(*origin) * tilt * at(0, 0, -HEAD_T / 2)
    head, led = place * head, place * led

    seat = at(*LAMP_POS, 0) * bd.Location((0, 0, 0), (0, 0, LAMP_YAW))
    return [
        placeholder(seat * nut, "lock_nut", "#b0b3b8"),
        placeholder(seat * neck, "gooseneck", WHITE),
        placeholder(seat * head, "lamp_head", WHITE),
        placeholder(seat * led, "led_panel", "#fff6d8"),
    ]


def screen_parts() -> list:
    """MPI5001 module to its drawing, on the leaning front wall, and the plugs its side ports need."""
    front = front_frame(SCREEN_Z)
    gw, gh, gt = SCREEN_GLASS
    pw, ph, pt = SCREEN_PCB
    glass = at(0, gt / 2, 0) * bd.Box(gw, gt, gh)
    view = at(0, -0.01, SCREEN_VIEW_DZ) * bd.Box(SCREEN_VIEW[0], 0.02, SCREEN_VIEW[1])  # painted on the glass
    glass -= view
    pcb = at(0, gt + pt / 2, 0) * bd.Box(pw, pt, ph)
    hx, hz = SCREEN_HOLES[0] / 2, SCREEN_HOLES[1] / 2
    ear_h = (SCREEN_EAR_SPAN - ph) / 2 + 0.01
    for sx in (-1, 1):
        for sz in (-1, 1):
            ear = at(sx * hx, gt + pt / 2, sz * (ph / 2 + ear_h / 2 - 0.01)) * bd.Box(SCREEN_EAR_W, pt, ear_h)
            pcb += ear
            pcb -= bd.Location((sx * hx, gt - 1, sz * hz), (-90, 0, 0)) * bd.Cylinder(1.5, pt + 2, align=ALIGN_BOTTOM)
    back = SCREEN_TOTAL_DEPTH - gt - pt
    back_parts = at(0, gt + pt + 1.5, 0) * bd.Box(90, 3, 60)  # chips, FPC
    ports_y = gt + pt  # ports sit on the back of the PCB, at its +X edge
    edge = pw / 2
    for name, (w, h, depth) in {"hdmi": (15.0, 6.0, 12.0), "usb1": (8.0, 3.0, 6.0),
                                "usb2": (8.0, 3.0, 6.0), "earphone": (8.0, back, 8.0)}.items():
        back_parts += at(edge - depth / 2 + 1.0, ports_y + h / 2, SCREEN_PORTS_Z[name]) * bd.Box(depth, h, w)
    for z in SCREEN_BUTTONS_Z:
        back_parts += at(-edge + 2.5, ports_y + 1.5, z) * bd.Box(4.5, 3.0, 4.5)
    # plugs: a 90-degree HDMI adapter and a 90-degree micro USB plug (straight ones do not fit: ~17 mm to the wall)
    hdmi_plug = at(edge + 1.0 + 6.0, ports_y + 3.0, SCREEN_PORTS_Z["hdmi"]) * bd.Box(12.0, 6.0, 20.0) + at(
        edge + 1.0 + 6.0, ports_y + 6.0 + 7.0, SCREEN_PORTS_Z["hdmi"]) * bd.Box(12.0, 14.0, 20.0)
    usb_plug = at(edge + 1.0 + 4.5, ports_y + 1.5, SCREEN_PORTS_Z["usb1"]) * bd.Box(9.0, 3.0, 11.0) + at(
        edge + 1.0 + 4.5, ports_y + 3.0 + 6.0, SCREEN_PORTS_Z["usb1"]) * bd.Box(9.0, 12.0, 11.0)
    return [
        placeholder(front * glass, "screen_glass", "#0d0e10"),
        placeholder(front * pcb, "screen_pcb", "#1d3f8f"),
        placeholder(front * back_parts, "screen_parts", "#3a3d42"),
        placeholder(front * hdmi_plug, "hdmi_90deg_plug", "#202124"),
        placeholder(front * usb_plug, "microusb_90deg_plug", "#202124"),
    ]


def electronics_parts() -> list:
    ceiling = H - TOP_T
    parts = []

    px, py = PI_POS
    parts.append(placeholder(
        at(px, py, PLATE_T) * bd.fillet(bd.Box(*PI_CASE, align=ALIGN_BOTTOM).edges().filter_by(bd.Axis.Z), 4),
        "pi4_alu_case", "#9aa0a6"))
    ex, ey = ESP_POS
    parts.append(placeholder(at(ex, ey, PLATE_T) * bd.Box(*ESP, align=ALIGN_BOTTOM), "esp32", "#1f5f9e"))
    # reSpeaker Lite in the front frame: x across, y in from the wall, z up the leaning front
    front = front_frame(SCREEN_Z)
    y0 = MIC_GAP  # its underside
    mic = at(0, y0 + MIC[2] / 2, MIC_S) * bd.Box(MIC[0], MIC[2], MIC[1])
    mic += at(0, y0 + MIC[2] + 0.75, MIC_S) * bd.Box(MIC[0] - 10, 1.5, MIC[1] - 8)  # chips on top
    ex = MIC_PLUG_END * (MIC[0] / 2 - 7)
    mic += at(ex, y0 + MIC[2] + 3.25, MIC_S) * bd.Box(14, 6.5, 30)  # USB-C, 3.5 mm jack, JST: ~6.5 mm tall
    for sx in (-1, 1):
        mic += at(sx * MIC_SPACING / 2, y0 - 0.5, MIC_S) * bd.Box(3.5, 1.0, 2.7)  # the mics, underside
    parts.append(placeholder(front * mic, "respeaker_lite", "#2e7d32"))
    # straight USB-C plug, its socket taken to be by the upper long edge
    usb = at(MIC_PLUG_END * (MIC[0] / 2 + 12), y0 + MIC[2] + 1.6, MIC_S + MIC[1] / 2 - 7) * bd.Box(24, 7, 12)
    parts.append(placeholder(front * usb, "respeaker_usb_plug", "#202124"))

    parts += screen_parts()

    # Pi Camera V2 socket-up: the board spans 14.4 mm below the lens and 9.462 above it
    bw, bl, bt = CAM_BOARD
    hs, hh = CAM_HOUSING
    lens_to_far = bl - CAM_LENS_TO_SOCKET_EDGE
    cam = at(0, hh + bt / 2, (CAM_LENS_TO_SOCKET_EDGE - lens_to_far) / 2) * bd.Box(bw, bt, bl)
    cam += at(0, hh / 2, 0) * bd.Box(hs, hh, hs)
    sw, sd, sh = CAM_SOCKET
    cam += at(0, hh - sh / 2, CAM_LENS_TO_SOCKET_EDGE - sd / 2) * bd.Box(sw, sh, sd)
    parts.append(placeholder(camera_frame() * cam, "pi_camera_v2", "#388e3c"))

    dx, dz = DC_POS
    parts.append(placeholder(
        bd.Location((dx, back_y(dz + 5.5, inner=True) - 0.2, dz), (90, 0, 0)) * bd.Cylinder(5.5, 14, align=ALIGN_BOTTOM),
        "dc_jack_12v", "#111111"))
    rx, ry = DRIVER_POS
    parts.append(placeholder(at(rx, ry, PLATE_T) * bd.Box(*DRIVER, align=ALIGN_BOTTOM), "driver_buck", "#8d6e63"))
    for sx, side in ((-1, "speaker_left"), (1, "speaker_right")):
        n, _, _, p_in = speaker_frame(sx)
        # set 6 mm in from the wall: its rim clears the curved, leaning wall
        speaker = bd.Plane(origin=p_in - n * 6.0, z_dir=-n).location * bd.Cylinder(SPK_D / 2, SPK_DEPTH, align=ALIGN_BOTTOM)
        parts.append(placeholder(speaker, side, "#2b2d30"))
    return parts


@model
def lamp_ai_assembly():
    enclosure = [lamp_ai_body().shape, lamp_ai_bottom_plate().shape]
    return group("lamp_ai", [
        group("enclosure", enclosure),
        group("electronics", electronics_parts()),
        group("lamp", lamp_parts()),
    ])


@model
def lamp_ai_base():
    """The printed base alone: body and bottom plate, no lamp and no components."""
    return group("lamp_ai_base", [lamp_ai_body().shape, lamp_ai_bottom_plate().shape])


if __name__ == "__main__":
    lamp_ai_body()
    lamp_ai_bottom_plate()
    lamp_ai_base()
    lamp_ai_assembly()
