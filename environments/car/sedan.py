"""Sam's family sedan — detailed procedural exterior/interior, doors, lights and driving.

Local car space: +Y forward, +X right (passenger), +Z up. Driver seat is at -X.
The same vehicle object persists through all six story scenes.
"""

import math

from panda3d.core import (
    Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter,
    PerspectiveLens, PointLight, Spotlight, TransparencyAttrib, Vec3,
)

from tools.procedural_mesh import MeshBuilder, make_boxmb
from tools.asset_pipeline import load_model_or_none

C_BODY = (0.105, 0.125, 0.165, 1.0)
C_BODY_DARK = (0.065, 0.075, 0.10, 1.0)
C_TRIM = (0.035, 0.035, 0.04, 1.0)
C_CHROME = (0.50, 0.52, 0.55, 1.0)
C_INTERIOR = (0.085, 0.085, 0.095, 1.0)
C_SEAT = (0.115, 0.11, 0.11, 1.0)
C_SEAT_INLAY = (0.16, 0.15, 0.14, 1.0)
C_TYRE = (0.03, 0.03, 0.033, 1.0)
C_RIM = (0.42, 0.44, 0.47, 1.0)
C_GAUGE = (0.16, 0.48, 0.42, 1.0)
C_TAILLIGHT = (0.72, 0.06, 0.05, 1.0)
C_BRAKE = (1.0, 0.12, 0.08, 1.0)
C_HEADLIGHT_LENS = (0.98, 0.94, 0.80, 1.0)
C_GLASS = (0.32, 0.40, 0.48, 1.0)


class SedanVehicle:
    def __init__(self, parent, pos=(-4.0, -52.0, 0.0), heading=0.0, loader=None):
        self.parent = parent
        self.loader = loader
        self.root = parent.attachNewNode("sam_sedan")
        self.root.setPos(*pos)
        self.root.setH(heading)
        self.speed = 0.0
        self.max_forward_speed = 21.0
        self.max_reverse_speed = 7.0
        self.forward_acceleration = 13.0
        self.braking_deceleration = 22.0
        self.headlights_enabled = True
        self.graphics_quality = 1
        self.cabin_light_enabled = True
        self.garage_door = None       # set by StoryDirector so the car cannot clip a closed shutter
        self.occupied = False
        self.doors_open = {"driver": 0.0, "passenger": 0.0}   # 0 closed .. 1 open
        self._door_target = {"driver": 0.0, "passenger": 0.0}
        self.trunk_open = False
        self.trunk_angle = 0.0
        self._trunk_target = 0.0
        self._headlights = []
        self._cabin_light_np = None
        self._dome_lens = None
        self._brake_lenses = []
        self._tail_lenses = []
        self._wheel_spin = 0.0
        self._steer_angle = 0.0
        self._body_roll = 0.0
        self._braking = False
        self._audio = None
        self._handbrake_light = None
        self._supplied_model = None
        self._glb_steering_wheel = None
        self._glb_steering_base_r = 0.0
        self._procedural_visual_nodes = []
        self._glb_overlap_visual_nodes = []
        self._procedural_exterior_nodes = []
        self._cargo_visual = None
        self._build()

    # ------------------------------------------------------------------ construction
    def _build(self):
        mb = MeshBuilder()
        # ---- lower body shell (fixed parts) ----
        mb.box((0.0, 0.0, 0.44), (1.80, 4.34, 0.24), C_BODY_DARK)                       # floor pan
        mb.box((0.0, 1.58, 0.70), (1.80, 1.24, 0.30), C_BODY)                           # hood
        mb.box((0.0, 2.16, 0.76), (1.72, 0.20, 0.18), C_BODY, p=-6.0)                   # nose slope
        mb.box((0.0, 2.28, 0.50), (1.84, 0.22, 0.28), C_BODY_DARK)                      # front bumper
        mb.box((0.0, 2.37, 0.52), (0.92, 0.04, 0.14), C_TRIM)                           # grille
        mb.box((0.0, -2.25, 0.50), (1.84, 0.20, 0.28), C_BODY_DARK)                     # rear bumper
        mb.box((0.0, 0.94, 0.78), (1.82, 0.20, 0.42), C_BODY)                           # cowl / firewall
        # rear quarter panels + fixed rocker
        for sx in (-1.0, 1.0):
            mb.box((sx * 0.90, -1.30, 0.77), (0.08, 1.62, 0.42), C_BODY)
            mb.box((sx * 0.92, 0.30, 0.43), (0.06, 3.10, 0.12), C_BODY_DARK)
            # wheel arch flares
            for wy in (1.36, -1.34):
                mb.box((sx * 0.925, wy, 0.70), (0.04, 0.86, 0.10), C_BODY_DARK)
                mb.box((sx * 0.925, wy, 0.42), (0.035, 0.88, 0.42), C_TYRE)
        # roof + pillars
        mb.box((0.0, -0.34, 1.47), (1.60, 1.94, 0.075), C_BODY, top_color=(0.13, 0.15, 0.19, 1.0))
        mb.box((0.0, -0.34, 1.425), (1.46, 1.80, 0.04), (0.15, 0.145, 0.14, 1.0))      # headliner
        for sx in (-1.0, 1.0):
            # A pillar (slanted), B pillar, C pillar
            mb.limb((sx * 0.81, 0.90, 0.99), (sx * 0.74, 0.64, 1.44), 0.040, 0.032, C_BODY_DARK, segments=6)
            mb.limb((sx * 0.815, -0.30, 0.99), (sx * 0.80, -0.30, 1.44), 0.045, 0.040, C_BODY_DARK, segments=6)
            mb.limb((sx * 0.815, -1.32, 0.99), (sx * 0.78, -1.20, 1.44), 0.060, 0.045, C_BODY, segments=6)
            # roof rail
            mb.limb((sx * 0.74, 0.66, 1.435), (sx * 0.78, -1.22, 1.435), 0.035, 0.035, C_BODY_DARK, segments=6)
            # beltline trim
            mb.limb((sx * 0.86, 0.90, 0.99), (sx * 0.86, -1.90, 0.99), 0.025, 0.025, C_CHROME, segments=5)
            # door handles (rear fixed, front on doors)
            mb.box((sx * 0.965, -0.95, 0.90), (0.03, 0.14, 0.035), C_CHROME)
            # side mirrors outside the front doors (attached to doors below)
        # headlight lenses, tail lights, plates
        for sx in (-0.66, 0.66):
            mb.box((sx, 2.385, 0.72), (0.30, 0.04, 0.13), C_HEADLIGHT_LENS)
            mb.box((sx, -2.345, 0.78), (0.34, 0.04, 0.12), C_TAILLIGHT)
        mb.box((0.0, 2.395, 0.47), (0.42, 0.025, 0.11), (0.80, 0.80, 0.76, 1.0))
        mb.box((0.0, -2.355, 0.56), (0.42, 0.025, 0.11), (0.78, 0.78, 0.74, 1.0))
        # antenna
        mb.limb((0.55, -1.45, 1.48), (0.55, -1.65, 2.05), 0.008, 0.004, C_TRIM, segments=4)

        # ---- interior (all inside root) ----
        mb.box((0.0, 0.74, 0.92), (1.66, 0.40, 0.12), C_INTERIOR)                      # dashboard top
        mb.box((0.0, 0.89, 0.80), (1.66, 0.14, 0.34), (0.06, 0.06, 0.07, 1.0))         # dash face
        mb.box((0.0, 0.66, 1.00), (1.60, 0.08, 0.05), (0.10, 0.10, 0.11, 1.0))         # dash cowl lip
        mb.box((-0.42, 0.82, 1.00), (0.36, 0.10, 0.06), (0.04, 0.04, 0.045, 1.0))      # gauge hood
        mb.box((0.0, 0.12, 0.50), (0.20, 1.20, 0.26), (0.06, 0.06, 0.07, 1.0))         # centre console
        mb.box((0.0, -0.05, 0.68), (0.18, 0.48, 0.09), (0.10, 0.10, 0.11, 1.0))        # armrest
        mb.limb((0.0, 0.35, 0.63), (0.0, 0.30, 0.80), 0.012, 0.012, C_CHROME, segments=5)  # gear lever
        mb.sphere((0.0, 0.30, 0.82), 0.032, C_TRIM, segments=8, rings=5)
        # seats
        for sx in (-0.42, 0.42):
            mb.box((sx, -0.06, 0.60), (0.52, 0.56, 0.14), C_SEAT)
            mb.box((sx, -0.07, 0.675), (0.42, 0.44, 0.03), C_SEAT_INLAY)
            mb.box((sx, -0.36, 0.94), (0.50, 0.14, 0.62), C_SEAT, p=-12.0)
            mb.box((sx, -0.33, 0.95), (0.36, 0.03, 0.44), C_SEAT_INLAY, p=-12.0)
            mb.box((sx, -0.45, 1.33), (0.26, 0.11, 0.20), C_SEAT, p=-8.0)
        # rear bench hint + parcel shelf
        mb.box((0.0, -1.02, 0.72), (1.46, 0.46, 0.14), C_SEAT)
        mb.box((0.0, -1.30, 0.98), (1.46, 0.14, 0.52), C_SEAT, p=-10.0)
        mb.box((0.0, -1.52, 1.08), (1.40, 0.36, 0.05), (0.07, 0.07, 0.075, 1.0))
        # floor carpet + mats
        mb.box((0.0, -0.15, 0.40), (1.66, 2.10, 0.05), (0.055, 0.05, 0.05, 1.0))
        # rear-view mirror
        mb.box((0.0, 0.66, 1.37), (0.27, 0.035, 0.07), C_TRIM)
        mb.limb((0.0, 0.66, 1.40), (0.0, 0.62, 1.425), 0.012, 0.012, C_TRIM, segments=4)
        # dome fixture housing (lens separate)
        mb.box((0.0, 0.05, 1.415), (0.30, 0.20, 0.03), (0.12, 0.12, 0.12, 1.0))
        body_np = mb.build("sedan_shell", self.root)
        body_np.setName("sedan_shell")
        self._procedural_exterior_nodes.append(body_np)

        # Rear cargo cavity and a separate hinged trunk lid.
        cargo = MeshBuilder()
        cargo.box((0.0, -1.68, 0.55), (1.50, 0.88, 0.10), C_TRIM)
        cargo.box((-0.73, -1.68, 0.67), (0.08, 0.84, 0.28), C_INTERIOR)
        cargo.box((0.73, -1.68, 0.67), (0.08, 0.84, 0.28), C_INTERIOR)
        cargo.box((0.0, -1.25, 0.67), (1.40, 0.08, 0.28), C_INTERIOR)
        cargo.box((0.0, -2.08, 0.67), (1.40, 0.08, 0.28), C_INTERIOR)
        self._cargo_visual = cargo.build("trunk_cargo_well", self.root)
        self._procedural_visual_nodes.append(self._cargo_visual)

        self.trunk_hinge = self.root.attachNewNode("trunk_lid_hinge")
        self._procedural_exterior_nodes.append(self.trunk_hinge)
        # The boot lid hinges beside the rear window and opens upward from the
        # bumper edge, rather than pivoting at the back of the car.
        self.trunk_hinge.setPos(0.0, -1.24, 0.77)
        lid = MeshBuilder()
        lid.box((0.0, -0.43, 0.0), (1.76, 0.92, 0.24), C_BODY)
        lid.box((0.0, -0.43, -0.125), (1.48, 0.68, 0.025), C_INTERIOR)
        lid.limb((-0.82, -0.08, -0.01), (-0.82, -0.69, -0.01), 0.022, 0.022, C_BODY_DARK, segments=5)
        lid.limb((0.82, -0.08, -0.01), (0.82, -0.69, -0.01), 0.022, 0.022, C_BODY_DARK, segments=5)
        lid.build("trunk_lid_mesh", self.trunk_hinge)

        self.trunk_groceries = self.root.attachNewNode("trunk_groceries")
        groceries = MeshBuilder()
        paper = (0.48, 0.30, 0.15, 1.0)
        groceries.box((-0.34, -1.72, 0.68), (0.38, 0.34, 0.20), paper)
        groceries.box((0.27, -1.70, 0.68), (0.38, 0.34, 0.20), (0.53, 0.35, 0.19, 1.0))
        groceries.sphere((-0.37, -1.72, 0.79), 0.075, (0.63, 0.15, 0.10, 1.0), segments=8, rings=5)
        groceries.sphere((0.23, -1.68, 0.79), 0.07, (0.28, 0.46, 0.16, 1.0), segments=8, rings=5)
        groceries.sphere((0.33, -1.74, 0.78), 0.06, (0.78, 0.55, 0.12, 1.0), segments=8, rings=5)
        groceries.build("trunk_grocery_bags", self.trunk_groceries)
        self.trunk_groceries.hide()

        # ---- front doors (hinged nodes) ----
        self.door_nodes = {}
        for side, key in ((-1.0, "driver"), (1.0, "passenger")):
            hinge = self.root.attachNewNode(f"car_door_{key}_hinge")
            hinge.setPos(side * 0.915, 0.88, 0.0)
            dmb = MeshBuilder()
            dmb.box((0.0, -0.57, 0.71), (0.07, 1.14, 0.56), C_BODY)                   # outer skin
            dmb.box((-side * 0.045, -0.57, 0.74), (0.03, 1.04, 0.44), (0.16, 0.15, 0.14, 1.0))  # inner card
            dmb.box((-side * 0.07, -0.35, 0.80), (0.04, 0.34, 0.06), C_TRIM)           # armrest
            dmb.box((-side * 0.075, -0.18, 0.92), (0.03, 0.10, 0.035), C_CHROME)       # inner handle
            dmb.box((side * 0.04, -0.95, 0.92), (0.035, 0.14, 0.035), C_CHROME)        # outer handle
            dmb.limb((0.0, -0.04, 0.98), (-side * 0.04, -0.06, 1.44), 0.035, 0.030, C_BODY_DARK, segments=6)
            dmb.limb((-side * 0.04, -0.06, 1.44), (-side * 0.06, -1.10, 1.44), 0.028, 0.028, C_BODY_DARK, segments=5)
            dmb.limb((0.0, -1.12, 0.98), (-side * 0.05, -1.10, 1.44), 0.035, 0.030, C_BODY_DARK, segments=6)
            dmb.box((-side * 0.05, -0.10, 1.18), (0.02, 0.42, 0.40), (0.06, 0.08, 0.10, 1.0))  # glass hint tinted
            dmb.limb((side * 0.08, 0.04, 0.98), (side * 0.22, 0.10, 1.00), 0.022, 0.02, C_BODY_DARK, segments=5)
            dmb.box((side * 0.24, 0.10, 1.02), (0.16, 0.07, 0.10), C_BODY)
            dmb.build(f"car_door_{key}_mesh", hinge)
            self.door_nodes[key] = hinge
            self._procedural_exterior_nodes.append(hinge)

        # ---- steering wheel (rotates with steering input) ----
        self.steer_pivot = self.root.attachNewNode("steering_pivot")
        self.steer_pivot.setPos(-0.42, 0.60, 0.955)
        self.steer_pivot.setP(-38.0)
        smb = MeshBuilder()
        ring_r, ring_seg = 0.165, 14
        for i in range(ring_seg):
            a0, a1 = 2 * math.pi * i / ring_seg, 2 * math.pi * (i + 1) / ring_seg
            smb.limb((ring_r * math.cos(a0), 0, ring_r * math.sin(a0)), (ring_r * math.cos(a1), 0, ring_r * math.sin(a1)), 0.020, 0.020, C_TRIM, segments=5)
        for ang in (0.0, 120.0, 240.0):
            a = math.radians(ang + 90.0)
            smb.limb((0, 0, 0), (ring_r * math.cos(a), 0, ring_r * math.sin(a)), 0.024, 0.018, (0.07, 0.07, 0.075, 1.0), segments=5)
        smb.cylinder((0.0, 0.015, 0.0), 0.055, 0.055, 0.04, 10, (0.10, 0.10, 0.11, 1.0), p=90)
        smb.cylinder((0.0, 0.035, 0.0), 0.028, 0.028, 0.015, 8, C_CHROME, p=90)
        smb.build("steering_wheel_mesh", self.steer_pivot)
        self.steer_pivot.setR(0.0)
        self._procedural_visual_nodes.append(self.steer_pivot)
        self._glb_overlap_visual_nodes.append(self.steer_pivot)
        # steering column
        col = MeshBuilder()
        col.limb((0.0, 0.0, 0.98), (0.0, 0.0, 0.98), 0.0, 0.0, C_TRIM)
        steering_column = make_boxmb(self.root, "steering_column", (-0.42, 0.68, 0.92), (0.07, 0.26, 0.07), C_TRIM, p=-30.0)
        self._procedural_visual_nodes.append(steering_column)
        self._glb_overlap_visual_nodes.append(steering_column)

        # ---- wheels ----
        self.wheel_spin_nodes = []
        self.wheel_steer_nodes = []
        for name, wx, wy, front in (("fl", -0.86, 1.36, True), ("fr", 0.86, 1.36, True), ("rl", -0.86, -1.34, False), ("rr", 0.86, -1.34, False)):
            pivot = self.root.attachNewNode(f"wheel_pivot_{name}")
            pivot.setPos(wx, wy, 0.34)
            wmb = MeshBuilder()
            width = 0.24
            wmb.cylinder((0.0, -width * 0.5, 0.0), 0.34, 0.34, width, 16, C_TYRE, p=-90, caps=True)
            wmb.cylinder((0.0, -width * 0.5 - 0.005, 0.0), 0.20, 0.20, width + 0.01, 12, C_RIM, p=-90, caps=True)
            # five spokes so spin reads visually
            for k in range(5):
                a = 2 * math.pi * k / 5
                wmb.box((0.0, 0.0, 0.0), (width + 0.03, 0.05, 0.36), (0.20, 0.21, 0.23, 1.0), r=math.degrees(a))
            wnb = wmb.build(f"wheel_mesh_{name}", pivot)
            wnb.setP(0.0)
            self.wheel_steer_nodes.append((pivot, front))
            self.wheel_spin_nodes.append(wnb)
            self._procedural_exterior_nodes.append(pivot)

        # ---- emissive details ----
        self._gauge = make_boxmb(self.root, "dash_gauges", (-0.42, 0.785, 1.005), (0.28, 0.02, 0.055), C_GAUGE, light_off=True)
        self._center_screen = make_boxmb(self.root, "dash_screen", (0.0, 0.82, 0.97), (0.22, 0.016, 0.10), (0.10, 0.20, 0.26, 1.0), light_off=True)
        self._procedural_visual_nodes.extend((self._gauge, self._center_screen))
        for sx in (-0.66, 0.66):
            tail = make_boxmb(self.root, f"tail_glow_{sx}", (sx, -2.372, 0.78), (0.30, 0.02, 0.09), C_TAILLIGHT, light_off=True)
            self._tail_lenses.append(tail)
            self._procedural_visual_nodes.append(tail)
            brk = make_boxmb(self.root, f"brake_glow_{sx}", (sx, -2.380, 0.78), (0.20, 0.02, 0.06), C_BRAKE, light_off=True)
            brk.hide()
            self._brake_lenses.append(brk)
            self._procedural_visual_nodes.append(brk)
            self._procedural_visual_nodes.append(make_boxmb(self.root, f"head_glow_{sx}", (sx, 2.395, 0.72), (0.26, 0.02, 0.10), C_HEADLIGHT_LENS, light_off=True))

        # dome light lens + point light
        self._dome_lens = make_boxmb(self.root, "dome_light_lens", (0.0, 0.05, 1.392), (0.20, 0.12, 0.018), (1.0, 0.90, 0.68, 1.0), light_off=True)
        self._procedural_visual_nodes.append(self._dome_lens)
        cabin = PointLight("car_cabin_light")
        cabin.setColor((1.15, 0.96, 0.72, 1.0))
        cabin.setAttenuation((1.0, 0.32, 0.12))
        self._cabin_light_np = self.root.attachNewNode(cabin)
        self._cabin_light_np.setPos(0.0, 0.05, 1.30)
        if self.cabin_light_enabled:
            self.root.setLight(self._cabin_light_np)

        # dual headlights
        for name, lx in (("headlight_l", -0.66), ("headlight_r", 0.66)):
            spot = Spotlight(name)
            spot.setColor((5.2, 4.9, 4.35, 1.0))
            spot.setAttenuation((1.0, 0.008, 0.0008))
            spot.setExponent(8.0)
            lens = PerspectiveLens()
            lens.setFov(62.0)
            lens.setNearFar(0.35, 95.0)
            spot.setLens(lens)
            np = self.root.attachNewNode(spot)
            np.setPos(lx, 2.42, 0.74)
            np.setHpr(0.0, -4.0, 0.0)
            np.node().setShadowCaster(True, 512, 512)
            self.parent.setLight(np)
            self._headlights.append(np)

        # A single pane follows the A pillars from the cowl to the roof.
        # Explicit corners keep the glass aligned with the tapered cabin.
        glass_data = GeomVertexData("windshield", GeomVertexFormat.getV3(), Geom.UHStatic)
        vertices = GeomVertexWriter(glass_data, "vertex")
        for corner in ((-.81, .90, .99), (.81, .90, .99),
                       (.74, .64, 1.44), (-.74, .64, 1.44)):
            vertices.addData3(*corner)
        triangles = GeomTriangles(Geom.UHStatic)
        triangles.addVertices(0, 1, 2)
        triangles.addVertices(0, 2, 3)
        triangles.closePrimitive()
        glass_geom = Geom(glass_data)
        glass_geom.addPrimitive(triangles)
        glass_node = GeomNode("windshield")
        glass_node.addGeom(glass_geom)
        wind = self.root.attachNewNode(glass_node)
        wind.setColor(.32, .40, .48, .10)
        wind.setTransparency(TransparencyAttrib.MAlpha)
        wind.setDepthWrite(False)
        wind.setTwoSided(True)
        wind.setBin("transparent", 10)
        wind.setLightOff()
        self.glass_nodes = [wind]
        self._procedural_visual_nodes.append(wind)
        self._glb_overlap_visual_nodes.append(wind)

        # anchors
        self.driver_eye_anchor = self.root.attachNewNode("driver_eye_anchor")
        self.driver_eye_anchor.setPos(-0.36, -0.02, 1.255)
        self.passenger_eye_anchor = self.root.attachNewNode("passenger_eye_anchor")
        self.passenger_eye_anchor.setPos(0.42, -0.02, 1.23)
        self.passenger_anchor = self.root.attachNewNode("passenger_seat_anchor")
        self.passenger_anchor.setPos(0.42, -0.10, 0.66)
        self.driver_seat_anchor = self.root.attachNewNode("driver_seat_anchor")
        # 6twelve_car3 runtime bounds place the driver seat at x=-0.36,
        # longitudinal center y=-0.32; align the seated actor to that cushion.
        self.driver_seat_anchor.setPos(-0.36, -0.32, 0.56)
        self.cabin_center = self.root.attachNewNode("cabin_center")
        self.cabin_center.setPos(0.0, 0.0, 1.05)
        self._apply_doors()
        self._install_supplied_model()

    def _install_supplied_model(self):
        if self.loader is None:
            return
        model = load_model_or_none(self.loader, "assets/models/vehicles/6twelve_car3.glb")
        if model is None:
            print("[Car] Supplied Mercedes model unavailable; keeping procedural sedan.")
            return
        model.reparentTo(self.root)
        # The GLB is authored Y-up with the car's nose along -X. Convert it to
        # the game's Z-up, +Y-forward vehicle coordinates without mirroring the
        # car relative to the procedural body, doors, lights or story actors.
        # GLB +Y is up. Panda's +Z is up, so positive pitch maps the source
        # vertical axis upward; negative pitch inverted the body and lifted
        # the wheels into the driver's view.
        model.setHpr(90.0, 90.0, 0.0)
        bounds = model.getTightBounds(self.root)
        if bounds is not None:
            lo, hi = bounds
            center_x, center_y = (lo.x + hi.x) * 0.5, (lo.y + hi.y) * 0.5
            model.setPos(self.root, -center_x, -center_y, -lo.z)
        model.setName("supplied_6twelve_car3")
        self._supplied_model = model
        steering = model.find("**/W123i_SteeringWheel_13")
        if not steering.isEmpty():
            self._glb_steering_wheel = steering
            self._glb_steering_base_r = steering.getR()
            print("[CAR-DIAG] GLB steering node bound:", steering.getName(),
                  "base HPR", self._fmt_vec(steering.getHpr()))
        self.set_graphics_quality(self.graphics_quality)
        self.log_model_diagnostics()

    @staticmethod
    def _fmt_vec(v):
        return f"({v.x:.3f}, {v.y:.3f}, {v.z:.3f})"

    def log_model_diagnostics(self):
        """Print loaded GLB transforms and component bounds for visual triage."""
        model = self._supplied_model
        if model is None or model.isEmpty():
            print("[CAR-DIAG] supplied GLB unavailable")
            return
        print("[CAR-DIAG] GLB root local pos", self._fmt_vec(model.getPos(self.root)),
              "HPR", self._fmt_vec(model.getHpr(self.root)), "scale", self._fmt_vec(model.getScale(self.root)))
        bounds = model.getTightBounds(self.root)
        if bounds:
            lo, hi = bounds
            print("[CAR-DIAG] GLB bounds car-local min", self._fmt_vec(lo), "max", self._fmt_vec(hi))
        else:
            print("[CAR-DIAG] GLB bounds unavailable")
        for name in ("W123i_Body_0", "W123i_Wheel_FR_2", "W123i_Wheel_FL_3",
                     "W123i_Wheel_RR_4", "W123i_Wheel_RL_5", "W123i_SteeringWheel_13",
                     "W123i_Seat_7", "W123i_Dash_10", "W123i_DashTop_12", "W123i_Shell_11", "Object_5"):
            node = model.find(f"**/{name}")
            if node.isEmpty():
                print(f"[CAR-DIAG] node {name}: NOT FOUND")
                continue
            b = node.getTightBounds(self.root)
            if b:
                print(f"[CAR-DIAG] node {name}: pos={self._fmt_vec(node.getPos(self.root))} "
                      f"hpr={self._fmt_vec(node.getHpr(self.root))} "
                      f"bounds={self._fmt_vec(b[0])}..{self._fmt_vec(b[1])}")
            else:
                print(f"[CAR-DIAG] node {name}: bounds unavailable")
        print("[CAR-DIAG] graphics quality", self.graphics_quality,
              "GLB visible", model.isHidden() is False,
              "procedural overlapping visuals", [(n.getName(), not n.isHidden()) for n in self._glb_overlap_visual_nodes])

    # ------------------------------------------------------------------ doors & lights
    def set_glass_visible(self, visible: bool):
        for g in self.glass_nodes:
            if visible:
                g.show()
            else:
                g.hide()

    def set_door(self, which: str, open_: bool):
        self._door_target[which] = 1.0 if open_ else 0.0

    def _apply_doors(self):
        for side, key in ((-1.0, "driver"), (1.0, "passenger")):
            node = self.door_nodes.get(key)
            if node is not None:
                node.setH(side * 62.0 * self.doors_open[key])

    def get_trunk_world(self) -> Vec3:
        return self.parent.getRelativePoint(self.root, Vec3(0.0, -2.28, 0.79))

    def set_trunk_open(self, open_: bool):
        self.trunk_open = bool(open_)
        self._trunk_target = 1.0 if self.trunk_open else 0.0
        self._sync_model_trunk_fallback()

    def _sync_model_trunk_fallback(self):
        if self._supplied_model is None or self.graphics_quality == 0:
            return
        show_opening = self.trunk_open or self.trunk_angle > 0.5
        if show_opening:
            self.trunk_hinge.show()
            self._cargo_visual.show()
        else:
            self.trunk_hinge.hide()
            self._cargo_visual.hide()

    def set_trunk_groceries_visible(self, visible: bool):
        if visible:
            self.trunk_groceries.show()
        else:
            self.trunk_groceries.hide()

    def update_trunk(self, dt: float):
        target = 72.0 * self._trunk_target
        step = 115.0 * max(0.0, dt)
        if abs(target - self.trunk_angle) > 0.05:
            delta = max(-step, min(step, target - self.trunk_angle))
            self.trunk_angle += delta
            self.trunk_hinge.setP(-self.trunk_angle)
            self._sync_model_trunk_fallback()

    def toggle_cabin_light(self) -> bool:
        self.cabin_light_enabled = not self.cabin_light_enabled
        if self._cabin_light_np is not None:
            if self.cabin_light_enabled:
                self.root.setLight(self._cabin_light_np)
            else:
                self.root.clearLight(self._cabin_light_np)
        if self._dome_lens is not None:
            self._dome_lens.setColor(*((1.0, 0.90, 0.68, 1.0) if self.cabin_light_enabled else (0.12, 0.11, 0.10, 1.0)))
        return self.cabin_light_enabled

    def toggle_headlights(self) -> bool:
        return self.set_headlights(not self.headlights_enabled)

    def set_headlights(self, on: bool) -> bool:
        """Set both headlight beams and keep their render state in sync."""
        self.headlights_enabled = bool(on)
        for np in self._headlights:
            if self.headlights_enabled:
                if self.graphics_quality == 0:
                    np.node().setShadowCaster(False)
                else:
                    size = 512 if self.graphics_quality == 1 else 1024
                    np.node().setShadowCaster(True, size, size)
                self.parent.setLight(np)
            else:
                np.node().setShadowCaster(False)
                self.parent.clearLight(np)
        return self.headlights_enabled

    def set_graphics_quality(self, quality: int):
        self.graphics_quality = max(0, min(2, int(quality)))
        use_supplied_model = self._supplied_model is not None and self.graphics_quality > 0
        if self._supplied_model is not None:
            if use_supplied_model:
                self._supplied_model.show()
            else:
                self._supplied_model.hide()
        for node in self._procedural_exterior_nodes:
            if use_supplied_model:
                node.hide()
            else:
                node.show()
        for node in self._procedural_visual_nodes:
            if node is None or node.isEmpty():
                continue
            node.show()
        for node in self._glb_overlap_visual_nodes:
            if use_supplied_model:
                node.hide()
            else:
                node.show()
        self._sync_model_trunk_fallback()
        for np in self._headlights:
            if self.headlights_enabled and self.graphics_quality > 0:
                size = 512 if self.graphics_quality == 1 else 1024
                np.node().setShadowCaster(True, size, size)
            else:
                np.node().setShadowCaster(False)

    def set_cabin_light(self, on: bool):
        if on != self.cabin_light_enabled:
            self.toggle_cabin_light()

    # ------------------------------------------------------------------ driving
    def _garage_open(self) -> bool:
        gd = self.garage_door
        if gd is None:
            return False
        return gd.is_open or gd.progress > 0.72

    def _allowed(self, x: float, y: float, old_x: float, old_y: float) -> bool:
        from environments.world.world_roads import forest_road_center_x
        # residential / forest road corridor
        rc = forest_road_center_x(y)
        if -600.0 <= y <= 72.0 and abs(x - rc) <= 3.30:
            return True
        # our driveway corridor into the garage
        if 4.88 <= y <= 6.92 and -12.0 <= x <= 0.0:
            if x >= -7.40:
                return True
            if x >= -3.10 or (4.88 <= old_y <= 6.92):
                # crossing / inside garage requires the overhead shutter to be open, unless already inside
                return self._garage_open() or old_x < -7.6
        return False

    def drive(self, forward_input: float, steer_input: float, dt: float):
        """Kinematic drive with braking, coasting, steering and road/garage constraints."""
        self._braking = False
        if forward_input > 0.01:
            self.speed = min(self.max_forward_speed, self.speed + self.forward_acceleration * dt)
        elif forward_input < -0.01:
            if self.speed > 0.0:
                self.speed = max(0.0, self.speed - self.braking_deceleration * dt)
                self._braking = True
            else:
                self.speed = max(-self.max_reverse_speed, self.speed - 7.0 * dt)
        else:
            drag = 3.2 * dt
            if self.speed > 0.0:
                self.speed = max(0.0, self.speed - drag)
            elif self.speed < 0.0:
                self.speed = min(0.0, self.speed + drag)

        steer_target = steer_input * 28.0
        self._steer_angle += (steer_target - self._steer_angle) * min(1.0, dt * 5.5)
        if abs(steer_input) > 0.01 and abs(self.speed) > 0.05:
            # A bicycle-style yaw rate keeps low-speed manoeuvres useful while
            # reducing sudden heading changes as speed rises.
            speed_factor = min(1.0, abs(self.speed) / 5.0)
            yaw_rate = 34.0 * speed_factor * (1.0 - 0.48 * min(1.0, abs(self.speed) / 18.0))
            self.root.setH(self.root.getH() - steer_input * yaw_rate * dt * (1.0 if self.speed > 0 else -1.0))

        rad = math.radians(self.root.getH())
        dx = -math.sin(rad) * self.speed * dt
        dy = math.cos(rad) * self.speed * dt
        old_x, old_y = self.root.getX(), self.root.getY()
        nx, ny = old_x + dx, old_y + dy
        if self._allowed(nx, ny, old_x, old_y):
            self.root.setPos(nx, ny, self.root.getZ())
        elif self._allowed(nx, old_y, old_x, old_y):
            self.root.setPos(nx, old_y, self.root.getZ())
            self.speed *= 0.94
        elif self._allowed(old_x, ny, old_x, old_y):
            self.root.setPos(old_x, ny, self.root.getZ())
            self.speed *= 0.9
        else:
            self.speed *= 0.35

        roll_target = -steer_input * min(2.0, abs(self.speed) * 0.10)
        self._body_roll += (roll_target - self._body_roll) * min(1.0, dt * 2.5)
        self._update_visuals(dt)

    def auto_drive(self, target_speed: float, dt: float, steer: float = 0.0, along_road: bool = True):
        """Scripted drive used when Maya takes the wheel in the escape ending."""
        self.speed += max(-self.braking_deceleration * dt, min(self.forward_acceleration * dt, target_speed - self.speed))
        if along_road:
            from environments.world.world_roads import forest_road_center_x
            rad = math.radians(self.root.getH())
            new_y = min(72.0, self.root.getY() + math.cos(rad) * self.speed * dt)
            road_x = forest_road_center_x(new_y)
            # gently steer back toward lane centre
            desired_h = math.degrees(math.atan2(-(road_x - self.root.getX()), max(0.1, new_y - self.root.getY())))
            diff = (desired_h - self.root.getH() + 180.0) % 360.0 - 180.0
            self.root.setH(self.root.getH() + max(-60.0 * dt, min(60.0 * dt, diff * dt * 2.0)))
            self.root.setPos(road_x, new_y, self.root.getZ())
            self._steer_angle += (max(-20.0, min(20.0, diff)) - self._steer_angle) * min(1.0, dt * 5.0)
        else:
            rad = math.radians(self.root.getH())
            self.root.setPos(self.root.getX() - math.sin(rad) * self.speed * dt, self.root.getY() + math.cos(rad) * self.speed * dt, self.root.getZ())
        self._update_visuals(dt)

    def _update_visuals(self, dt: float):
        self.root.setR(self._body_roll)
        # doors
        for key, target in self._door_target.items():
            cur = self.doors_open[key]
            if abs(cur - target) > 0.005:
                step = dt * 3.2
                self.doors_open[key] = min(target, cur + step) if cur < target else max(target, cur - step)
                self._apply_doors()
        # wheels
        self._wheel_spin += self.speed * dt / 0.34
        spin_deg = math.degrees(self._wheel_spin) % 360.0
        for (pivot, front), spin_np in zip(self.wheel_steer_nodes, self.wheel_spin_nodes):
            if front:
                pivot.setH(self._steer_angle * 0.8)
            spin_np.setP(spin_deg if True else 0.0)
        # steering wheel
        self.steer_pivot.setR(-self._steer_angle * 2.4)
        if self._glb_steering_wheel is not None and not self._glb_steering_wheel.isEmpty():
            self._glb_steering_wheel.setR(self._glb_steering_base_r - self._steer_angle * 2.4)
        # brake lights
        braking = self._braking or (self._handbrake_light and abs(self.speed) < 0.2)
        for tail in self._tail_lenses:
            tail.setColor(*((0.35, 0.03, 0.03, 1.0) if braking else C_TAILLIGHT))
        for brk in self._brake_lenses:
            if braking:
                brk.show()
            else:
                brk.hide()

    # ------------------------------------------------------------------ helpers
    def is_parked_in_garage(self) -> bool:
        x, y = self.root.getX(), self.root.getY()
        return x < -9.2 and 4.7 <= y <= 7.1 and abs(self.speed) < 0.6

    def is_in_garage(self) -> bool:
        return self.root.getX() < -8.3 and 4.6 <= self.root.getY() <= 7.2

    def get_driver_door_world(self) -> Vec3:
        return self.root.getRelativePoint(self.parent, Vec3(-1.42, 0.15, 0.0))

    def get_passenger_door_world(self) -> Vec3:
        return self.root.getRelativePoint(self.parent, Vec3(1.42, 0.15, 0.0))

    def cleanup(self):
        if self._cabin_light_np is not None:
            self.root.clearLight(self._cabin_light_np)
            self._cabin_light_np.removeNode()
            self._cabin_light_np = None
        for np in self._headlights:
            self.parent.clearLight(np)
            np.removeNode()
        self._headlights.clear()
        self.root.removeNode()
