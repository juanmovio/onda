import os,subprocess
from PIL import Image
import numpy as np
U='/mnt/user-data/uploads/'
BG=(19,18,17,255)
def comp(f,size=(1600,900)):
    im=Image.open(f).convert('RGBA'); bg=Image.new('RGBA',im.size,BG); bg.alpha_composite(im)
    return bg.convert('RGB').resize(size,Image.LANCZOS)
# hero
for k,i in enumerate(range(1,60)):
    comp(U+f'onda/cy_hero/{i:04d}.png').save(f'a/h/{k:02d}.jpg',quality=80,progressive=True)
for p,d in [('uno','su'),('pro','sp'),('ola','so')]:
    for k,i in enumerate(range(2,121,3)):
        comp(U+f'onda/cy_linea/{p}/{i:04d}.png').save(f'a/{d}/{k:02d}.jpg',quality=80,progressive=True)
def alpha_crop(f,box=None,pad=30,maxw=1400):
    im=Image.open(f).convert('RGBA')
    if box: im=im.crop(box)
    a=np.array(im)[...,3]; ys,xs=np.where(a>8)
    x0,x1,y0,y1=max(xs.min()-pad,0),min(xs.max()+pad,im.width),max(ys.min()-pad,0),min(ys.max()+pad,im.height)
    im=im.crop((x0,y0,x1,y1)); 
    if im.width>maxw: im=im.resize((maxw,int(im.height*maxw/im.width)),Image.LANCZOS)
    return im
R=U+'Claude/onda/03_pro/renders/'
for n in ['pro2_frente','pro2_hero','pro2_perfil','pro2_trasera']:
    alpha_crop(R+n+'.png').save(f'a/i/{n}.webp',quality=86)
for n in ['pro2_det_led','pro2_det_usb','pro2_det_vincha','pro2_det_cable']:
    comp(R+n+'.png',(1200,1200)).save(f'a/i/{n}.jpg',quality=84)
# lineup crops from final close-up
F=U+'onda/cy_linea/final/0055.png'
im=Image.open(F); print('final',im.size)
