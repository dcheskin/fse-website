import sys,cv2,numpy as np
sys.path.insert(0,'/home/ubuntu/.t3/projects/fse-website/tools/rotor-intro')
import grade as g
def grade_wide(im,expo=1.0,seed=0):
    import types
    src=g.grade
    # same look as the rotor clip, without the round mask
    h,w=im.shape[:2]; s=max(h,w); 
    img=np.maximum(im[...,:3],0)*expo; ref=h
    lum=img.max(2,keepdims=True); br=img*np.clip((lum-1.2)/2.5,0,1); acc=0
    for sig,wt in ((.006,.34),(.02,.28),(.06,.22),(.16,.16)): acc=acc+cv2.GaussianBlur(br,(0,0),sig*ref)*wt
    hal=cv2.GaussianBlur(br,(0,0),.035*ref)*np.array([.05,.25,1],np.float32)
    out=np.clip(g.tonemap(img+acc*.55+hal*.1),0,1)**(1/2.2)
    out=np.clip(out+(out-cv2.GaussianBlur(out,(0,0),1))*.3,0,1); out=np.clip((out-.018)/.982,0,1); out=out*out*(3-2*out)*.35+out*.65
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); r=np.hypot((xx-w/2)/(w/2),(yy-h/2)/(h/2)); out*=(1-.55*np.clip((r-.6)/.8,0,1)**1.5)[...,None]
    n=np.random.default_rng(seed).normal(0,.016,(h,w,1)).astype(np.float32); out=np.clip(out+n*(.35+.65*(1-out))*np.clip(out*12,.15,1),0,1)
    return (out*255+.5).astype(np.uint8)
if __name__=='__main__':
    for k in sys.argv[1].split(','): cv2.imwrite(f'r/g{k}.png',grade_wide(g.read_exr(f'r/f{int(k):04d}.exr'),expo={7:1.7,8:1.5,9:1.5,10:1.3}.get(int(k),1.0),seed=int(k)))
