"""Do the mics hear and the camera see through the body? Run: cad run src/check_sensors.py"""

import math

import build123d as bd
from cad.build123d import closest_points, leaves

from lamp_ai import (
    CAM_FOV, MIC_GAP, MIC_HOLE_D, MIC_S, MIC_SPACING, SCREEN_Z, camera_frame, front_frame,
    lamp_ai_assembly,
)

kit = lamp_ai_assembly().shape
parts = {part.label: part for part in leaves(kit)}
body = parts["body"]


def shared(a, b) -> float:
    common = a & b
    return common.volume if common else 0.0


# 1. each mic's sound path: a d1.5 rod from the mic's face straight out through its hole
front = front_frame(SCREEN_Z)
mic_ok = True
for sx in (-1, 1):
    rod = front * bd.Location((sx * MIC_SPACING / 2, MIC_GAP - 1.0, MIC_S), (90, 0, 0)) * bd.Cylinder(
        0.75, 10, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    blocked = shared(rod, body)
    print(f"mic {'left' if sx < 0 else 'right'}: sound path blocked {blocked:.3f} mm^3 (hole d{MIC_HOLE_D})")
    mic_ok &= blocked < 0.01
print(f"reSpeaker underside to wall: {MIC_GAP:.1f} mm (mics ~1 mm tall: ~1.5 mm left for the foam gasket)")

# 2. the camera's view: a pyramid of its field from the lens's front centre, 60 mm out along -y (camera frame)
cam = camera_frame()
look = (cam * bd.Location((0, -1, 0))).position - cam.position
elev = math.degrees(math.asin(look.Z / look.length))
yaw = math.degrees(math.atan2(look.X, -look.Y))
print(f"camera looks: yaw {yaw:.1f} deg (0 = straight ahead), {elev:.1f} deg above horizontal; "
      f"sees {elev - CAM_FOV[1] / 2:.1f} to {elev + CAM_FOV[1] / 2:.1f} deg up, +/-{CAM_FOV[0] / 2:.1f} deg across")
L = 60.0
hx, hz = L * math.tan(math.radians(CAM_FOV[0] / 2)), L * math.tan(math.radians(CAM_FOV[1] / 2))
xz = bd.Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
base = xz.offset(L) * bd.Rectangle(2 * hx, 2 * hz)
tip = xz.offset(0.01) * bd.Rectangle(0.02, 0.02)
view = cam * bd.loft([tip, base])
blocked = shared(view, body)
print(f"camera field of view blocked by the body: {blocked:.3f} mm^3")
camera_blocked = blocked

# 3. every component's clearance to the body
print("clearance to the body:")
for label in ("respeaker_lite", "respeaker_usb_plug", "pi_camera_v2", "screen_pcb", "screen_parts", "pi4_alu_case",
              "esp32", "driver_buck", "dc_jack_12v", "speaker_left", "speaker_right"):
    print(f"  {label:20s} {closest_points(parts[label], body).distance:6.2f} mm")
print(f"reSpeaker to camera: {closest_points(parts['respeaker_lite'], parts['pi_camera_v2']).distance:.2f} mm")
print(f"reSpeaker to screen PCB: {closest_points(parts['respeaker_lite'], parts['screen_pcb']).distance:.2f} mm")

assert mic_ok, "a mic's sound path is blocked"
assert camera_blocked < 0.01, "the body cuts into the camera's view"
print("OK: both mics face open holes, the camera sees past the body")
