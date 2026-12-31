"""Soften the PBR spotlight edge without changing point or directional lights."""


def configure_soft_spotlights():
    from simplepbr import _shaderutils

    shaders = _shaderutils.shaders
    if not shaders:
        return
    fragment = shaders["simplepbr.frag"]
    hard_edge = (
        "float shadowSpot = (spotcutoff > SPOTSMOOTH) ? "
        "smoothstep(spotcutoff-SPOTSMOOTH, spotcutoff+SPOTSMOOTH, spotcos) : 1.0;"
    )
    if hard_edge not in fragment:
        return
    soft_edge = """
        float shadowSpot = 1.0;
        if (spotcutoff > SPOTSMOOTH) {
            float innerCone = mix(spotcutoff, 1.0, 0.78);
            float feather = smoothstep(spotcutoff, innerCone, spotcos);
            float center = smoothstep(spotcutoff, 1.0, spotcos);
            shadowSpot = feather * mix(0.48, 1.0, center);
        }
    """
    shaders["simplepbr.frag"] = fragment.replace(hard_edge, soft_edge)
