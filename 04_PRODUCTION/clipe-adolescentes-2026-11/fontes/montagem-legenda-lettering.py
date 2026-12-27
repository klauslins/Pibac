import sys, json, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import o_T, o_M, FPS, OEND, S
P="/Volumes/Jessé_Lima/05_DEV/Pibac/00_BRAND/"
tok=json.load(open(P+"tokens/tokens.json")); AZUL=tok["cor"]["marca"]["primaria"]["$value"]
FD=os.path.expanduser("~/Library/Fonts/")
def font(w,s): return ImageFont.truetype(FD+f"Montserrat-{w}.ttf",s)
TITULO="Adolescentes PIBAC"; SUB="Primeira Igreja Batista de Águas Claras"; DATA="gravado em 10 de novembro de 2026"
LT=[(19.43,"Chega de ficar parado aí no chão"),(23.2,"Levanta a cabeça e sinta a vibração"),(26.5,"A escuridão já foi, o tempo começou"),
(30.0,"Pode erguer a voz porque Sua luz chegou"),(34.34,"Brilha essa energia, deixa o som ecoar"),(38.2,"A glória do Senhor já começou a despertar"),
(42.04,"Brilhando, brilhando"),(45.74,"Quero brilhar como a luz"),(49.34,"Brilhando, brilhando"),(53.38,"Sempre brilhar por Jesus"),
(56.84,"A luz que acendeu em mim não vai se apagar"),(60.7,"Eu trago a mensagem que Deus mandou falar"),(64.48,"Se o mundo está no escuro, eu vou iluminar"),
(68.62,"Levanta e brilha, a reconciliação vai ecoar"),(72.4,"De braços abertos com a luz do Salvador"),(75.86,"A nossa juventude é a voz desse amor"),
(80.0,"Fomos escolhidos, o convite Ele assinou"),(83.78,"Enviados por um reino que nos libertou"),(87.86,"Como a voz de Cristo, temos uma missão"),
(91.6,"Levar a todo mundo a reconciliação"),(95.38,"Deus chama por nós, não dá pra recuar"),(99.12,"Em nome de Jesus o mundo vai se transformar"),(104.0,None),
(104.46,"No serviço do meu Rei"),(108.5,"Minha vida empregarei"),(112.58,"Gozo, paz, felicidade"),(115.8,"Tem quem serve ao meu bom Rei"),(121.3,None)]
LM=[(17.36,"A luz que acendeu em mim não vai se apagar"),(21.1,"Eu trago a mensagem que Deus mandou falar"),(24.74,"Se o mundo está no escuro, eu vou iluminar"),
(28.64,"Levanta e brilha, a reconciliação vai ecoar"),(32.52,"De braços abertos com a luz do Salvador"),(35.94,"A nossa juventude é a voz desse amor"),
(40.06,"Brilhando, brilhando"),(43.9,None),(47.9,"Brilhando, brilhando"),(51.9,"Sempre brilhar por Jesus"),(56.8,None)]
ev=[(o_T(t)-0.12,x) for t,x in LT]+[(o_M(t)-0.12,x) for t,x in LM]
caps=[(ev[i][0],ev[i+1][0]-0.06,ev[i][1]) for i in range(len(ev)-1) if ev[i][1]]
W,H=1920,1080
def text_layer(draw_fn):
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); draw_fn(ImageDraw.Draw(sh),(0,0,0,255),True)
    sh=sh.filter(ImageFilter.GaussianBlur(7)); a=sh.getchannel("A").point(lambda v:min(255,int(v*1.6))); sh.putalpha(a)
    tx=Image.new("RGBA",(W,H),(0,0,0,0)); draw_fn(ImageDraw.Draw(tx),(255,255,255,255),False)
    return Image.alpha_composite(sh,tx)
def cap_img(t):
    f=font("Bold",46)
    def d(dr,col,shadow): dr.text((W/2,972),t,font=f,fill=col,anchor="mm")
    return text_layer(d)
def title_img():
    def d(dr,col,shadow):
        if not shadow: dr.rectangle((120,792,126,968),fill=AZUL)
        dr.text((152,790),TITULO,font=font("Bold",84),fill=col,anchor="la")
        dr.text((154,896),SUB,font=font("Medium",34),fill=col,anchor="la")
        dr.text((154,944),DATA,font=font("Regular",26),fill=col if shadow else (255,255,255,215),anchor="la")
    return text_layer(d)
def end_img():
    im=Image.new("RGBA",(W,H),(10,20,28,150))
    lg=Image.open(P+"logo/horizontal/png/logo-h-branco-v1.png").convert("RGBA"); w=760; lg=lg.resize((w,int(lg.height*w/lg.width)),Image.LANCZOS)
    im.alpha_composite(lg,((W-w)//2,(H-lg.height)//2)); return im
def fade(im,a,dx=0):
    if a>=0.999 and dx==0: return im
    o=Image.new("RGBA",(W,H),(0,0,0,0)); o.paste(im,(dx,0)); al=o.getchannel("A").point(lambda v:int(v*a)); o.putalpha(al); return o
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
CI={t:cap_img(t) for t in set(c[2] for c in caps)}; TI=title_img(); EI=end_img()
TS,TE=6.35,11.05; ES=o_M(62.2)
blank=Image.new("RGBA",(W,H),(0,0,0,0)).tobytes()
def frame(t):
    layers=[]
    if TS<=t<TE:
        a=ease((t-TS)/0.6)*ease((TE-t)/0.45); layers.append(fade(TI,a,int(-28*(1-ease((t-TS)/0.6)))))
    for s,e,x in caps:
        if s<=t<e: layers.append(fade(CI[x],min(1,(t-s)/0.14,(e-t)/0.14)))
    if t>=ES: layers.append(fade(EI,ease((t-ES)/1.2)))
    if not layers: return blank
    im=layers[0]
    for l in layers[1:]: im=Image.alpha_composite(im,l)
    return im.tobytes()
if __name__=="__main__":
    if sys.argv[1]=="still":
        for t in sys.argv[2:]:
            t=float(t); Image.frombytes("RGBA",(W,H),frame(t)).save(f"{S}/cs/ov_{t:.1f}.png")
        sys.exit()
    N=round(OEND*FPS); out=sys.argv[1]
    af=("[1:a]atrim=3.6:122.32,asetpts=PTS-STARTPTS[a];[2:a]atrim=16.98:67.5,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=0.04:c1=tri:c2=tri,"
        f"volume={sys.argv[2]}dB,alimiter=limit=0.89:level=false,afade=t=in:d=0.25,afade=t=out:st={OEND-3.0}:d=3.0,aresample=48000[ao];"
        f"[0:v][3:v]overlay=format=auto,fade=t=in:d=0.5,fade=t=out:st={OEND-1.2}:d=1.2,format=yuv420p[vo]")
    A="/Volumes/Jessé_Lima/05_DEV/Pibac/06_MEDIA/videos/Video Musica dos Adolecentes /Cenas osmos/Audio pra encaixar no video/"
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-i",f"{S}/seg/cut.mp4","-i",A+"AUDIO-2026-11-10-22-45-28.mp3","-i",A+"AUDIO-2026-11-10-22-45-29 2.mp3",
        "-f","rawvideo","-pix_fmt","rgba","-s","1920x1080","-r","24000/1001","-i","-","-filter_complex",af,"-map","[vo]","-map","[ao]",
        "-c:v","libx264","-preset","medium","-crf","17","-maxrate","20M","-bufsize","40M","-c:a","aac","-b:a","256k","-movflags","+faststart","-shortest",out],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i/FPS))
    p.stdin.close(); sys.exit(p.wait())
