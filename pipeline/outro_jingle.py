import numpy as np, wave
SR=48000; D=3.5; t=np.arange(int(SR*D))/SR; out=np.zeros_like(t)
rng=np.random.default_rng(1)
# whoosh 0-0.5 : bruit filtré qui monte
n=rng.standard_normal(len(t)); env=np.exp(-((t-0.3)/0.15)**2)
k=np.ones(40)/40; wh=np.convolve(n,k,'same')-np.convolve(n,np.ones(400)/400,'same')
out+=0.35*wh*env
def note(f,st,dur,a=0.3,dec=3.0):
    m=(t>=st); tt=t-st; e=np.where(m,np.exp(-tt*dec)*np.minimum(tt/0.01,1),0)
    return a*e*(np.sin(2*np.pi*f*tt)+0.4*np.sin(2*np.pi*2*f*tt)+0.15*np.sin(2*np.pi*3*f*tt))
# accords majeurs doux (do maj -> sol) type lo-fi
out+=note(65.4,0.45,2.5,0.5,2.0)   # basse
for f in (261.6,329.6,392.0): out+=note(f,0.5,2,0.12,2.2)
for f in (392.0,493.9,587.3): out+=note(f,1.35,2,0.12,1.8)
out+=note(783.99,1.38,1,0.06,4)
out*=np.where(t>3.0,np.clip(1-(t-3.0)/0.5,0,1),1)
out=out/np.max(np.abs(out))*0.5
s=(np.stack([out,out],1)*32767).astype(np.int16)
import os
w=wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'outro-jingle.wav'),'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(s.tobytes()); w.close()
