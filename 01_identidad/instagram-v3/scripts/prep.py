# Prepara imágenes cinematográficas: recorte + gradación suave + viñeta + grano. Sin tocar materiales: solo tono global.
import numpy as np, cv2
from PIL import Image
U='/mnt/user-data/uploads/Claude/onda/'; F='/home/claude/v3/full/'; O='/home/claude/v3/img/'
rng=np.random.default_rng(7)
def grade(a,contrast=1.08,grain=7,vig=0.35):
    a=a.astype(np.float32)/255
    a=np.clip((a-0.5)*contrast+0.5,0,1)
    a=a**1.06
    h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; r=np.sqrt(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)
    a*= (1-vig*np.clip(r-0.55,0,1)**1.5)[...,None]
    n=rng.normal(0,grain/255,(h,w,1)).astype(np.float32)
    n=cv2.GaussianBlur(n,(0,0),0.7)[...,None]
    a=np.clip(a+n*(0.6+0.8*(1-a.mean(axis=2,keepdims=True))),0,1)
    return (a*255).astype(np.uint8)
def crop(path,box,size,name,**k):
    im=np.array(Image.open(path).convert('RGB')); x,y,w,h=box
    c=im[y:y+h,x:x+w]; c=cv2.resize(c,size,interpolation=cv2.INTER_LANCZOS4 if w>size[0] else cv2.INTER_CUBIC)
    Image.fromarray(grade(c,**k)).save(O+name,quality=94); print(name,c.shape)
P=(1080,1350); S=(1080,454)
crop(F+'uno_1.6.png',(40,140,1000,1250),P,'p01_uno_auricular.jpg')
crop(F+'uno_13.0.png',(0,260,1080,454),S,'p02_uno_macro.jpg')
crop(F+'uno_16.3.png',(0,180,1080,1350),P,'p03_uno_flotando.jpg')
crop(F+'pro_1.8.png',(0,170,1080,1350),P,'p04_pro_sombra.jpg')
crop(F+'pro_2.8.png',(40,140,1000,1250),P,'p05_pro_luz.jpg')
crop(U+'03_pro/renders/pro2_det_usb.png',(160,0,1280,1600),P,'p06_dongle.jpg')
crop(F+'ola_1.2.png',(0,560,1080,454),S,'p07_ola_silueta.jpg')
crop(F+'ola_3.2.png',(0,150,1080,1350),P,'p08_ola_malla.jpg')
crop(F+'ola_9.6.png',(0,300,1080,1350),P,'p09_ola_luz.jpg')
crop(U+'06_behance/portada_raw_0060.png',(640,20,1952,2440),P,'p12_linea.jpg',contrast=1.05)
# eco: fondos generados (no hay modelo)
h,w=1350,1080; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
g=np.exp(-(((xx-540)/260)**2+((yy-700)/140)**2))
a=np.zeros((h,w,3),np.float32); a[...]=np.array([12,11,10])/255
a+=g[...,None]*np.array([70,38,30])/255*0.55
Image.fromarray(grade((a*255).astype(np.uint8),contrast=1.0,grain=9,vig=0.2)).save(O+'p10_eco_luz.jpg',quality=94)
g2=np.exp(-(((xx-540)/620)**2+((yy-560)/520)**2))
b=np.zeros((h,w,3),np.float32); b[...]=np.array([60,14,11])/255
b+=g2[...,None]*(np.array([179,50,42])-np.array([60,14,11]))/255
Image.fromarray(grade((b*255).astype(np.uint8),contrast=1.0,grain=8,vig=0.3)).save(O+'p11_eco_rojo.jpg',quality=94)
