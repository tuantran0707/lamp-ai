"""Does the MPI5001 5" screen fit the body? Run: cad run src/check_screen.py"""

import build123d as bd
from cad.build123d import closest_points, leaves

from lamp_ai import SCREEN_VIEW, SCREEN_VIEW_DZ, SCREEN_Z, front_frame, lamp_ai_assembly


def find_part(tree, label):
    matches = [part for part in leaves(tree) if part.label == label]
    if len(matches) != 1:
        raise ValueError(f"Expected one part labelled {label!r}, found {len(matches)}")
    return matches[0]


kit = lamp_ai_assembly().shape
body = find_part(kit, "body")
glass = find_part(kit, "screen_glass")
pcb = find_part(kit, "screen_pcb")

# 1. the glass rests against the front wall's inner face, and the ear tabs on their bosses
glass_gap = closest_points(glass, body).distance
pcb_gap = closest_points(pcb, body).distance
print(f"glass to wall: {glass_gap:.3f} mm   ear tabs to bosses: {pcb_gap:.3f} mm")

# 2. nothing of the body covers the visible area: a slab over it, from the glass outwards
view = front_frame(SCREEN_Z) * bd.Location((0, -4, SCREEN_VIEW_DZ)) * bd.Box(SCREEN_VIEW[0], 8, SCREEN_VIEW[1])
covered = (body & view).volume if (body & view) else 0.0
print(f"body over the visible area: {covered:.3f} mm^3")

# 3. room for the 90-degree plugs on the right edge, and for the module's back
for label in ("hdmi_90deg_plug", "microusb_90deg_plug", "screen_parts"):
    print(f"{label} to body: {closest_points(find_part(kit, label), body).distance:.2f} mm")

assert glass_gap < 0.01, "glass does not reach the wall"
assert pcb_gap < 0.01, "ear tabs do not reach their bosses"
assert covered < 0.01, "the window cuts into the visible area"
print("OK: the screen seats against the wall, screws to its 4 bosses, and shows its whole visible area")
