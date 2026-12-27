import subprocess, numpy as np, json, sys, os
S=os.path.dirname(os.path.abspath(__file__))
SRC="/Volumes/Jessé_Lima/05_DEV/Pibac/06_MEDIA/videos/Video Musica dos Adolecentes /Cenas osmos/"
F={"A":SRC+"cena aberta completa.MP4","F":SRC+"cenas pro final.MP4","D":SRC+"cenas so de detlhes instrumentos .MP4"}
PX={"A":S+"/px/aberta.mp4","F":S+"/px/final.mp4","D":S+"/px/detalhes.mp4"}
FPS=24000/1001; T0=3.6; TSW=122.30; M2SW=17.00; OSW=TSW-T0; H=14
d3x=[6,14,22,30,38,46,54,62,70,78,86,94,102,110,126,134,142,150,158]
d3y=[35.88,35.77,35.69,35.55,35.53,35.55,35.71,35.73,35.73,35.83,35.73,35.67,35.61,35.56,35.79,35.87,36.01,36.17,36.28]
d2x=[0,6,12,18,24,30,36,42,48,54]; d2y=[105.15,105.23,105.26,105.30,105.38,105.50,105.51,105.59,105.56,105.57]
def o_T(T): return T-T0
def o_M(m): return m-M2SW+OSW
def src_t(cam,o):
    if o<OSW:
        T=o+T0
        if cam=="A": return T+2.80
        if cam=="D": return T+np.interp(T,d3x,d3y)-38.50
    else:
        m=o-OSW+M2SW
        if cam=="F": return m+7.25
        if cam=="D": T=m+np.interp(m,d2x,d2y); return T+np.interp(T,d3x,d3y)-38.50
    raise Exception((cam,o))
W="crop=3456:1944:192:150"; C="crop=2720:1530:760:560"; L="crop=2080:1170:0:680"; R="crop=2080:1170:1760:680"; N=None
# (inicio, camera, crop, transicao de entrada, movimento)
E=[(o_T(3.6),"D",N,None),(o_T(9.6),"A",W,"fade-desfoque"),(o_T(15.0),"D",N,None),(o_T(19.3),"A",L,"vazamento-luz"),(o_T(27.0),"D",N,None),(o_T(30.0),"A",W,None),
(o_T(34.3),"A",L,None),(o_T(38.2),"D",N,"tremida"),(o_T(42.0),"A",W,"flash-desfoque"),(o_T(50.6),"D",N,None),(o_T(53.4),"A",C,None),(o_T(56.8),"A",R,"empurra-esquerda"),
(o_T(64.5),"D",N,None),(o_T(68.6),"A",W,"zoom-sai"),(o_T(72.4),"A",C,None),(o_T(80.0),"A",W,"dissolve"),(o_T(87.9),"D",N,"tremida"),(o_T(91.6),"A",R,None),
(o_T(95.4),"A",C,None),(o_T(99.1),"A",W,"zoom-entra"),(o_T(104.5),"A",C,"luz-lenta"),(o_T(112.6),"A",W,"dissolve"),(o_T(117.0),"D",N,"fade-desfoque"),
(o_M(17.0),"F",N,"vazamento-luz"),(o_M(28.6),"D",N,None),(o_M(31.5),"F",N,None),(o_M(40.0),"F",N,"flash-desfoque"),(o_M(42.0),"D",N,None),(o_M(46.5),"F",N,"zoom-entra")]
OEND=o_M(63.3)
def stats(cam,ss,dur):
    r=subprocess.run(["ffmpeg","-v","error","-ss","%.2f"%ss,"-t","%.2f"%dur,"-i",PX[cam],"-vf","fps=3,scale=160:90","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,90,160,3).astype(float)/255; y=(a*[.2126,.7152,.0722]).sum(-1)
    return np.percentile(y,50), a.mean((0,1,2))
def grade(cam,ss,dur):
    p50,rgb=stats(cam,ss,dur)
    g=float(np.clip(np.log(max(p50,.03))/np.log(0.33),1.2,1.85))   # p50 -> ~0.33
    f=[]
    if cam=="D":   # puxa o azul dos detalhes para perto da tomada aberta (B/G 1.39), meia correção
        k=float(np.clip((1.39/(rgb[2]/rgb[1]))**0.5,0.80,1.0)); f.append("colorchannelmixer=bb=%.3f:rr=%.3f"%(k,1+(1-k)*0.5))
        if g>1.5: f.append("hqdn3d=3:2:4:3")
    xs=[0,.06,.12,.25,.4,.55,.7,.85,1]; pts=" ".join("%.3f/%.3f"%(x,min(1,x**(1/g))) for x in xs)
    f.append("curves=all='%s'"%pts); f.append("split[ga][gb];[gb]lut3d='%s/luts/l10.cube'[gc];[ga][gc]blend=all_mode=normal:all_opacity=0.7"%S); f.append("eq=contrast=1.03:saturation=1.06"); f.append("unsharp=7:7:0.3")
    return ",".join(f),g
if __name__=="__main__":
    fr=[round(e[0]*FPS) for e in E]+[round(OEND*FPS)]; shots=[]
    only=sys.argv[1:]
    for i,(o,cam,crop,tr) in enumerate(E):
        n=fr[i+1]-fr[i]; o0=fr[i]/FPS; st=src_t(cam,o0+1e-6); pre=min(H,int(st*FPS)); post=H
        gf,g=grade(cam,st,n/FPS)
        vf=",".join(x for x in [crop,"scale=3840:2160:flags=lanczos",gf,"setpts=N/24/TB","format=yuv420p"] if x)
        out=f"{S}/pub4k/s{i:02d}.mp4"; shots.append({"file":f"s{i:02d}.mp4","start":fr[i],"n":n,"pre":pre,"post":post,"cam":cam,"crop":bool(crop),"trans":tr})
        print(i,cam,"o=%.2f src=%.2f n=%d g=%.2f %s"%(o0,st,n,g,tr or ""),flush=True)
        if only and str(i) not in only: continue
        subprocess.run(["ffmpeg","-v","error","-y","-ss","%.4f"%(st-pre/FPS),"-i",F[cam],"-map","0:v:0","-frames:v",str(pre+n+post),"-vf",vf,"-r","24",
            "-c:v","h264_videotoolbox","-b:v","110M","-g","12","-an",out],check=True)
    json.dump({"shots":shots,"total":fr[-1]},open(f"{S}/v2/shots.json","w"),indent=1)
    print("total",fr[-1],fr[-1]/FPS)
