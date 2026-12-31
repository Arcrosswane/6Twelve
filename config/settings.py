"""Central configuration for 6TWELVE (tuned for integrated Radeon graphics)."""

# Window & rendering
WINDOW_TITLE = "6TWELVE"
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FULLSCREEN = False
VSYNC = False
SHOW_FPS_METER = False
ENABLE_SIMPLE_PBR = True   # Enables PBR normal/roughness/metallic maps for Poly Haven GLTF assets

# Target player physical dimensions (meters, Panda3D Z-up)
PLAYER_HEIGHT = 1.75
PLAYER_EYE_HEIGHT = 1.62
PLAYER_CROUCH_HEIGHT = 1.05
PLAYER_CROUCH_EYE_HEIGHT = 0.94
PLAYER_CROUCH_SPEED = 1.65
PLAYER_RADIUS = 0.30
PLAYER_STEP_HEIGHT = 0.38  # Smoothly walks up stair steps & doorway thresholds

# Movement speeds (m/s)
WALK_SPEED = 3.2
SPRINT_SPEED = 5.4
GRAVITY = 15.0
JUMP_SPEED = 4.2  # Kept minimal; mainly for testing stuck recovery

# Camera
MOUSE_SENSITIVITY = 0.14
PITCH_MIN = -82.0
PITCH_MAX = 82.0

# Interaction
INTERACT_DISTANCE = 2.6

# Flashlight (strong, warm handheld beam for dark house exploration)
FLASHLIGHT_START_ON = True
FLASHLIGHT_COLOR = (1.25, 1.12, 0.94, 1.0)
FLASHLIGHT_FOV = 20.0
FLASHLIGHT_EXPONENT = 20.0
FLASHLIGHT_NEAR = 0.2
FLASHLIGHT_FAR = 27.0

# Pitch-dark midnight atmosphere (~10% visibility without flashlight; Radeon iGPU friendly)
BG_COLOR = (0.008, 0.010, 0.016, 1.0)
FOG_COLOR = (0.008, 0.010, 0.016, 1.0)
FOG_DENSITY = 0.042
# Linear, camera-relative distance fog profiles used by LightingSystem.
# Distances are metres in the Panda3D world. Interior scenes disable world fog.
ATMOSPHERIC_FOG_PROFILES = {
    "forest": {1: (22.0, 118.0), 2: (48.0, 285.0)},
    "residential": {1: (38.0, 118.0), 2: (78.0, 285.0)},
    "interior": None,
}
ATMOSPHERIC_FOG_ENABLED = True
# Vegetation is already represented by three LOD meshes. Stop submitting its
# final low-detail representation beyond these distances; buildings, roads,
# collision and gameplay objects keep their existing visibility and ranges.
VEGETATION_CULLING_ENABLED = True
VEGETATION_LOD_DISTANCES = {1: (55.0, 90.0, 118.0), 2: (130.0, 230.0, 285.0)}
AMBIENT_LIGHT_COLOR = (0.028, 0.032, 0.046, 1.0)
MOON_LIGHT_COLOR = (0.06, 0.075, 0.11, 1.0)

# Save path
SAVE_FILE = "save_ep01.json"
SETTINGS_FILE = "settings_6twelve.json"
RESOLUTIONS = [(1280, 720), (1600, 900), (1920, 1080), (1024, 576)]
