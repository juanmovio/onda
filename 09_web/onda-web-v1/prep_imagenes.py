from PIL import Image
U='/mnt/user-data/uploads/'
BG=(19,18,17,255)
def comp(im):
    im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,BG); bg.alpha_composite(im); return bg.convert('RGB')
def save(im,n,w=1200,q=84):
    if im.width>w: im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    im.save('a/i/'+n+'.jpg',quality=q,progressive=True); print(n,im.size)
F=comp(Image.open(U+'onda/cy_linea/final/0055.png'))
save(F,'linea',1920,82)
save(F.crop((110,470,950,900)),'ola_card',1000)
save(F.crop((790,0,1490,690)),'pro_card',900)
rf='/tmp/rf/'
crops={'u_16.6':(0,200,1080,1280),'u_1.0':(0,300,1080,1650),'p_9.3':(0,250,1080,1600),'p_1.6':(0,300,1080,1650),'p_4.0':(0,80,1080,1430),'o_5.3':(0,250,1080,1600),'o_9.3':(0,420,1080,1240),'o_3.5':(0,80,1080,1430),'o_10.5':(0,300,1080,1100),'p_10.5':(0,150,1080,1500),'u_17.4':(0,150,1080,1500)}
for k,b in crops.items(): save(Image.open(rf+k+'.png').convert('RGB').crop(b),'r_'+k.replace('.','_'),1080)
save(Image.open(U+'Claude/onda/06_behance/mockup_uno_v3_0001.png').convert('RGB'),'uno_mockup',1800,82)
save(comp(Image.open(U+'Claude/onda/06_behance/editorial_pro_v4_0001.png')).crop((300,150,2150,2350)),'pro_penumbra',1100)
t=comp(Image.open(U+'Claude/onda/02_uno/renders/logo_tapa2_0560.png')); save(t.crop((0,420,1080,1500)),'uno_tapa',1080)
