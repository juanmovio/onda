import sys, numpy as np, cv2
from PIL import Image
src=open('onda_cover.py (misma carpeta; ajustar ruta)').read(); exec(src[:src.index("\nif "+"__name__")])
def logo_layer(W,H,cy_frac=0.52,total=1300):
    k=total/268.0; R=46*92/192*k; T=R*8/46; S=150/451*k; GAP=26*k
    LX0=W/2-total/2; CY=H*cy_frac
    v=Vec(W,H); c=v.c
    iso_arcs(c, LX0+T/2+R, CY, R, T, 1.0, 1.0)
    wordmark(c, LX0+92*k+GAP+150*k/2, CY+26*S, S, HUESO)
    return v.rgba()
def build(render, out, front_alpha=None, W=1616, H=1264, cy=float(__import__("os").environ.get("CY","0.52")), total=1300, grain_amt=3.2):
    full=np.asarray(Image.open(render).convert('RGB').resize((W,H), Image.LANCZOS)).astype(np.float32)
    r2,a2=logo_layer(W,H,cy,total)
    img=over(full,r2,a2)
    if front_alpha is not None:
        fa=front_alpha[...,None]
        img=img*(1-fa)+full*fa          # the object in front: its own pixels over the logo
    img=img+np.random.default_rng(3).normal(0,grain_amt,(H,W,1)).astype(np.float32)
    Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(out, **({'quality':94} if out.endswith('.jpg') else {}))
def alpha_from_png(path,W=1616,H=1264):
    im=Image.open(path).convert('RGBA').resize((W,H), Image.LANCZOS)
    return np.asarray(im)[...,3].astype(np.float32)/255
if __name__=='__main__':
    render,out=sys.argv[1],sys.argv[2]
    fa=None
    if len(sys.argv)>3 and sys.argv[3]=='lum':   # quick mock: luminance mask of the upper area
        g=np.asarray(Image.open(render).convert('L').resize((1616,1264))).astype(np.float32)
        m=(g>5).astype(np.uint8); m[int(1264*0.56):]=0
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
        fa=cv2.GaussianBlur(m.astype(np.float32),(3,3),0)
    elif len(sys.argv)>3: fa=alpha_from_png(sys.argv[3])
    build(render,out,fa)
