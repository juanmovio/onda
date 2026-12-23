import cv2, numpy as np, subprocess, sys
M='/mnt/user-data/outputs/onda/motion/'
SRC=[M+'onda-subilo-v4.mp4', M+'onda-pro-v3.mp4', '/mnt/user-data/uploads/Claude/onda/04_ola/motion/onda-ola.mp4']
W,H,FPS=3840,2160,30
PLAY=[19.0-1/30, 11.24, 11.24]
POS={'C':(W/2,1.0,1.0),'L':(W/2-1020,0.62,0.30),'R':(W/2+1020,0.62,0.30)}  # cx, scale, brightness
INTRO=0.7; TR=1.1; HOLD=1.6
# schedule: who is in center during each play
order=[0,1,2]
t=INTRO; plays=[]
for i in order: plays.append((i,t,t+PLAY[i])); t+=PLAY[i]+TR
END=plays[-1][2]+HOLD
# slot assignment per phase: phase k = during play k. initial: uno C, pro L, ola R. rotation L->C, C->R, R->L
slots=[{0:'C',1:'L',2:'R'}]
for k in range(2):
    s=slots[-1]; rot={'L':'C','C':'R','R':'L'}; slots.append({i:rot[v] for i,v in s.items()})
bgc=np.array((0x19,0x1B,0x1C),np.uint8)
caps=[cv2.VideoCapture(s) for s in SRC]
def grab(i,k): caps[i].set(cv2.CAP_PROP_POS_FRAMES,k); return caps[i].read()[1]
POST=[grab(0,569),grab(1,int(PLAY[1]*30)),grab(2,int(PLAY[2]*30))]
PRE=[grab(0,0),POST[1],POST[2]]
for c in caps: c.set(cv2.CAP_PROP_POS_FRAMES,0)
nread=[0]*3; cur=[None]*3
def ease(x): x=min(max(x,0.0),1.0); return x*x*x*(x*(6*x-15)+10)
def lerp(a,b,u): return a+(b-a)*u
canvas=np.empty((H,W,3),np.uint8)
def paste(img,cx,sc,br):
    w=int(round(1080*sc)); h=int(round(1920*sc))
    im=img if (w==1080 and h==1920) else cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC)
    if br<0.999: im=cv2.addWeighted(im,br,np.broadcast_to(bgc,im.shape).copy(),0,0) if False else cv2.convertScaleAbs(im,alpha=br,beta=0)
    x0=int(round(cx-w/2)); y0=int(round(H/2-h/2))
    xa,xb=max(x0,0),min(x0+w,W)
    canvas[y0:y0+h,xa:xb]=im[:,xa-x0:xb-x0]
def content(i,t):
    for (j,s,e) in plays:
        if j!=i: continue
        if t<s: return POST[i] if cur[i] is None else cur[i]
        k=min(int(round((t-s)*FPS)),int(round(PLAY[i]*FPS)))
        while nread[i]<=k:
            ok,f=caps[i].read(); nread[i]+=1
            if ok: cur[i]=f
        return cur[i]
def state(i,t):
    # find phase
    for k,(j,s,e) in enumerate(plays):
        if t<e or k==2:
            if k>0 and t<s:  # transition from phase k-1 to k
                u=ease((t-(s-TR))/TR); a=POS[slots[k-1][i]]; b=POS[slots[k][i]]
                return [lerp(a[n],b[n],u) for n in range(3)]
            return list(POS[slots[k][i]])
def render(n):
    t=n/FPS
    canvas[:]=bgc
    st=[state(i,t) for i in range(3)]
    for i in sorted(range(3),key=lambda i:st[i][1]):
        img=content(i,t)
        # before its play starts show poster, crossfade into first frames
        s=[p for p in plays if p[0]==i][0][1]
        if t<s: img=PRE[i]
        elif t<s+0.35:
            u=(t-s)/0.35; img=cv2.addWeighted(PRE[i],1-u,img,u,0)
        cx,sc,br=st[i]; paste(img,cx,sc,br)
    if t>END-0.9:
        a=ease((t-(END-0.9))/0.9)
        cv2.addWeighted(canvas,1-a,np.broadcast_to(bgc,canvas.shape).copy(),a,0,dst=canvas)
    return canvas
N=int(END*FPS)
if __name__=='__main__':
    print('plays',plays,'END',END)
    if sys.argv[1]=='still':
        want=sorted(int(float(x)*FPS) for x in sys.argv[2:])
        for n in range(max(want)+1):
            c=render(n)
            if n in want: cv2.imwrite(f'/tmp/car/s_{n/FPS:05.1f}.jpg',cv2.resize(c,(1280,720),interpolation=cv2.INTER_AREA))
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-',
          '-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-profile:v','high','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        for n in range(N): p.stdin.write(render(n).tobytes())
        p.stdin.close(); p.wait(); print('done',p.returncode)
