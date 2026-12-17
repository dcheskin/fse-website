# grade_anim.py <dir> [every-nth label sheet: cols]   blends the dissolve, grades every frame like the stills -> <dir>/png/NNNN.png
import sys,os,glob,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
from grade_wide import grade_wide,g
D=sys.argv[1]; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
def expo(t): return 1+.6*ss(4.2,4.95,t)-.15*ss(5.3,6,t)-.15*ss(6.6,7.3,t)
def one(f):
    k=int(os.path.basename(f)[1:5]); t=k/30; im=g.read_exr(f)[...,:3]; b=f"{D}/b{k:04d}.exr"
    if os.path.exists(b): m=ss(2.28,2.52,t); im=im*(1-m)+g.read_exr(b)[...,:3]*m
    cv2.imwrite(f"{D}/png/{k:04d}.png",grade_wide(im,expo(t),seed=k),[cv2.IMWRITE_PNG_COMPRESSION,1]); return k
if __name__=='__main__':
    cv2.setNumThreads(1); os.makedirs(D+'/png',exist_ok=True); F=sorted(glob.glob(D+'/f*.exr'))
    with ProcessPoolExecutor(max(1,os.cpu_count()-2)) as ex: ks=list(ex.map(one,F))
    if len(sys.argv)>2:
        c=int(sys.argv[2]); ims=[]
        for k in ks:
            i=cv2.imread(f"{D}/png/{k:04d}.png"); i=cv2.resize(i,None,fx=float(sys.argv[3]) if len(sys.argv)>3 else 1,fy=float(sys.argv[3]) if len(sys.argv)>3 else 1,interpolation=cv2.INTER_AREA); cv2.putText(i,f"{k} {k/30:.2f}",(6,16),0,.45,(0,255,255),1); ims.append(i)
        while len(ims)%c: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(D+'/sheet.png',np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)]))
