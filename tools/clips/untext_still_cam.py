"""Fixed camera only: replaces burnt-in captions (blue letters, white edge) with the real background, taken from the
other frames of the same shot. For captions of licensed clips, not for logos or watermarks.

Usage: python untext_still_cam.py SRC OUT.mp4 START END Y0:Y1     (rows of a 1080 px wide source holding the captions;
       nothing but static background may be there: roof, wall, sky)
"""
import cv2,numpy as np,sys,subprocess
src, out, a, b = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
Y0, Y1 = map(int, sys.argv[5].split(':'))
W, H = map(int, subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().split(',')[:2])
def rd(fps):
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',src,'-vf',f'fps={fps}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    while True:
        d=p.stdout.read(W*H*3)
        if len(d)<W*H*3:break
        yield np.frombuffer(d,np.uint8).reshape(H,W,3)
def mask(f,k):
    h=cv2.cvtColor(f[Y0:Y1],cv2.COLOR_BGR2HSV);m=((h[...,0]>92)&(h[...,0]<110)&(h[...,1]>130)&(h[...,2]>90)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)));return cv2.dilate(m,np.ones((k,k)))
g=lambda f:cv2.GaussianBlur(cv2.cvtColor(f[60:Y0],cv2.COLOR_BGR2GRAY),(5,5),0).astype(np.float32)
ref=None;X=[]
for f in rd(4):
    G=g(f)
    if ref is None:ref=G
    (dx,dy),_=cv2.phaseCorrelate(ref,G);T=np.float32([[1,0,-dx],[0,1,-dy]])
    x=cv2.warpAffine(f[Y0:Y1],T,(W,Y1-Y0),borderMode=1).astype(np.float32);m=cv2.warpAffine(mask(f,41),T,(W,Y1-Y0));x[m>0]=np.nan;X.append(x)
X=np.array(X);n=(~np.isnan(X[...,0])).sum(0);P=np.nanmedian(X,0);bad=(n<4);print('images',len(X),'trous %.2f%%'%(bad.mean()*100))
P=np.nan_to_num(P)
for y in np.where(bad.any(1))[0]:                      # siding, gutter, roof: horizontal structure
    q=~bad[y];xs=np.arange(W)
    for c in range(3):P[y,~q,c]=np.interp(xs[~q],xs[q],P[y,q,c])
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','10','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
F=list(rd(30));M=[mask(f,31) for f in F]
for i,f in enumerate(F):
    m=np.max(M[max(0,i-2):i+3],0).astype(np.float32);f=f.copy()
    if m.any():
        (dx,dy),_=cv2.phaseCorrelate(ref,g(f));p=cv2.warpAffine(P.astype(np.float32),np.float32([[1,0,dx],[0,1,dy]]),(W,Y1-Y0),borderMode=1)
        r=f[Y0:Y1].astype(np.float32);q=(1-m)[...,None]    # light of this frame (clouds): local ratio around the text
        lo=lambda x:cv2.GaussianBlur(cv2.resize(x,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),9)
        k=(lo(r*q)+1e-2)/(lo(p*q)+1e-2);p=p*cv2.resize(np.clip(k,.6,1.6),(W,Y1-Y0))
        m=cv2.GaussianBlur(m,(17,17),0)[...,None];f[Y0:Y1]=np.clip(p*m+r*(1-m),0,255)
    e.stdin.write(f.tobytes())
e.stdin.close();e.wait()
