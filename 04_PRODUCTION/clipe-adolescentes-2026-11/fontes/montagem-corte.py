import subprocess, numpy as np, json, sys, os
S=os.path.dirname(os.path.abspath(__file__))
SRC="/Volumes/Jessé_Lima/05_DEV/Pibac/06_MEDIA/videos/Video Musica dos Adolecentes /Cenas osmos/"
F={"A":SRC+"cena aberta completa.MP4","F":SRC+"cenas pro final.MP4","D":SRC+"cenas so de detlhes instrumentos .MP4"}
FPS=24000/1001; T0=3.6; TSW=122.30; M2SW=17.00; OSW=TSW-T0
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
GA="eq=contrast=1.06:saturation=1.12:gamma=1.10"; GD="eq=contrast=1.05:saturation=1.08:gamma=1.28"
# (inicio em tempo de saída, camera, crop)
E=[(o_T(3.6),"D",N),(o_T(9.6),"A",W),(o_T(15.0),"D",N),(o_T(19.3),"A",L),(o_T(27.0),"D",N),(o_T(30.0),"A",W),
(o_T(34.3),"A",L),(o_T(38.2),"D",N),(o_T(42.0),"A",W),(o_T(50.6),"D",N),(o_T(53.4),"A",C),(o_T(56.8),"A",R),
(o_T(64.5),"D",N),(o_T(68.6),"A",W),(o_T(72.4),"A",C),(o_T(80.0),"A",W),(o_T(87.9),"D",N),(o_T(91.6),"A",R),
(o_T(95.4),"D",N),(o_T(99.1),"A",W),(o_T(104.5),"A",C),(o_T(112.6),"A",W),(o_T(117.0),"D",N),
(o_M(17.0),"F",N),(o_M(28.6),"D",N),(o_M(31.5),"F",N),(o_M(42.0),"D",N),(o_M(46.5),"F",N),(o_M(50.1),"D",N),(o_M(52.0),"F",N)]
OEND=o_M(67.5)
if __name__=="__main__":
    fr=[round(e[0]*FPS) for e in E]+[round(OEND*FPS)]
    lst=[]
    for i,(o,cam,crop) in enumerate(E):
        n=fr[i+1]-fr[i]; o0=fr[i]/FPS; st=src_t(cam,o0+1e-6)
        vf=",".join(x for x in [crop,"scale=1920:1080:flags=lanczos",GD if cam=="D" else GA,"format=yuv420p"] if x)
        out=f"{S}/seg/{i:02d}.mp4"; lst.append(f"file '{out}'")
        print(i,cam,"o=%.2f src=%.2f n=%d"%(o0,st,n),flush=True)
        if len(sys.argv)>1 and str(i) not in sys.argv[1:]: continue
        subprocess.run(["ffmpeg","-v","error","-y","-ss","%.4f"%st,"-i",F[cam],"-map","0:v:0","-frames:v",str(n),"-vf",vf,"-r","24000/1001",
            "-c:v","h264_videotoolbox","-b:v","45M","-an",out],check=True)
    open(f"{S}/seg/list.txt","w").write("\n".join(lst))
    print("total frames",fr[-1],"dur",fr[-1]/FPS)
