"""First-person lower body using Sam's skinned actor."""
from direct.actor.Actor import Actor
from panda3d.core import Plane, PlaneNode, Point3, Vec3
from systems.bathroom_mirror import MIRROR_CAMERA, WORLD_CAMERA


class FirstPersonBody:
    def __init__(self, parent, avatar):
        self.avatar = avatar
        self.root = parent.attachNewNode("sam_first_person_body")
        self.root.hide(MIRROR_CAMERA)
        self.copy = Actor(other=avatar.root)
        self.copy.reparentTo(self.root)
        self.copy.show(WORLD_CAMERA)
        self.copy.setShaderOff(100)
        avatar.root.hide(WORLD_CAMERA)
        plane = PlaneNode("first-person-waist")
        plane.setPlane(Plane(Vec3(0, 0, -1), Point3(0, 0, -0.66)))
        self.plane = parent.attachNewNode(plane)
        self.root.setClipPlane(self.plane)
        self.update()

    def update(self):
        self.copy.setMat(self.avatar.root.getMat(self.root.getParent()))
        clip = self.avatar._current_clip
        if clip:
            self.copy.pose(clip, int(self.avatar.root.getCurrentFrame(clip) or 0))
        else:
            self.copy.stop()
            self.copy.getPartBundle("modelRoot").clearControlEffects()
        self.copy.getPartBundle("modelRoot").forceUpdate()

    def cleanup(self):
        self.copy.cleanup()
        self.root.removeNode()
        self.plane.removeNode()
