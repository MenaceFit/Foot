"""Efface une legende incrustee sur un plan qui bouge : vrais pixels repris sur les images voisines recalees, sinon inpainting.

A lancer dans un dossier de montage (shots.py avec S0 et END_RAW, src/full.mp4). Legendes sous accord seulement, jamais un logo ni un filigrane.
Usage : python3 untext_moving_cam.py [noms de plans]  (regler Y0, Y1, X0, X1 sur la zone du texte)
LAMA=/chemin/lama_fp32.onnx (huggingface Carve/LaMa-ONNX) : reconstruction par IA, bien plus propre quand une main passe sous le texte (environ 2 s par image).
Jamais sur un visage."""
import os,cv2,sys,subprocess,numpy as np
from multiprocessing import Pool
sys.path.insert(0,os.getcwd())
import shots as Z
W,H,B0,B1=1080,1920,1090,1450
Y0,Y1,X0,X1=1190,1345,170,910
K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def mask(b):
    z=b[Y0-B0:Y1-B0,X0:X1];I=z.astype(int);m=np.zeros(z.shape[:2],np.uint8)
    ye=((I[...,1]>165)&(I[...,2]>150)&(I[...,0]<125)&(I[...,1]-I[...,0]>90)).astype(np.uint8)
    dark=cv2.dilate((I.max(-1)<75).astype(np.uint8),K(13))
    for src,mn in((ye,60),((I.min(-1)>200).astype(np.uint8),90)):
        n,L,S,_=cv2.connectedComponentsWithStats(src)
        for j in range(1,n):
            x,y,w,h,a=S[j]
            if 16<=h<=50 and 4<=w<=90 and a>mn:
                c=(L==j).astype(np.uint8);r=cv2.dilate(c,K(9))-c
                if dark[r>0].mean()>.75 and z[cv2.dilate(c,K(13))-cv2.dilate(c,K(5))>0].min(-1).mean()<150:m|=c
    o=np.zeros(b.shape[:2],np.uint8)
    if m.sum()>220:
        ys,xs=np.where(m>0);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,25),np.uint8));
        rows=m.sum(1)>0;y=0
        while y<len(rows):
            if rows[y]:
                e=y
                while e<len(rows) and rows[e]:e+=1
                xs=np.where(m[y:e].any(0))[0];m[y:e,xs[0]:xs[-1]+1]=1;y=e
            y+=1
        o[Y0-B0:Y1-B0,X0:X1]=m;o=cv2.dilate(o,K(27))
    return o
LAMA=os.environ.get('LAMA');NT=int(os.environ.get('NT',1))
_S=None
def lama(f,hole):
    global _S
    if _S is None:
        import onnxruntime as ort;o=ort.SessionOptions();o.intra_op_num_threads=NT;_S=ort.InferenceSession(LAMA,o,providers=['CPUExecutionProvider'])
    ys,xs=np.where(hole);q=max(512,min(1080,xs.max()-xs.min()+160));cx=(xs.min()+xs.max())//2;cy=B0+(ys.min()+ys.max())//2
    x=int(np.clip(cx-q//2,0,W-q));y=int(np.clip(cy-q//2,0,H-q));M=np.zeros((H,W),np.uint8);M[B0:B1]=hole
    im=cv2.resize(f[y:y+q,x:x+q],(512,512),interpolation=cv2.INTER_AREA);mk=(cv2.resize(M[y:y+q,x:x+q]*255,(512,512),interpolation=cv2.INTER_LINEAR)>20)
    r=_S.run(None,{'image':(im[...,::-1].transpose(2,0,1)[None]/255).astype(np.float32),'mask':mk[None,None].astype(np.float32)})[0][0].transpose(1,2,0)[...,::-1]
    z=f.copy();z[y:y+q,x:x+q]=cv2.resize(np.clip(r,0,255).astype(np.uint8),(q,q),interpolation=cv2.INTER_CUBIC);return z[B0:B1].astype(np.float32)
def job(i):
    cv2.setNumThreads(1);n,a,t=Z.S0[i];d=(Z.S0[i+1][2] if i+1<len(Z.S0) else Z.END_RAW)-t+.4;src='src/oreille.mp4' if n[:3]=='ore' else 'src/full.mp4'
    N=round(d*30);p=min(int(a*30),75);A=a-p/30
    r=subprocess.Popen(f'ffmpeg -v error -ss {A:.4f} -t {d+p/30+2.5:.3f} -i {src} -vf fps=30,crop=1080:{B1-B0}:0:{B0} -f rawvideo -pix_fmt bgr24 -'.split(),stdout=-1)
    F=[]
    while 1:
        b=r.stdout.read(W*(B1-B0)*3)
        if len(b)<W*(B1-B0)*3:break
        F.append(np.frombuffer(b,np.uint8).reshape(-1,W,3))
    M=[mask(f) for f in F];s=[cv2.resize(f,(135,45),interpolation=cv2.INTER_AREA).astype(int) for f in F]
    sc=[0]
    for k in range(1,len(F)):sc.append(sc[-1]+(abs(s[k]-s[k-1]).mean()>22))
    M=[np.maximum.reduce([M[j] for j in range(max(0,k-2),min(len(F),k+3)) if sc[j]==sc[k]]) for k in range(len(F))]
    MJ=[cv2.dilate(m,K(17)) if m.any() else m for m in M]
    g=[cv2.GaussianBlur(cv2.cvtColor(cv2.resize(f,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY),(3,3),0) for f in F]
    R=subprocess.Popen(f'ffmpeg -v error -ss {a} -t {d:.3f} -i {src} -vf fps=30 -f rawvideo -pix_fmt bgr24 -'.split(),stdout=-1)
    w=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -threads 1 -c:v libx264 -crf 14 -preset veryfast -pix_fmt yuv420p src/{n}.mp4'.split(),stdin=-1)
    q=c=real=0;tot=1;last=0
    while 1:
        b=R.stdout.read(W*H*3)
        if len(b)<W*H*3:break
        f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy();k=min(p+q,len(F)-1);q+=1
        # recale l'indice si le decodage differe d'une image
        if M[k].any():
            c+=1;h=M[k].copy();out=f[B0:B1].astype(np.float32);hole=h>0;tot+=hole.sum();tries=0
            C=[] if LAMA else sorted([j for j in range(len(F)) if sc[j]==sc[k] and j!=k],key=lambda j:abs(j-k-last*.0))
            for j in C[::1]:
                if tries>=5 or hole.sum()<150:break
                cov=(hole&(MJ[j]==0)).sum()/hole.sum()
                if cov<.35:continue
                if tries and abs(j-lastj)<4:continue
                tries+=1;lastj=j;T=np.eye(2,3,dtype=np.float32)
                ok=((cv2.dilate(M[k],K(9))|cv2.dilate(M[j],K(9)))==0).astype(np.uint8);ok=cv2.resize(ok,(g[k].shape[1],g[k].shape[0]),interpolation=cv2.INTER_NEAREST)
                ys,xs=np.where(h>0);y0,y1,x0,x1=max(0,ys.min()-110),ys.max()+110,max(0,xs.min()-160),xs.max()+160
                loc=np.zeros_like(ok);loc[y0//4:y1//4,x0//4:x1//4]=1;ok&=loc
                try:_,T=cv2.findTransformECC(g[k],g[j],T,cv2.MOTION_AFFINE,(3,25,1e-4),ok,3)
                except cv2.error:continue
                T=T.copy();T[:,2]*=4
                v=cv2.warpAffine(F[j],T,(W,B1-B0),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
                mv=cv2.warpAffine(MJ[j],T,(W,B1-B0),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP,borderValue=1)
                ring=(cv2.dilate(h,K(31))>0)&(h==0)&(mv==0)
                if ring.sum()<500:continue
                df=out[ring]-v[ring]
                if abs(df-df.mean(0)).mean()>13:continue
                v+=np.clip(df.mean(0),-12,12);use=hole&(mv==0);out[use]=v[use];hole&=~use;real+=use.sum()
            if hole.any() and LAMA:f[B0:B1]=np.clip(out,0,255).astype(np.uint8);out[hole]=lama(f,hole)[hole]
            elif hole.any():
                u=np.clip(out,0,255).astype(np.uint8);sm=cv2.resize(u,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
                x=cv2.resize(cv2.inpaint(sm,cv2.resize(hole.astype(np.uint8),(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST),5,cv2.INPAINT_TELEA),(W,B1-B0),interpolation=cv2.INTER_CUBIC);out[hole]=x[hole]
            al=np.clip(cv2.GaussianBlur(h.astype(np.float32),(0,0),2)*1.4,0,1)[...,None]
            f[B0:B1]=np.clip(f[B0:B1]*(1-al)+out*al,0,255).astype(np.uint8)
        w.stdin.write(f.tobytes())
    w.stdin.close();w.wait();return f'{n} images {q} legendes {c} vrais pixels {100*real/tot:.0f}%'
if __name__=='__main__':
    o=sys.argv[1:]
    for x in Pool(4).imap_unordered(job,sorted([i for i,r in enumerate(Z.S0) if not o or r[0] in o],key=lambda i:-(Z.S0[i+1][2] if i+1<len(Z.S0) else Z.END_RAW)+Z.S0[i][2])):print(x,flush=True)
