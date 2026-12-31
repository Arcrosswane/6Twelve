"""Manages the active episode scene graph and clean teardown."""


class SceneManager:
    def __init__(self, base, physics_world):
        self.base = base
        self.physics_world = physics_world
        self.scene_root = self.base.render.attachNewNode("active_scene_root")
        self.active_episode = None

    def load_episode(self, episode):
        self.unload_current()
        self.active_episode = episode
        self.active_episode.build(self.scene_root, self.physics_world)

    def unload_current(self):
        if self.active_episode is not None:
            self.active_episode.cleanup(self.physics_world)
            self.active_episode = None
        for child in list(self.scene_root.getChildren()):
            child.removeNode()

    def update(self, dt: float):
        if self.active_episode is not None:
            self.active_episode.update(dt)
