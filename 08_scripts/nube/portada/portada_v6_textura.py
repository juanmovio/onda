"""onda — textura de película para la portada (grano + trama + polvo + viñeteo + tinta irregular en el logo)."""
import sys, os, numpy as np, cv2, math
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comp2
def fbm(H,W,rng,octaves=5,base=8):
    acc=np.zeros((H,W),np.float32); amp=1.0; tot=0
    for o in range(octaves):
        s=base*2**o
        n=rng.standard_normal((max(2,H*s//W if W>H else s), s)).astype(np.float32)
        n=cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC)
        acc+=n*amp; tot+=amp; amp*=0.55
    return acc/tot
def build(render,out,cy=0.50,seed=11):
    W,H=1616,1264; rng=np.random.default_rng(seed)
    full=np.asarray(Image.open(render).convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)
    r2,a2=comp2.logo_layer(W,H,cy,1300)
    ink=1.0-0.10*np.clip(fbm(H,W,rng,4,40)*1.6+0.5,0,1)[...,None]      # tinta irregular en el logo
    img=full*(1-a2*ink)+r2*(a2*ink)
    # viñeteo suave
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    d=np.sqrt(((x-W/2)/(0.70*W))**2+((y-H/2)/(0.70*H))**2)
    img*=(1-0.35*np.clip(d-0.35,0,1)**1.4)[...,None]
    # trama de fondo (fibra/papel), muy baja
    img+=fbm(H,W,rng,5,6)[...,None]*3.0
    # grano de película: fino + grueso, más presente en medios tonos pero visible en negro
    lum=img.mean(2,keepdims=True)/255
    g1=cv2.GaussianBlur(rng.standard_normal((H,W)).astype(np.float32),(0,0),0.6)
    g2=cv2.resize(rng.standard_normal((H//2,W//2)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
    g=(g1*1.35+g2*0.55)[...,None]
    img+=g*(5.5+12*np.sin(np.clip(lum,0,1)*math.pi))
    # polvo: puntitos claros y oscuros + algunas pelusas
    dust=np.zeros((H,W),np.float32)
    for _ in range(160):
        cx,cy_=rng.integers(0,W),rng.integers(0,H); r=rng.uniform(0.6,1.8)
        cv2.circle(dust,(int(cx),int(cy_)),int(round(r)),float(rng.uniform(0.25,0.8)),-1,cv2.LINE_AA)
    for _ in range(7):
        pts=[(rng.uniform(0,W),rng.uniform(0,H))]; ang=rng.uniform(0,2*math.pi)
        for k in range(rng.integers(8,20)):
            ang+=rng.normal(0,0.45); pts.append((pts[-1][0]+math.cos(ang)*rng.uniform(2,5),pts[-1][1]+math.sin(ang)*rng.uniform(2,5)))
        cv2.polylines(dust,[np.array(pts,np.int32)],False,float(rng.uniform(0.25,0.55)),1,cv2.LINE_AA)
    dust=cv2.GaussianBlur(dust,(0,0),0.5)
    img=img+dust[...,None]*38
    out_img=np.clip(img,0,255).astype(np.uint8)
    Image.fromarray(out_img).save(out, **({'quality':95,'subsampling':0} if out.endswith('.jpg') else {}))
if __name__=='__main__':
    build(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 0.50)
