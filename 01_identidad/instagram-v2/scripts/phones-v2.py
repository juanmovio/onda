# Celulares con pantallas de Instagram. uso: phones.py salida.png oscuro|crema "pantalla.png:x:y:ancho" ...
import cairocffi as cairo, numpy as np, math, sys
from PIL import Image, ImageFilter, ImageDraw
S=2; W,H=1920*S,1080*S
OUT=sys.argv[1]; MODE=sys.argv[2]; DARK=MODE=='oscuro'; RED=MODE=='rojo'; items=[a.split(':') for a in sys.argv[3:]]
def rr(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2)
    c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def lg(x0,y0,x1,y1,stops):
    g=cairo.LinearGradient(x0,y0,x1,y1)
    for o,col,*a in stops:
        r,gg,b=[int(col[i:i+2],16)/255 for i in (1,3,5)]; g.add_color_stop_rgba(o,r,gg,b,a[0] if a else 1)
    return g
def surf_from(path):
    im=Image.open(path).convert('RGBA'); a=np.array(im)[:,:,[2,1,0,3]].copy()
    return cairo.ImageSurface.create_for_data(bytearray(a.tobytes()),cairo.FORMAT_ARGB32,im.width,im.height),im.width,im.height
def phone(c,surf,iw,ih):
    R=54; fx,fy,fw,fh=0,0,300,640
    for (bx,by,bw,bh) in [(fx-3,fy+150,4,46),(fx-3,fy+214,4,78),(fx-3,fy+302,4,78),(fx+fw-1,fy+232,4,104)]:
        rr(c,bx,by,bw,bh,2); c.set_source(lg(bx,0,bx+bw,0,[(0,'#3A3937'),(.5,'#8C8984'),(1,'#2C2B29')])); c.fill()
    rr(c,fx,fy,fw,fh,R); c.set_source(lg(fx,0,fx+fw,0,[(0,'#57544F'),(.04,'#B8B4AD'),(.09,'#3C3A37'),(.5,'#2E2D2B'),(.91,'#3C3A37'),(.96,'#9E9A93'),(1,'#4A4844')])); c.fill()
    rr(c,fx,fy,fw,fh,R); c.set_source(lg(0,fy,0,fy+fh,[(0,'#FFFFFF',.18),(.04,'#FFFFFF',0),(.96,'#000000',0),(1,'#000000',.35)])); c.fill()
    if DARK:
        rr(c,fx-.8,fy-.8,fw+1.6,fh+1.6,R+.8); c.set_line_width(1.6)
        c.set_source(lg(fx,fy,fx+fw,fy+fh,[(0,'#CFCAC2',.9),(.5,'#6E6A64',.4),(1,'#9A958D',.7)])); c.stroke()
    g=4.5; rr(c,fx+g,fy+g,fw-2*g,fh-2*g,R-g); c.set_source_rgb(.02,.02,.02); c.fill()
    b=6.5; sx,sy,sw,shh=fx+g+b,fy+g+b,fw-2*(g+b),fh-2*(g+b)
    c.save(); rr(c,sx,sy,sw,shh,R-g-b); c.clip(); c.set_source_rgb(0,0,0); c.paint()
    SB=44; c.save(); c.translate(sx,sy+SB); c.scale(sw/iw,sw/iw); c.set_source_surface(surf,0,0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()
    c.restore()
    c.select_font_face('Inter',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(13); c.set_source_rgb(.96,.96,.96)
    c.move_to(sx+30,sy+28); c.show_text('9:41')
    bx=sx+sw-46
    for i,hh in enumerate([4,6,8,10]): c.rectangle(bx-34+i*5,sy+27-hh,3,hh); c.fill()
    rr(c,bx,sy+18,22,10,2.5); c.set_line_width(1); c.set_source_rgba(.96,.96,.96,.6); c.stroke()
    rr(c,bx+2,sy+20,16,6,1.5); c.set_source_rgb(.96,.96,.96); c.fill(); c.rectangle(bx+23,sy+21,1.6,4); c.fill()
    iw2=78; rr(c,fx+fw/2-iw2/2,sy+11,iw2,23,11.5); c.set_source_rgb(0,0,0); c.fill()
    c.arc(fx+fw/2+iw2/2-12,sy+22.5,4.5,0,2*math.pi); c.set_source_rgb(.06,.07,.10); c.fill()
    c.save(); rr(c,fx+g,fy+g,fw-2*g,fh-2*g,R-g); c.clip()
    c.move_to(fx,fy); c.line_to(fx+fw*.95,fy); c.line_to(fx,fy+fh*.55); c.close_path()
    c.set_source(lg(fx,fy,fx+fw*.6,fy+fh*.35,[(0,'#FFFFFF',.09),(1,'#FFFFFF',0)])); c.fill(); c.restore()
    rr(c,fx+g+.5,fy+g+.5,fw-2*g-1,fh-2*g-1,R-g); c.set_line_width(1); c.set_source_rgba(1,1,1,.08); c.stroke()

hs=2; shadow=np.zeros((H//hs,W//hs),np.float32)
cs=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(cs); c.scale(S,S)
for scr,x,y,w in items:
    x,y,w=float(x),float(y),float(w); k=w/300; h=640*k
    m=Image.new('L',(W//hs,H//hs),0); d=ImageDraw.Draw(m); f=S/hs
    d.rounded_rectangle([(x+18*k)*f,(y+34*k)*f,(x+w+26*k)*f,(y+h+28*k)*f],radius=54*k*f,fill=255)
    m=np.asarray(m.filter(ImageFilter.GaussianBlur(34*k*f)),np.float32)/255*(0.75 if DARK else 0.5 if RED else 0.32)
    shadow=1-(1-shadow)*(1-m)
    # la sombra de este celular cae sobre los anteriores: dibujarla en la capa de cairo antes del celular
    sm=Image.fromarray((m*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)
    a=np.asarray(sm); rgba=np.zeros((H,W,4),np.uint8); col=(0,0,0) if DARK else (70,12,8) if RED else (38,30,22)
    rgba[:,:,3]=a; 
    for i in range(3): rgba[:,:,i]=(np.array(col[::-1])[i]*a/255).astype(np.uint8)
    ssurf=cairo.ImageSurface.create_for_data(bytearray(rgba.tobytes()),cairo.FORMAT_ARGB32,W,H)
    c.save(); c.identity_matrix(); c.set_source_surface(ssurf,0,0); c.paint(); c.restore()
    surf,iw,ih=surf_from(scr)
    c.save(); c.translate(x,y); c.scale(k,k); phone(c,surf,iw,ih); c.restore()
cs.flush()
arr=np.ndarray((H,W,4),np.uint8,cs.get_data()).copy()
a=arr[:,:,3:4].astype(np.float32)/255; rgb=arr[:,:,[2,1,0]].astype(np.float32)
rgb=np.where(a>0,rgb/np.maximum(a,1e-6),0).clip(0,255)
out=Image.fromarray(np.dstack([rgb,a*255]).astype(np.uint8),'RGBA'); out.save(OUT)
bg=(28,27,25,255) if DARK else (179,50,42,255) if RED else (244,237,228,255)
Image.alpha_composite(Image.new('RGBA',(W,H),bg),out).convert('RGB').resize((1920,1080),Image.LANCZOS).save(OUT.replace('.png','_preview.jpg'),quality=88)
print('ok')
