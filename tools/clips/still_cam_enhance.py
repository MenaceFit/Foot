"""Sharper shot from a FIXED camera, using real frames (temporal fusion), then 9:16 crop, mirror, 1080x1920.

Usage: python still_cam_enhance.py SRC OUT.mp4 START DUR Y:H CX [FRAME]
  FRAME = write only that frame as PNG (OUT.png) with its mask, to check before the full run
Set = median of the aligned frames + Real-ESRGAN where nobody ever walks. People = optical-flow fusion of
7 frames, never the AI model (it deforms faces). Check first that the camera does not move (< 1 px).
About 1.5 to 2 s per output frame on one core: run several shots in parallel.
"""
import cv2,numpy as np,sys,torch,torch.nn as nn,os
cv2.setNumThreads(1);torch.set_num_threads(1)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import sr_clip
SRC=sys.argv[1] if len(sys.argv)>1 else ''
def read(a,n):
    c=cv2.VideoCapture(SRC);c.set(cv2.CAP_PROP_POS_FRAMES,max(0,a));o=[]
    while len(o)<n:
        ok,f=c.read()
        if not ok:break
        o.append(f)
    return o
def align(F,r):
    g=lambda f:cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)[610:1910].astype(np.float32)
    R=g(r);w=cv2.createHanningWindow(R.shape[::-1],cv2.CV_32F);o=[]
    # the set (walls, steps) drives the alignment
    for f in F:
        (dx,dy),_=cv2.phaseCorrelate(R,g(f),w)
        if abs(dx)>3 or abs(dy)>3:dx=dy=0
        o.append(cv2.warpAffine(f,np.float32([[1,0,dx],[0,1,dy]]),(f.shape[1],f.shape[0]),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE))
    return o
def fuse(F,i,rad=3):
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);c=F[i];g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY);h,w=g.shape
    X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));S=c.astype(np.float32);W=np.ones((h,w,1),np.float32)
    for j in range(max(0,i-rad),min(len(F),i+rad+1)):
        if j==i:continue
        fl=dis.calc(g,cv2.cvtColor(F[j],cv2.COLOR_BGR2GRAY),None)
        q=cv2.remap(F[j],X+fl[...,0],Y+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        d=cv2.GaussianBlur(np.abs(q-c).mean(2),(0,0),1.5);k=np.exp(-(d/6)**2)[...,None];S+=k*q;W+=k
    return S/W
def smooth(m,a,b):return np.clip((m-a)/(b-a),0,1)
def sr(img,net):
    with torch.no_grad():
        t=torch.from_numpy(img[...,::-1].copy()).permute(2,0,1)[None].float()/255;o=net(t)[0].clamp(0,1).permute(1,2,0).numpy()[...,::-1]*255
    return o.astype(np.float32)
def run(out,start,dur,crop,cx,only=None):
    import subprocess
    fps=30;a=int(round(start*fps));n=int(np.ceil(dur*fps));pre=min(a,75)
    F=read(a-pre,pre+n+75);r=F[pre];y0,ch=map(int,crop.split(':'));cw=int(ch*9/16)//2*2;sw=1080
    x0=int(min(max(cx*sw-cw/2,0),sw-cw));F=[f[y0:y0+ch,x0:x0+cw] for f in align(F,r)]
    P=np.median(np.stack(F[::3]),0).astype(np.float32)   # set: real frames combined
    net=sr_clip.load();up=lambda im,s=(1080,1920):cv2.resize(im,s,interpolation=cv2.INTER_LANCZOS4)
    Pb=np.clip(P,0,255).astype(np.uint8);A=cv2.resize(sr(Pb,net),(1080,1920),interpolation=cv2.INTER_AREA);B=up(P)
    V=np.max(np.stack([np.abs(cv2.GaussianBlur(f,(0,0),1.2)-cv2.GaussianBlur(P,(0,0),1.2).astype(np.float32)).max(2) for f in F[::5]]),0)
    v=cv2.morphologyEx((V>14).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8));v=cv2.dilate(cv2.morphologyEx(v,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(41,41))),np.ones((9,9),np.uint8))
    v=cv2.resize(cv2.GaussianBlur(v.astype(np.float32),(0,0),6),(1080,1920))[...,None];B2=B+.7*(B-cv2.GaussianBlur(B,(0,0),2.2))
    Q=(1-v)*(.6*A+.4*B)+v*B2
    enc=None if only else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','10','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    rng=np.random.default_rng(1);pm=None
    for i in ([only] if only is not None else range(n)):
        f=fuse(F,min(pre+i,len(F)-1));d=np.abs(cv2.GaussianBlur(f,(0,0),1.2)-cv2.GaussianBlur(P,(0,0),1.2)).max(2)
        m=(d>9).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(31,31)))
        m=cv2.dilate(m,cv2.getStructuringElement(2,(13,13)));m=cv2.GaussianBlur(m.astype(np.float32),(0,0),5)
        pm=m if pm is None else .5*pm+.5*m;m=np.maximum(pm,m)
        M=cv2.resize(m,(1080,1920))[...,None];U=up(f);U=U+.7*(U-cv2.GaussianBlur(U,(0,0),2.2))
        o=M*U+(1-M)*Q;o=o[:,::-1]
        o=o+cv2.GaussianBlur(rng.normal(0,1,(1920,1080,1)).astype(np.float32),(0,0),.6)[...,None]*2.2
        x=np.clip(o,0,255)/255;x=x+.10*x*(1-x)**2*4*.6;x=x+.05*np.sin(2*np.pi*(x-.5))/2;o=(np.clip(x,0,1)*255).astype(np.uint8)
        if only is not None:cv2.imwrite(out,np.ascontiguousarray(o));cv2.imwrite(out.replace('.png','_m.png'),(M[:,::-1]*255).astype(np.uint8));return
        enc.stdin.write(np.ascontiguousarray(o).tobytes())
    enc.stdin.close();enc.wait()
if __name__=='__main__':
    run(sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5],float(sys.argv[6]),int(sys.argv[7]) if len(sys.argv)>7 else None)
