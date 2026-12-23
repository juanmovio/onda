import numpy as np, subprocess, json
SR=48000; DUR=19.0; N=int(SR*DUR)
E='/mnt/user-data/uploads/Claude/onda/07_audio/efectos/'
def load(f, ss=0, t=None):
    cmd=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss else [])+(['-t',str(t)] if t else [])+['-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def sfx(n): return load(E+'sfx_'+n+'.mp3')
def pitch(x,r):
    if r==1: return x
    idx=np.arange(0,len(x)-1,r); i=idx.astype(int); f=(idx-i)[:,None]
    return x[i]*(1-f)+x[i+1]*f
mix=np.zeros((N,2),np.float32)
def put(x,t,g,on=0.02,pan=0.0):
    i=int(round((t-on)*SR)); x=x*g
    x=x*np.array([1-max(0,pan),1+min(0,pan)],np.float32)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i); mix[i:i+n]+=x[:n]
# music
m=load('/mnt/user-data/uploads/onda_musica/pixabay_620558.mp3',37.15,19)
m=m[:N]; m=np.pad(m,((0,N-len(m)),(0,0)))
t=np.arange(N)/SR
env=np.clip(t/1.2,0,1)*np.clip((19-t)/1.6,0,1)
# silence 8.0 -> 10.0 (hard stop with 40 ms fade, back in over 0.4 s from 10.0)
sil=np.ones(N,np.float32); sil[(t>=8.0)&(t<10.0)]=0
a=(t>=7.96)&(t<8.0); sil[a]=(8.0-t[a])/0.04
b=(t>=10.0)&(t<10.4); sil[b]=(t[b]-10.0)/0.4
mix+=m*(0.78*env*sil)[:,None]
# --- escuchá. letter by letter (keyboard key)
key=sfx('letra_tecla_102918')
for k,tt in enumerate(np.arange(0.75,1.63,0.125)):
    put(pitch(key,[1.0,1.06,0.96,1.1,1.0,1.04,0.94,1.12][k]),tt,0.55,on=0.05,pan=(-0.2 if k%2 else 0.2))
# --- más. más. más. (rising)
for k,(tt,n) in enumerate([(2.0,'letra_tap1_183897'),(2.5,'letra_tap4_183899'),(3.0,'letra_tap7_183903')]):
    put(pitch(sfx(n),1/(1.0+0.12*k)),tt,0.55+0.12*k)
# --- fuerte.
put(sfx('letra_punchy_boom_641759'),3.5,0.75); put(sfx('letra_tap12_183907'),3.5,0.45)
# --- graves: deep thump per letter
kg=sfx('letra_kick_grave_494833')
for k,tt in enumerate([4.0,4.25,4.5,4.75,5.0,5.25]):
    put(pitch(kg,1/(0.95+0.05*k)) if k else kg,tt,0.42)
put(sfx('whoosh_sub_384631'),2.9,0.3,on=0.0)
# --- agudos: thin high ticks per letter
tk=sfx('letra_tap9_183908')
for k in range(6):
    put(pitch(tk,1.5+0.12*k),6.0+k*0.09,0.32,pan=(-0.35 if k%2 else 0.35))
# --- (silencio: nothing)
# --- logo: red point, isotype draws, onda letters
put(sfx('letra_msg_pop_638350'),10.0,0.45,on=0.02)
put(sfx('whoosh_reverse_161307'),10.45,0.45,on=0.0)
ps=sfx('letra_pop_suave_348820')
for k,tt in enumerate([11.15,11.27,11.39,11.51]):
    put(pitch(ps,1/(1.0+0.06*k)),tt,0.55,on=0.05)
put(sfx('braam_176441'),11.7,0.65,on=0.0)
# --- drop words, one hit each
taps=['letra_tap1_183897','letra_tap4_183899','letra_tap7_183903','letra_tap12_183907']
for k,tt in enumerate(np.arange(12.0,15.6,0.5)):
    put(sfx(taps[k%4]),tt,0.42)
put(sfx('impact_boom05_352465'),15.65,0.3,on=0.0)
# --- final: wordmark, tagline typing, footer
put(sfx('letra_pop_info_197872'),16.9,0.5); put(sfx('letra_sub_boom_627605'),16.9,0.3)
ty=load(E+'sfx_letra_tipeo_356116.mp3',5.2,0.85)
ty=ty*np.clip(np.minimum(np.arange(len(ty))/2400,(len(ty)-np.arange(len(ty)))/4800),0,1)[:,None]
put(ty,17.4,0.35,on=0.0)
put(key,18.0,0.35,on=0.05)
# master: gentle limiter + level
pk=np.abs(mix).max(); mix=np.tanh(mix/pk*1.2)/np.tanh(1.2)*0.8
import wave
w=wave.open('subilo_v3.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes()); w.close()
