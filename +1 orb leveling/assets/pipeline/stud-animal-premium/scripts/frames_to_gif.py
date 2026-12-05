"""frames/<Clip>/f###.png -> <Name>_<Clip>.gif (12 fps loop).   py frames_to_gif.py <outdir> <Name>"""
import os, sys, glob
from PIL import Image

out, name = sys.argv[1], sys.argv[2]
for d in sorted(glob.glob(os.path.join(out, 'frames', '*'))):
    fs = sorted(glob.glob(os.path.join(d, 'f*.png')))
    if not fs:
        continue
    ims = [Image.open(f).convert('RGB').quantize(128) for f in fs]
    p = os.path.join(out, '%s_%s.gif' % (name, os.path.basename(d)))
    ims[0].save(p, save_all=True, append_images=ims[1:], duration=1000 // 12, loop=0)
    print('GIF', p, len(ims), 'frames')
