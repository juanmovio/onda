import sys, math, numpy as np, cairocffi as cairo, cv2
from PIL import Image
src=open('onda_cover.py (misma carpeta; ajustar ruta)').read(); exec(src[:src.index("\nif "+"__name__")])
def build(render_path, out, W=1616, H=1264, cy_frac=0.50, total=1300, dim=0.0):
    im=Image.open(render_path).convert('RGB').resize((W,H), Image.LANCZOS)
    base=np.asarray(im).astype(np.float32)
    # lockup proportions from the brand svg (iso 92, gap 26, wordmark 150)
    k=total/268.0
    R=46*92/192*k; T=R*8/46; S=150/451*k; GAP=26*k
    ISO_W=4*R+T; LX0=W/2-total/2
    CY=H*cy_frac
    v=Vec(W,H); c=v.c
    iso_cx=LX0+T/2+R
    # crest + valley share the same baseline (svg: crest centre y=0, valley centre y=0)
    iso_arcs(c, iso_cx, CY, R, T, 1.0, 1.0)
    # wordmark: svg viewBox -2 -67 451 182 ; letters drawn with cy as optical middle of x-height
    wm_cx=LX0+92*k+GAP+150*k/2
    wordmark(c, wm_cx, CY + 26*S, S, HUESO)
    r2,a2=v.rgba()
    out_img=over(base, r2, a2)
    g=np.random.default_rng(3).normal(0,3.2,(H,W,1)).astype(np.float32)
    out_img=np.clip(out_img+g,0,255).astype(np.uint8)
    Image.fromarray(out_img).save(out, quality=95) if out.endswith('.jpg') else Image.fromarray(out_img).save(out)
if __name__=='__main__':
    build(sys.argv[1], sys.argv[2], cy_frac=float(sys.argv[3]) if len(sys.argv)>3 else 0.5, total=float(sys.argv[4]) if len(sys.argv)>4 else 1300)
