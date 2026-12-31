"""First-person mouse-look camera attached at human eye height."""

from config import settings


class FirstPersonCamera:
    def __init__(self, base, player_node, eye_height: float = settings.PLAYER_EYE_HEIGHT):
        self.base = base
        self.player_node = player_node
        self.yaw = 0.0
        self.pitch = 0.0

        self.base.disableMouse()
        self.base.camLens.setFov(72.0)
        self.base.camLens.setNear(0.1)
        self.base.camLens.setFar(180.0)

        self.pivot = self.player_node.attachNewNode("camera_pivot")
        # BulletCharacterControllerNode origin is at capsule center, so offset up to eye height
        self.pivot.setPos(0.0, 0.0, eye_height - (settings.PLAYER_HEIGHT * 0.5))
        self.base.camera.reparentTo(self.pivot)
        self.base.camera.setPos(0.0, 0.0, 0.0)
        self.base.camera.setHpr(0.0, 0.0, 0.0)

    def apply_look(self, dx: float, dy: float):
        if dx == 0.0 and dy == 0.0:
            return
        self.yaw -= dx * settings.MOUSE_SENSITIVITY
        self.pitch -= dy * settings.MOUSE_SENSITIVITY
        self.pitch = max(settings.PITCH_MIN, min(settings.PITCH_MAX, self.pitch))

        self.player_node.setH(self.yaw)
        self.pivot.setP(self.pitch)

    def set_yaw(self, yaw: float):
        self.yaw = yaw
        self.player_node.setH(self.yaw)
