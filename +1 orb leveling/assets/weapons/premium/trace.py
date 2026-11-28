import numpy as np, json
from PIL import Image
from scipy import ndimage
from scipy.cluster.vq import kmeans2
np.random.seed(3)
A='/mnt/user-data/attachments/fbd2dc64-e996-5fc7-97ed-477c6534d63f/'

def trace(path, box, cell, k, out, protect_fn, preview):
    im=np.asarray(Image.open(path).convert('RGB').crop(box)).astype(float)
    H,W,_=im.shape
    bg=np.median(np.concatenate([im[:4].reshape(-1,3),im[:,:4].reshape(-1,3),im[:,-4:].reshape(-1,3)]),axis=0)
    d=np.sqrt(((im-bg)**2).sum(2)); sat=im.max(2)-im.min(2)
    fg=(d>40)|((d>24)&(sat>50))
    gh,gw=H//cell,W//cell
    # cell colour = median of fg pixels (more robust than mean)
    cells=np.zeros((gh,gw,3)); occ=np.zeros((gh,gw),bool)
    for j in range(gh):
        for i in range(gw):
            m=fg[j*cell:(j+1)*cell,i*cell:(i+1)*cell]
            if m.mean()<0.45: continue
            occ[j,i]=True; cells[j,i]=np.median(im[j*cell:(j+1)*cell,i*cell:(i+1)*cell][m],axis=0)
    # main component only (4-connected): nothing floating
    lab,n=ndimage.label(occ); sizes=ndimage.sum(occ,lab,range(1,n+1)); occ=lab==(np.argmax(sizes)+1)
    # fill 1-cell holes
    occ=ndimage.binary_fill_holes(occ) & (ndimage.binary_closing(occ) | occ)
    px=cells[occ]
    cent,lbl=kmeans2(px,k,minit='++',seed=3)
    grid=-np.ones((gh,gw),int); grid[occ]=lbl
    # cells filled by hole fill without colour: take neighbour mode
    pal=['#%02x%02x%02x'%tuple(int(max(0,min(255,v))) for v in c) for c in cent]
    prot=np.array([protect_fn(c) for c in cent])
    for _ in range(2):
        g2=grid.copy()
        for j in range(gh):
            for i in range(gw):
                if grid[j,i]<0 or prot[grid[j,i]]: continue
                win=grid[max(0,j-1):j+2,max(0,i-1):i+2].ravel(); win=win[win>=0]
                win=win[~prot[win]]
                if len(win)==0: continue
                bc=np.bincount(win,minlength=k)
                if bc[grid[j,i]]<=2 and bc.max()>=4: g2[j,i]=bc.argmax()
        grid=g2
    dist=ndimage.distance_transform_cdt(np.pad(grid>=0,1),metric='taxicab')[1:-1,1:-1]
    json.dump({"grid":grid.tolist(),"dist":dist.tolist(),"palette":pal,"glow":[pal[i] for i in range(k) if prot[i]=='glow'] if False else [],"cell":cell},open(out,'w'))
    prev=np.full((gh,gw,3),235,np.uint8)
    for j in range(gh):
        for i in range(gw):
            if grid[j,i]>=0: prev[j,i]=cent[grid[j,i]].clip(0,255)
    Image.fromarray(prev).resize((gw*8,gh*8),Image.NEAREST).save(preview)
    print(out,gw,gh,int((grid>=0).sum()),pal)
    return pal

def is_bright(c):  # glow / gold / light accents are never smoothed away
    r,g,b=c; return max(c)>170 and (max(c)-min(c))>60
trace(A+'f08b1c8c-image.png',(432,155,662,620),6,12,'pyro.json',is_bright,'pyro_prev.png')
trace(A+'96c3acbc-image.png',(422,162,690,556),5,12,'astral.json',lambda c: max(c)>150,'astral_prev.png')
