"""Bullet raycast interaction system for contextual 'Press E' prompts."""

from panda3d.core import Vec3

from config import settings


class InteractionSystem:
    def __init__(self, base, physics_world):
        self.base = base
        self.physics_world = physics_world
        self._targets = {}  # BulletRigidBodyNode -> interactable object
        self.current_target = None

    def register(self, rigid_body_node, interactable):
        self._targets[rigid_body_node] = interactable

    def unregister(self, rigid_body_node):
        self._targets.pop(rigid_body_node, None)

    def clear(self):
        self._targets.clear()
        self.current_target = None

    def update(self):
        cam = self.base.camera
        p_from = cam.getPos(self.base.render)
        forward = self.base.render.getRelativeVector(cam, Vec3(0.0, 1.0, 0.0))
        p_to = p_from + forward * settings.INTERACT_DISTANCE

        hit = self.physics_world.rayTestClosest(p_from, p_to)
        if hit.hasHit():
            node = hit.getNode()
            self.current_target = self._targets.get(node)
        else:
            self.current_target = None

    def get_prompt(self) -> str:
        if self.current_target is None:
            return ""
        return self.current_target.get_prompt()

    def trigger_interact(self):
        if self.current_target is not None:
            self.current_target.interact()
