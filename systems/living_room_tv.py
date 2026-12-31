"""Original landscape broadcast on the living-room television."""
import math
from tools.procedural_mesh import MeshBuilder


class LivingRoomTV:
    def __init__(self, house_root, audio):
        self.audio = audio
        self.root = house_root.attachNewNode("living_room_broadcast")
        self.root.setPos(6.9, 6.065, 0.54 + 0.965)
        self.root.hide()
        mb = MeshBuilder()

        def polygon(points, y, color):
            mb.face([(x, y, z) for x, z in points], color, double=True)

        # Layered sky, distant ridges and lake.
        for i in range(12):
            z0 = -0.34 + i * 0.68 / 12
            t = i / 11
            color = (0.48 - 0.27*t, 0.56 - 0.22*t, 0.58 - 0.12*t, 1)
            polygon([(-.61,z0),(.61,z0),(.61,z0+.058),(-.61,z0+.058)], 0, color)
        circle = [(0.27 + .045*math.cos(a*math.tau/24), .17 + .045*math.sin(a*math.tau/24)) for a in range(24)]
        polygon(circle, .002, (0.86,0.76,0.55,1))
        polygon([(-.61,-.13),(-.61,.01),(-.48,.13),(-.38,.07),(-.21,.20),(-.04,.05),
                 (.12,.12),(.28,.03),(.43,.10),(.61,-.01),(.61,-.13)], .004, (.28,.37,.41,1))
        polygon([(-.61,-.18),(-.61,-.04),(-.42,.03),(-.24,-.07),(-.05,.02),(.13,-.06),
                 (.34,.01),(.50,-.06),(.61,-.02),(.61,-.18)], .006, (.20,.30,.29,1))
        polygon([(-.61,-.34),(.61,-.34),(.61,-.13),(-.61,-.13)], .008, (.24,.39,.44,1))
        for i in range(9):
            z = -.15 - i*.021
            x = -.55 + ((i*37)%91)/100
            polygon([(x,z),(min(.60,x+.12),z),(min(.60,x+.12),z-.003),(x,z-.003)],
                    .010, (.36,.48,.50,1))
        mb.build("landscape_broadcast", self.root, light_off=True)
        self.cloud = self.root.attachNewNode("drifting_cloud")
        cloud_mesh = MeshBuilder()
        for x, z, rx, rz in ((0,0,.085,.018),(-.05,.008,.048,.019),(.04,.005,.046,.014)):
            pts = [(x+rx*math.cos(i*math.tau/16), .003, z+rz*math.sin(i*math.tau/16)) for i in range(16)]
            cloud_mesh.face(pts, (.63,.68,.67,1), double=True)
        cloud_mesh.build("cloud", self.cloud, light_off=True)
        self.cloud.setPos(-.2, 0, .25)
        self.time = 0.0
        self.playing = False
        self.sound = None

    def set_playing(self, playing):
        if self.playing == playing:
            return
        self.playing = playing
        if playing:
            self.root.show()
            self.sound = self.audio.start_loop("living_tv", "assets/sounds/tv_murmur.wav", volume=0.22, category="ambience")
            if self.sound is not None and self.audio.audio3d is not None:
                self.audio.audio3d.attachSoundToObject(self.sound, self.root)
                self.audio.audio3d.set3dMinDistance(self.sound, 1.0)
                self.audio.audio3d.set3dMaxDistance(self.sound, 12.0)
        else:
            self.root.hide()
            if self.sound is not None and self.audio.audio3d is not None:
                self.audio.audio3d.detachSoundFromObject(self.sound)
            self.audio.stop_loop("living_tv")
            self.sound = None

    def update(self, dt):
        if self.playing:
            self.time += dt
            self.cloud.setX(-.20 + .20 * math.sin(self.time * .12))

    def cleanup(self):
        self.set_playing(False)
        self.root.removeNode()
