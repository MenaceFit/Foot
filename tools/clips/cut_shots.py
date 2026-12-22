# Usage: python3 -I cut_shots.py WORKDIR [shot ...]
# Cuts every shot of WORKDIR/shots.py full-frame 9:16 and mirrored (flip_cut.py), then writes WORKDIR/sheet.jpg
# (first, middle and last VISIBLE frame of each shot: check the joins there before rendering).
import subprocess,sys,os,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
FC=os.path.join(os.path.dirname(os.path.abspath(__file__)),"flip_cut.py");os.chdir(sys.argv[1]);only=sys.argv[2:];ns={};exec(open("shots.py").read(),ns);S=ns["SHOTS"]
D=[(S[i+1][3] if i+1<len(S) else ns["f"](ns["END_RAW"]))-S[i][3] for i in range(len(S))]
def go(i):
    n,src,st,t0,c,sp,_=S[i]
    if only and n not in only:return
    subprocess.run(["python3","-I",FC,src,f"sh/{n}.mp4",f"{st:.3f}",f"{D[i]+.2:.3f}","--speed",str(sp),"--cx",str(ns["CX"][n])]+(["--crop",c] if c else []),check=True)
with ThreadPoolExecutor(3) as p:list(p.map(go,range(len(S))))
R=[]
for s,d in zip(S,D):
    c=cv2.VideoCapture(f"sh/{s[0]}.mp4")
    for k in (0,int(d*15),int(d*30)-1):
        c.set(1,k);ok,im=c.read();im=cv2.resize(im,(135,240)) if ok else np.zeros((240,135,3),'uint8');cv2.putText(im,s[0] if ok else "KO",(4,20),0,.6,(0,0,255),2);R.append(im)
while len(R)%15:R.append(R[0]*0)
cv2.imwrite("sheet.jpg",np.vstack([np.hstack(R[i:i+15]) for i in range(0,len(R),15)]))
