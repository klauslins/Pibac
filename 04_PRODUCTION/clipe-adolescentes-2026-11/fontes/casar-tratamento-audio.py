import numpy as np, wave
def ld(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64).reshape(-1,w.getnchannels())/32768
o=ld("au/old1.wav").mean(1); n=ld("au/new1.wav"); m=min(len(o),len(n)); o=o[:m]; n=n[:m]
N=32768; hop=N//4; win=np.hanning(N)
# usa só o trecho com música (4s..163s)
idx=range(4*48000,163*48000-N,hop)
Sxx=np.zeros(N//2+1); Sxy=np.zeros((2,N//2+1),complex); Syy=np.zeros((2,N//2+1))
for i in idx:
    X=np.fft.rfft(o[i:i+N]*win); Sxx+=np.abs(X)**2
    for c in (0,1):
        Y=np.fft.rfft(n[i:i+N,c]*win); Sxy[c]+=np.conj(X)*Y; Syy[c]+=np.abs(Y)**2
H=Sxy/(Sxx+1e-9*Sxx.max()); coh=np.abs(Sxy)**2/(Sxx*Syy+1e-20)
f=np.fft.rfftfreq(N,1/48000)
for lo,hi in [(40,120),(120,500),(500,2000),(2000,8000),(8000,16000)]:
    k=(f>=lo)&(f<hi); print("%5d-%5d Hz  ganho L %.1f dB R %.1f dB  coerência L %.2f R %.2f"%(lo,hi,20*np.log10(np.abs(H[0,k]).mean()),20*np.log10(np.abs(H[1,k]).mean()),coh[0,k].mean(),coh[1,k].mean()))
H[:,f>19000]=0
ir=np.fft.irfft(H,N,axis=1); ir=np.roll(ir,N//8,axis=1)[:, :N//2]*np.r_[np.hanning(N//8)[:N//16],np.ones(N//2-N//8),np.hanning(N//8)[N//16:]][None,:]  # janela causal+pré-eco curto
def apply(x):
    out=[]
    for c in (0,1):
        L=len(x)+ir.shape[1]; M=1<<int(np.ceil(np.log2(L))); y=np.fft.irfft(np.fft.rfft(x,M)*np.fft.rfft(ir[c],M),M)[N//8:N//8+len(x)]; out.append(y)
    return np.stack(out,1)
# validação: aplicar no original longo e comparar com o tratado
p=apply(o); a=slice(10*48000,160*48000)
for c,nm in ((0,"L"),(1,"R")):
    res=n[a,c]-p[a,c]; print("validação %s: residual %.1f dB (0 dB = nada explicado)"%(nm,10*np.log10((res**2).mean()/(n[a,c]**2).mean())))
print("corr LR  tratado real %.3f  | reproduzido %.3f"%(np.corrcoef(n[a,0],n[a,1])[0,1],np.corrcoef(p[a,0],p[a,1])[0,1]))
def rms(x): return 20*np.log10(np.sqrt((x**2).mean()))
print("rms real %.1f reproduzido %.1f"%(rms(n[a]),rms(p[a])))
# crista (para ver compressão/limiter)
def crest(x): return 20*np.log10(np.abs(x).max()/np.sqrt((x**2).mean()))
print("crista: original %.1f dB, tratado real %.1f dB, reproduzido %.1f dB"%(crest(o[a]),crest(n[a]),crest(p[a])))
o2=ld("au/old2.wav").mean(1); y=apply(o2); pk=np.abs(y).max(); print("pico final tratado",pk)
y=np.clip(y/max(1.0,pk/0.98),-1,1); w=wave.open("au/mesa2_tratado.wav","w"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
