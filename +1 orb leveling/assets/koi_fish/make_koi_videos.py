import os, subprocess

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\koi_fish"
VID_REF = r"C:\Users\caiom\.gemini\antigravity\brain\1ec6da75-0612-44be-b083-ebc41a494420\.user_uploaded\media_1796050061342_9e4ff2cf.mp4"
ANIM_DIR = os.path.join(OUT_DIR, "anim_60fps")

# 1. Build 4-second (4 loops) TRUE NATIVE 60 FPS Koi Swim showcase MP4!
swim_mp4 = os.path.join(OUT_DIR, "KoiFish_Swim_60fps.mp4")
subprocess.run([
    "ffmpeg", "-y",
    "-stream_loop", "3", "-framerate", "60", "-i", os.path.join(ANIM_DIR, "frame_%03d.png"),
    "-vf", "scale=720:720:flags=lanczos",
    "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60",
    "-movflags", "+faststart",
    swim_mp4
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# 2. Build Side-by-Side Live Animated 60 FPS Comparison (REF LEFT vs OURS RIGHT, 4 seconds)!
# Crop REF Koi from 8.05s..10.00s (2.0s = 2 loops of reference video!), scale to 580x580 @ 60fps, stack beside ours!
ref_koi_clip = os.path.join(OUT_DIR, "_ref_koi_2s.mp4")
subprocess.run([
    "ffmpeg", "-y",
    "-ss", "8.05", "-t", "1.95", "-i", VID_REF,
    "-vf", "crop=580:580:500:1200,scale=580:580:flags=lanczos,fps=60",
    "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
    ref_koi_clip
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

vs_mp4 = os.path.join(OUT_DIR, "KoiFish_vs_Ref_60fps.mp4")
subprocess.run([
    "ffmpeg", "-y",
    "-stream_loop", "1", "-i", ref_koi_clip,
    "-stream_loop", "3", "-framerate", "60", "-i", os.path.join(ANIM_DIR, "frame_%03d.png"),
    "-filter_complex",
    "[0:v]drawbox=x=10:y=10:w=210:h=34:color=black@0.75:t=fill,drawtext=text='REFERENCE (VIDEO)':x=18:y=18:fontsize=20:fontcolor=yellow[v0];"
    "[1:v]drawbox=x=10:y=10:w=245:h=34:color=black@0.75:t=fill,drawtext=text='OUR BLENDER KOI':x=18:y=18:fontsize=20:fontcolor=0x50FFA0[v1];"
    "[v0][v1]hstack=inputs=2[out]",
    "-map", "[out]", "-t", "3.90",
    "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60",
    "-movflags", "+faststart",
    vs_mp4
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# 3. Also export smooth looping GIF (30fps, 480x480)
swim_gif = os.path.join(OUT_DIR, "KoiFish_Swim.gif")
subprocess.run([
    "ffmpeg", "-y",
    "-framerate", "60", "-i", os.path.join(ANIM_DIR, "frame_%03d.png"),
    "-vf", "fps=30,scale=480:480:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
    swim_gif
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if os.path.exists(ref_koi_clip):
    os.remove(ref_koi_clip)

print("VIDEOS_OK:", swim_mp4, vs_mp4, swim_gif)
