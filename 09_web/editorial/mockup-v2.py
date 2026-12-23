# Mockup onda web: monitor + celular, PNG transparente 3840x2160 (escala 2 sobre 1920x1080)
import cairocffi as cairo, numpy as np, math, sys
from PIL import Image, ImageFilter
S=2; W,H=1920*S,1080*S
DESK=sys.argv[1] if len(sys.argv)>1 else '/tmp/ed/d_tienda.png'
PHONE=sys.argv[2] if len(sys.argv)>2 else '/tmp/ed/m_pro.png'
OUT=sys.argv[3] if len(sys.argv)>3 else '/home/claude/ed/mockup.png'
DARK=len(sys.argv)>4 and sys.argv[4]=='oscuro'

def surf_from(path):
    im=Image.open(path).convert('RGBA'); a=np.array(im)
    b=a[:,:,[2,1,0,3]].copy()  # BGRA premult (opaque)
    return cairo.ImageSurface.create_for_data(bytearray(b.tobytes()),cairo.FORMAT_ARGB32,im.width,im.height), b
def rr(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2)
    c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def lg(x0,y0,x1,y1,stops):
    g=cairo.LinearGradient(x0,y0,x1,y1)
    for o,col,*a in stops:
        r,gg,b=[int(col[i:i+2],16)/255 for i in (1,3,5)]; g.add_color_stop_rgba(o,r,gg,b,a[0] if a else 1)
    return g
def paint_img(c,surf,iw,ih,x,y,w,h,rad):
    c.save(); rr(c,x,y,w,h,rad); c.clip()
    c.translate(x,y); c.scale(w/iw,h/ih); c.set_source_surface(surf,0,0)
    c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()

# ---------- geometría (en px de 1920) ----------
MX,MY,MW,MH=560,140,1136,710          # pantalla monitor 16:10
BZ=13                                  # bisel
FLOOR=1004
PW,PHH=300,640; PX,PY=1528,FLOOR-PHH-2  # celular
s=S
# ---------- sombras (PIL, a media resolución) ----------
hs=2; sh=Image.new('L',(W//hs,H//hs),0)
from PIL import ImageDraw
def blurshape(draw_fn,rad,alpha):
    m=Image.new('L',(W//hs,H//hs),0); d=ImageDraw.Draw(m); draw_fn(d); m=m.filter(ImageFilter.GaussianBlur(rad))
    return m.point(lambda v:int(v*alpha))
k=S/hs
layers=[
 blurshape(lambda d:d.rounded_rectangle([(MX-BZ+46)*k,(MY-BZ+40)*k,(MX+MW+BZ+46)*k,(MY+MH+BZ+30)*k],radius=20*k,fill=255),60*k,0.20), # sombra del monitor en la pared
 blurshape(lambda d:d.ellipse([(MX+MW/2-260)*k,(FLOOR-14)*k,(MX+MW/2+300)*k,(FLOOR+22)*k],fill=255),14*k,0.55), # contacto base
 blurshape(lambda d:d.ellipse([(MX+MW/2-360)*k,(FLOOR-30)*k,(MX+MW/2+420)*k,(FLOOR+60)*k],fill=255),40*k,0.25),
 blurshape(lambda d:d.rounded_rectangle([(PX+40)*k,(PY+36)*k,(PX+PW+50)*k,(PY+PHH+8)*k],radius=50*k,fill=255),34*k,0.30), # celular en pared
 blurshape(lambda d:d.ellipse([(PX-10)*k,(FLOOR-10)*k,(PX+PW+60)*k,(FLOOR+16)*k],fill=255),10*k,0.6),
]
acc=np.zeros((H//hs,W//hs),np.float32)
if DARK: layers=[L.point(lambda v:min(255,int(v*1.9))) for L in layers]
for L in layers: acc=1-(1-acc)*(1-np.asarray(L,np.float32)/255)
shadow=Image.fromarray((acc*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)
shadow_rgba=Image.new('RGBA',(W,H),(0,0,0,0) if DARK else (38,30,22,0)); shadow_rgba.putalpha(shadow)

# ---------- dispositivos (cairo) ----------
cs=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(cs); c.scale(S,S)
dsurf,_d=surf_from(DESK); psurf,_p=surf_from(PHONE)

# pie: cuello + base
cx=MX+MW/2; ny0=MY+MH+BZ-6; ny1=FLOOR-16
c.move_to(cx-74,ny0); c.line_to(cx+74,ny0); c.line_to(cx+86,ny1); c.line_to(cx-86,ny1); c.close_path()
c.set_source(lg(cx-86,0,cx+86,0,[(0,'#2E2C2A'),(.18,'#6A6661'),(.5,'#4E4B47'),(.82,'#76726C'),(1,'#2A2826')]) if DARK else lg(cx-86,0,cx+86,0,[(0,'#9E9A94'),(.18,'#D8D5CF'),(.5,'#C4C0BA'),(.82,'#E2DFD9'),(1,'#8F8B85')])); c.fill()
c.rectangle(cx-86,ny0,172,ny1-ny0); c.set_source(lg(0,ny0,0,ny1,[(0,'#000000',.45),(.25,'#000000',.08),(1,'#000000',0)])); c.fill()
# base
bx0,bx1=cx-230,cx+230
rr(c,bx0,FLOOR-17,460,15,7.5); c.set_source(lg(bx0,0,bx1,0,[(0,'#3A3835'),(.3,'#7A766F'),(.7,'#625E59'),(1,'#353330')]) if DARK else lg(bx0,0,bx1,0,[(0,'#AEAAA4'),(.3,'#E4E1DB'),(.7,'#D6D3CD'),(1,'#A39F99')])); c.fill()
rr(c,bx0+2,FLOOR-8,456,7,3.5); c.set_source(lg(0,FLOOR-8,0,FLOOR-1,[(0,'#2A2826'),(1,'#151413')]) if DARK else lg(0,FLOOR-8,0,FLOOR-1,[(0,'#8A8680'),(1,'#5E5B56')])); c.fill()
c.rectangle(bx0+10,FLOOR-17,440,1.2); c.set_source_rgba(1,1,1,.30 if DARK else .55); c.fill()

# cuerpo del monitor
ox,oy,ow,oh=MX-BZ,MY-BZ,MW+2*BZ,MH+2*BZ
rr(c,ox-2,oy-2,ow+4,oh+4,20); c.set_source(lg(0,oy,0,oy+oh,[(0,'#5A5856'),(.5,'#2A2928'),(1,'#141312')])); c.fill()  # canto
rr(c,ox,oy,ow,oh,18); c.set_source_rgb(.035,.035,.035); c.fill()
rr(c,ox+.6,oy+.6,ow-1.2,oh-1.2,17.5); c.set_line_width(1.2); c.set_source_rgba(1,1,1,.10); c.stroke()
if DARK:
    rr(c,ox-2.5,oy-2.5,ow+5,oh+5,20.5); c.set_line_width(1.6)
    c.set_source(lg(ox,oy,ox+ow,oy+oh,[(0,'#8C8780',.9),(.35,'#5A5651',.55),(.7,'#3A3835',.35),(1,'#6E6A64',.6)])); c.stroke()
# pantalla
c.rectangle(MX-1,MY-1,MW+2,MH+2); c.set_source_rgb(0,0,0); c.fill()
paint_img(c,dsurf,2880,1800,MX,MY,MW,MH,3)
# reflejo del vidrio
c.save(); rr(c,ox,oy,ow,oh,18); c.clip()
c.move_to(ox,oy); c.line_to(ox+ow*.62,oy); c.line_to(ox+ow*.30,oy+oh); c.line_to(ox,oy+oh); c.close_path()
c.set_source(lg(ox,oy,ox+ow*.5,oy+oh*.6,[(0,'#FFFFFF',.10),(.55,'#FFFFFF',.035),(1,'#FFFFFF',0)])); c.fill()
c.rectangle(ox,oy,ow,oh); c.set_source(lg(0,oy,0,oy+oh,[(0,'#FFFFFF',.05),(.08,'#FFFFFF',0),(.9,'#000000',0),(1,'#000000',.10)])); c.fill()
c.restore()

# ---------- celular ----------
R=54; fx,fy,fw,fh=PX,PY,PW,PHH
# botones laterales
for (bx,by,bw,bh) in [(fx-3,fy+150,4,46),(fx-3,fy+214,4,78),(fx-3,fy+302,4,78),(fx+fw-1,fy+232,4,104)]:
    rr(c,bx,by,bw,bh,2); c.set_source(lg(bx,0,bx+bw,0,[(0,'#3A3937'),(.5,'#8C8984'),(1,'#2C2B29')])); c.fill()
# marco metálico
rr(c,fx,fy,fw,fh,R); c.set_source(lg(fx,0,fx+fw,0,[(0,'#57544F'),(.04,'#B8B4AD'),(.09,'#3C3A37'),(.5,'#2E2D2B'),(.91,'#3C3A37'),(.96,'#9E9A93'),(1,'#4A4844')])); c.fill()
rr(c,fx,fy,fw,fh,R); c.set_source(lg(0,fy,0,fy+fh,[(0,'#FFFFFF',.18),(.04,'#FFFFFF',0),(.96,'#000000',0),(1,'#000000',.35)])); c.fill()
if DARK:
    rr(c,fx-.8,fy-.8,fw+1.6,fh+1.6,R+.8); c.set_line_width(1.6)
    c.set_source(lg(fx,fy,fx+fw,fy+fh,[(0,'#CFCAC2',.9),(.5,'#6E6A64',.4),(1,'#9A958D',.7)])); c.stroke()
# vidrio frontal negro
g=4.5; rr(c,fx+g,fy+g,fw-2*g,fh-2*g,R-g); c.set_source_rgb(.02,.02,.02); c.fill()
# pantalla
b=6.5; sx,sy,sw,shh=fx+g+b,fy+g+b,fw-2*(g+b),fh-2*(g+b)
c.save(); rr(c,sx,sy,sw,shh,R-g-b); c.clip()
c.set_source_rgb(.11,.106,.098); c.paint()
SB=44
c.translate(sx,sy+SB); c.scale(sw/1170,sw/1170); c.set_source_surface(psurf,0,0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint()
c.restore()
# barra de estado
c.select_font_face('Urbanist',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(13); c.set_source_rgb(.93,.92,.89)
c.move_to(sx+30,sy+28); c.show_text('9:41')
bx=sx+sw-46
for i,hh in enumerate([4,6,8,10]):
    c.rectangle(bx-34+i*5,sy+27-hh,3,hh); c.fill()
rr(c,bx,sy+18,22,10,2.5); c.set_line_width(1); c.set_source_rgba(.93,.92,.89,.6); c.stroke()
rr(c,bx+2,sy+20,16,6,1.5); c.set_source_rgb(.93,.92,.89); c.fill()
c.rectangle(bx+23,sy+21,1.6,4); c.fill()
# isla de cámara
iw2=78; rr(c,fx+fw/2-iw2/2,sy+11,iw2,23,11.5); c.set_source_rgb(0,0,0); c.fill()
c.arc(fx+fw/2+iw2/2-12,sy+22.5,4.5,0,2*math.pi); c.set_source_rgb(.06,.07,.10); c.fill()
# reflejo del vidrio
c.save(); rr(c,fx+g,fy+g,fw-2*g,fh-2*g,R-g); c.clip()
c.move_to(fx,fy); c.line_to(fx+fw*.95,fy); c.line_to(fx,fy+fh*.55); c.close_path()
c.set_source(lg(fx,fy,fx+fw*.6,fy+fh*.35,[(0,'#FFFFFF',.13),(1,'#FFFFFF',0)])); c.fill()
c.restore()
rr(c,fx+g+.5,fy+g+.5,fw-2*g-1,fh-2*g-1,R-g); c.set_line_width(1); c.set_source_rgba(1,1,1,.08); c.stroke()

cs.flush()
arr=np.ndarray((H,W,4),np.uint8,cs.get_data()).copy()
a=arr[:,:,3:4].astype(np.float32)/255; rgb=arr[:,:,[2,1,0]].astype(np.float32)
rgb=np.where(a>0,rgb/np.maximum(a,1e-6),0).clip(0,255)
dev=Image.fromarray(np.dstack([rgb,a*255]).astype(np.uint8),'RGBA')
out=Image.alpha_composite(shadow_rgba,dev)
out.save(OUT)
prev=Image.new('RGBA',(W,H),(28,27,25,255) if DARK else (244,237,228,255)); prev=Image.alpha_composite(prev,out).convert('RGB')
prev.resize((1920,1080),Image.LANCZOS).save(OUT.replace('.png','_preview.jpg'),quality=90)
print('ok')
