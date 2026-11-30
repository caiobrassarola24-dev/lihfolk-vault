"""Encode crisp high-quality looping V3 Idle GIF (540x540 @ 30fps, 2.00s seamless loop) via FFmpeg palettegen."""
import os, subprocess

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\magma_dragon_boss"
ANIM_DIR = os.path.join(OUT_DIR, "anim_v3")
GIF_PATH = os.path.join(OUT_DIR, "MagmaDragon_V3_Idle.gif")

subprocess.run([
    "ffmpeg", "-y",
    "-framerate", "30", "-i", os.path.join(ANIM_DIR, "idle_%03d.png"),
    "-vf", "scale=540:540:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=224:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3",
    GIF_PATH
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

print(f"GIF_OK: {GIF_PATH} ({os.path.getsize(GIF_PATH) / 1024:.1f} KB)")
