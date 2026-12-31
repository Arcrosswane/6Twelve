"""Audio subsystem: 2D SFX/loops, 3D positional sounds, categories and settings."""

import os

try:
    from direct.audio.Audio3DManager import Audio3DManager
except Exception:  # pragma: no cover
    Audio3DManager = None


class AudioManager:
    def __init__(self, base):
        self.base = base
        self.master_volume = 0.9
        self.sfx_volume = 0.9
        self.ambience_volume = 0.8
        self.muffled = 0.0          # 0 = normal, 1 = headphones on (ambience/outside damped)
        self._cache = {}
        self._loops = {}            # key -> {"sound", "volume", "category", "target_scale"}
        self.audio3d = None
        if Audio3DManager is not None:
            try:
                self.audio3d = Audio3DManager(base.sndMgr)
                try:
                    self.audio3d.setListenerVelocityAuto()
                except Exception:
                    pass
                try:
                    self.audio3d.attachListener(base.camera)
                except Exception:
                    pass
            except Exception as exc:
                print(f"[AudioManager] Audio3DManager unavailable ({exc}); positional audio falls back to 2D.")
                self.audio3d = None

    # ------------------------------------------------------------------ misc
    def _load(self, path: str):
        if not path or not os.path.exists(path):
            return None
        sound = self._cache.get(path)
        if sound is None:
            try:
                sound = self.base.loader.loadSfx(path)
            except Exception:
                sound = None
            if sound is None:
                return None
            self._cache[path] = sound
        return sound

    def _cat_volume(self, category: str) -> float:
        if category == "ambience":
            return self.ambience_volume * (1.0 - 0.72 * self.muffled)
        return self.sfx_volume

    def refresh_volumes(self):
        """Apply changed settings to all currently playing loops."""
        for _key, entry in self._loops.items():
            snd = entry.get("sound")
            if snd is None:
                continue
            try:
                vol = entry["volume"] * entry.get("_cur_scale", entry.get("target_scale", 1.0)) * self._cat_volume(entry["category"]) * self.master_volume
                if entry.get("_fade", 0.0) <= 0.0:
                    vol = entry["volume"] * entry.get("target_scale", 1.0) * self._cat_volume(entry["category"]) * self.master_volume
                    entry["_cur_scale"] = entry.get("target_scale", 1.0)
                snd.setVolume(max(0.0, min(1.0, vol)))
            except Exception:
                pass

    def set_volumes(self, master=None, sfx=None, ambience=None):
        if master is not None:
            self.master_volume = max(0.0, min(1.0, master))
        if sfx is not None:
            self.sfx_volume = max(0.0, min(1.0, sfx))
        if ambience is not None:
            self.ambience_volume = max(0.0, min(1.0, ambience))
        self.refresh_volumes()

    def set_muffled(self, amount: float):
        self.muffled = max(0.0, min(1.0, amount))
        self.refresh_volumes()

    # ------------------------------------------------------------------ 2D one-shots
    def play_sfx(self, path: str, volume: float = 1.0, loop: bool = False, category: str = "sfx", pitch: float = 1.0):
        sound = self._load(path)
        if sound is None:
            return None
        try:
            sound.setLoop(loop)
            sound.setVolume(max(0.0, min(1.0, volume * self._cat_volume(category) * self.master_volume)))
            sound.setPlayRate(pitch)
        except Exception:
            pass
        try:
            sound.play()
        except Exception:
            return None
        return sound

    def play_random(self, paths, volume: float = 1.0, category: str = "sfx"):
        import random
        return self.play_sfx(random.choice(paths), volume=volume, category=category)

    # ------------------------------------------------------------------ loops
    def start_loop(self, key: str, path: str, volume: float = 1.0, category: str = "ambience", fade_in: float = 0.6):
        existing = self._loops.get(key)
        if existing is not None:
            existing["target_scale"] = 1.0
            self.refresh_volumes()
            return existing["sound"]
        sound = self._load(path)
        if sound is None:
            return None
        try:
            sound.setLoop(True)
        except Exception:
            pass
        entry = {"sound": sound, "volume": volume, "category": category, "target_scale": 0.0 if fade_in > 0 else 1.0}
        self._loops[key] = entry
        try:
            sound.setVolume(0.0)
            sound.play()
        except Exception:
            pass
        entry["_fade"] = fade_in
        entry["_fade_tick"] = 0.0
        return sound

    def stop_loop(self, key: str):
        entry = self._loops.pop(key, None)
        if entry is None:
            return
        snd = entry["sound"]
        try:
            snd.stop()
        except Exception:
            pass

    def set_loop_scale(self, key: str, scale: float):
        entry = self._loops.get(key)
        if entry is None:
            return
        scale = max(0.0, scale)
        if abs(entry.get("target_scale", 0.0) - scale) < 0.015:
            return
        entry["target_scale"] = scale
        entry["_fade"] = 0.25
        entry.setdefault("_cur_scale", 0.0)

    def set_loop_pitch(self, key: str, rate: float):
        entry = self._loops.get(key)
        if entry is None:
            return
        rate = max(0.3, min(2.5, rate))
        if abs(entry.get("_pitch", 1.0) - rate) < 0.02:
            return
        entry["_pitch"] = rate
        try:
            entry["sound"].setPlayRate(rate)
        except Exception:
            pass

    def stop_all_loops(self):
        for key in list(self._loops.keys()):
            self.stop_loop(key)

    def update(self, dt: float):
        for key, entry in list(self._loops.items()):
            fade = entry.get("_fade", 0.0)
            if fade <= 0.0:
                continue
            entry["_fade"] = max(0.0, fade - dt)
            # smooth approach toward target
            target = entry["target_scale"]
            cur = entry.get("_cur_scale", entry["target_scale"])
            cur = cur + (target - cur) * min(1.0, dt * 6.0)
            entry["_cur_scale"] = cur
            if entry["_fade"] <= 0.0:
                cur = target
                entry["_cur_scale"] = cur
            try:
                vol = entry["volume"] * cur * self._cat_volume(entry["category"]) * self.master_volume
                entry["sound"].setVolume(max(0.0, min(1.0, vol)))
            except Exception:
                pass

    # ------------------------------------------------------------------ 3D positional
    def play_3d(self, path: str, node, volume: float = 1.0, category: str = "sfx", max_distance: float = 26.0):
        sound = self._load(path)
        if sound is None or node is None:
            return None
        try:
            if self.audio3d is not None:
                self.audio3d.attachSoundToObject(sound, node)
                try:
                    self.audio3d.set3dMinDistance(sound, 1.2)
                    self.audio3d.set3dMaxDistance(sound, max_distance)
                    self.audio3d.set3dAttenuation(sound, 0.25)
                except Exception:
                    pass
            sound.setLoop(False)
            sound.setVolume(max(0.0, min(1.0, volume * self._cat_volume(category) * self.master_volume)))
            sound.play()
        except Exception:
            return None
        return sound

    def shutdown(self):
        self.stop_all_loops()
        self._cache.clear()
