import os, subprocess

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\pink_fish"
VID_REF = r"C:\Users\caiom\.gemini\antigravity\brain\1ec6da75-0612-44be-b083-ebc41a494420\.user_uploaded\media_1796050061342_9e4ff2cf.mp4"
ANIM_DIR = os.path.join(OUT_DIR, "anim_60fps")

# 1. Build 4-second (4 loops) TRUE NATIVE 60 FPS Pink Fish Swim showcase MP4 (720x720)!
swim_mp4 = os.path.join(OUT_DIR, "PinkFish_Swim_60fps.mp4")
subprocess.run([
    "ffmpeg", "-y",
    "-stream_loop", "3", "-framerate", "60", "-i", os.path.join(ANIM_DIR, "frame_%03d.png"),
    "-vf", "scale=720:720:flags=lanczos",
    "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60",
    "-movflags", "+faststart",
    swim_mp4
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# 2. Build Side-by-Side Live Animated 60 FPS Comparison (REF LEFT vs OURS RIGHT, 4.00s loop)!
# Cleanly crop REF Pink Fish from 0.00s..1.98s (zero "Cooke" caption!), pad to 540x540 @ 60fps, stack beside ours!
ref_pf_clip = os.path.join(OUT_DIR, "_ref_pf_2s.mp4")
subprocess.run([
    "ffmpeg", "-y",
    "-ss", "0.00", "-t", "1.98", "-i", VID_REF,
    "-vf", "crop=540:455:0:600,pad=540:540:0:42:black,fps=60",
    "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
    ref_pf_clip
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

vs_mp4 = os.path.join(OUT_DIR, "PinkFish_vs_Ref_60fps.mp4")
subprocess.run([
    "ffmpeg", "-y",
    "-stream_loop", "1", "-i", ref_pf_clip,
    "-stream_loop", "3", "-framerate", "60", "-i", os.path.join(ANIM_DIR, "frame_%03d.png"),
    "-filter_complex",
    "[0:v]drawbox=x=10:y=10:w=215:h=34:color=black@0.75:t=fill,drawtext=text='REFERENCE (VIDEO)':x=18:y=18:fontsize=20:fontcolor=yellow[v0];"
    "[1:v]drawbox=x=10:y=10:w=285:h=34:color=black@0.75:t=fill,drawtext=text='OUR BLENDER PINK FISH':x=18:y=18:fontsize=20:fontcolor=0x50FFA0[v1];"
    "[v0][v1]hstack=inputs=2[out]",
    "-map", "[out]", "-t", "3.96",
    "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60",
    "-movflags", "+faststart",
    vs_mp4
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# 3. Export smooth looping GIF (30fps, 480x480)
swim_gif = os.path.join(OUT_DIR, "PinkFish_Swim.gif")
subprocess.run([
    "ffmpeg", "-y",
    "-framerate", "60", "-i", os.path.join(ANIM_DIR, "frame_%03d.png"),
    "-vf", "fps=30,scale=480:480:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
    swim_gif
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if os.path.exists(ref_pf_clip):
    os.remove(ref_pf_clip)

# Verify real 60fps metadata via ffprobe
for fpath in (swim_mp4, vs_mp4):
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,avg_frame_rate,nb_frames,duration",
        "-of", "default=noprint_wrappers=1", fpath
    ], text=True)
    print(f"=== {os.path.basename(fpath)} ===")
    print(probe.strip())

print("VIDEOS_OK:", swim_mp4, vs_mp4, swim_gif)
