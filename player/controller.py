"""Bullet-backed first-person character controller with stair step-up."""

import math

from panda3d.bullet import BulletCapsuleShape, BulletCharacterControllerNode, BulletSphereShape, ZUp
from panda3d.core import BitMask32, Plane, Point3, TransformState, Vec3

from config import settings
from player.camera import FirstPersonCamera
from systems.character_system import make_sam
from systems.first_person_body import FirstPersonBody


class FirstPersonController:
    def __init__(self, base, physics_world, spawn_pos=(0.0, -7.5, 1.0), spawn_yaw=0.0):
        self.base = base
        self.physics_world = physics_world
        self.crouched = False

        cyl_height = max(0.2, settings.PLAYER_HEIGHT - 2.0 * settings.PLAYER_RADIUS)
        shape = BulletCapsuleShape(settings.PLAYER_RADIUS, cyl_height, ZUp)
        self.node = BulletCharacterControllerNode(shape, settings.PLAYER_STEP_HEIGHT, "Player")
        self.node.setGravity(settings.GRAVITY)
        self.node.setJumpSpeed(settings.JUMP_SPEED)
        self.node.setMaxJumpHeight(0.7)
        self.node.setMaxSlope(math.radians(50.0))  # Comfortably walk up ~31° stair ramps
        self.node.setFallSpeed(30.0)

        self.np = self.base.render.attachNewNode(self.node)
        self.np.setPos(*spawn_pos)
        self.np.setCollideMask(BitMask32.allOn())
        self.physics_world.attachCharacter(self.node)

        self.camera = FirstPersonCamera(base, self.np)
        self.camera.set_yaw(spawn_yaw)
        # Sam's full body is the existing player character. It is placed at
        # capsule-floor height so it appears below the first-person camera
        # when the player looks down; the established camera/story stays put.
        self.avatar = make_sam(self.np, "sam_player")
        if self.avatar is not None:
            self.avatar.root.setPos(0.0, 0.18, -settings.PLAYER_HEIGHT * 0.5)
            # The eye camera sees the legs. The mirror sees the whole body.
            self.body = FirstPersonBody(self.np, self.avatar)
        else:
            self.body = None
        self.camera.pivot.setY(-0.02)

    def set_crouched(self, crouched, force=False):
        if self.crouched == crouched:
            return True
        radius = settings.PLAYER_RADIUS
        old_height = settings.PLAYER_CROUCH_HEIGHT if self.crouched else settings.PLAYER_HEIGHT
        new_height = settings.PLAYER_CROUCH_HEIGHT if crouched else settings.PLAYER_HEIGHT
        position = self.np.getPos(self.base.render)
        if not crouched and not force:
            # Check the space above the crouched head before standing.
            bottom = position.z - old_height * .5
            start = Point3(position.x, position.y, bottom + old_height - radius + .02)
            end = Point3(position.x, position.y, bottom + new_height - radius + .02)
            self.physics_world.removeCharacter(self.node)
            try:
                hit = self.physics_world.sweepTestClosest(
                    BulletSphereShape(radius * .95), TransformState.makePos(start),
                    TransformState.makePos(end), BitMask32.allOn(),
                ).hasHit()
            finally:
                self.physics_world.attachCharacter(self.node)
            if hit:
                return False

        shape = BulletCapsuleShape(radius, max(.1, new_height - 2 * radius), ZUp)
        node = BulletCharacterControllerNode(shape, settings.PLAYER_STEP_HEIGHT, "Player")
        node.setGravity(settings.GRAVITY)
        node.setJumpSpeed(settings.JUMP_SPEED)
        node.setMaxJumpHeight(.7)
        node.setMaxSlope(math.radians(50))
        node.setFallSpeed(30)
        old_np = self.np
        self.physics_world.removeCharacter(self.node)
        self.node = node
        self.np = self.base.render.attachNewNode(node)
        self.np.setPos(position.x, position.y, position.z + (new_height - old_height) * .5)
        self.np.setHpr(old_np.getHpr(self.base.render))
        self.np.setCollideMask(BitMask32.allOn())
        for child in list(old_np.getChildren()):
            child.reparentTo(self.np)
        old_np.removeNode()
        self.physics_world.attachCharacter(node)
        self.camera.player_node = self.np
        eye = settings.PLAYER_CROUCH_EYE_HEIGHT if crouched else settings.PLAYER_EYE_HEIGHT
        self.camera.pivot.setZ(eye - new_height * .5)
        if self.avatar:
            self.avatar.root.setZ(-new_height * .5)
        if self.body:
            waist = -.35 if crouched else -.66
            self.body.plane.node().setPlane(Plane(Vec3(0, 0, -1), Point3(0, 0, waist)))
        self.crouched = crouched
        return True

    def update(self, input_mgr, dt: float):
        dx, dy = input_mgr.get_mouse_delta()
        self.camera.apply_look(dx, dy)

        speed = (settings.PLAYER_CROUCH_SPEED if self.crouched else
                 settings.SPRINT_SPEED if input_mgr.keys["sprint"] else settings.WALK_SPEED)
        move_x = 0.0
        move_y = 0.0
        if input_mgr.keys["forward"]:
            move_y += 1.0
        if input_mgr.keys["backward"]:
            move_y -= 1.0
        if input_mgr.keys["left"]:
            move_x -= 1.0
        if input_mgr.keys["right"]:
            move_x += 1.0

        move = Vec3(move_x, move_y, 0.0)
        is_moving = move.lengthSquared() > 0.0
        if is_moving:
            move.normalize()
            move *= speed
        # Local velocity relative to player heading
        self.node.setLinearMovement(move, True)
        if self.avatar is not None:
            self.avatar.move_speed = speed if is_moving else 0.0
            if not getattr(self.avatar, "seated_in_vehicle", False):
                mode = ("crouch_walk" if is_moving else "crouch_idle") if self.crouched else (
                    "run" if is_moving and input_mgr.keys["sprint"] else "walk" if is_moving else "idle")
                self.avatar.set_mode(mode)
            self.avatar.update(dt)
            self.body.update()

        if not self.crouched and input_mgr.keys["jump"] and self.node.isOnGround():
            self.node.setGravity(settings.GRAVITY)
            self.node.doJump()
        elif not is_moving and self.node.isOnGround():
            # Prevent BulletCharacterControllerNode from slowly sliding down inclined stair ramps
            self.node.setGravity(0.0)
        else:
            self.node.setGravity(settings.GRAVITY)

    def get_position(self):
        return self.np.getPos()

    def cleanup(self):
        if self.body is not None:
            self.body.cleanup()
            self.body = None
        if self.avatar is not None:
            self.avatar.cleanup()
            self.avatar = None

    def get_floor_label(self) -> str:
        z = self.np.getZ()
        if z < 2.6:
            return "Ground Floor / Exterior"
        if z < 5.6:
            return "1st Floor (Middle)"
        return "2nd Floor / Attic"
