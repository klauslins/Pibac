# -*- coding: utf-8 -*-
# Estilo medido no reel de referencia (thiagofinch, 23/12/2026):
# blocos de 2-4 palavras, caixa baixa, sans bold pesada, branco com a palavra forte
# em bege-dourado. Aqui o bege nasce do terra da marca (#A68A69) clareado para 74%.
import json, os, colorsys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
T=json.load(open("transcricao.json"))["0435"]
tok=json.load(open('/Volumes/Jessé_Lima/05_DEV/Pibac/00_BRAND/tokens/tokens.json'))
# 24/12: o Klaus reprovou o bege (some na camisa clara) e depois o azul da marca.
# Escolheu legenda toda branca: o destaque fica so no tamanho dos 4 momentos de impacto.
DEST=None
BRANCO="#FFFFFF"
F="/Users/klaus/Library/Fonts/"
NORM=ImageFont.truetype(F+"Montserrat-ExtraBold.ttf",62)
BIG =ImageFont.truetype(F+"Montserrat-ExtraBold.ttf",84)
W,H=1080,1920; Y=1196; LARG=640; OFF=1.15; DUR=95.45
FIX={"Emmanuel":"Emanuel"}
# momentos de impacto: so a palavra, grande e na cor
REALCE=[(25.80-OFF,27.30-OFF,"Jesus"),(32.70-OFF,34.38-OFF,"Deus conosco"),
        (46.35-OFF,47.95-OFF,"Emanuel"),(88.60-OFF,90.10-OFF,"Feliz Natal")]
# palavras que ganham cor no texto corrido, no maximo uma por bloco e
# com 5 s de intervalo, para nao virar pisca-pisca
FORTES={"natal","natal.","natal,","jesus","salvador","salvador,","cristo","cristo,",
        "esperança","eterna.","nascimento","emanuel"}
LIG={"a","e","o","de","do","da","que","em","no","na","um","uma","os","as","ao","se","por"}
med=ImageDraw.Draw(Image.new("RGB",(10,10)))
larg=lambda s,f: med.textbbox((0,0),s,font=f)[2]
pal=[(a-OFF,b-OFF,w.strip()) for s in T for a,b,w in s["pal"] if w.strip()]
# o whisper ancorou a 1a palavra num blip de ruido aos 0,46 s; a fala so comeca em 1,40 s.
# as palavras que caem antes do corte sao recuperadas no inicio do 1o bloco visivel.
_pre=[w for a,b,w in pal if b<=0.05]
pal=[(max(a,0.22),b,w) for a,b,w in pal if b>0.05]
if _pre and pal:
    pal[0]=(0.22, pal[0][1], " ".join(_pre+[pal[0][2]]))
_p=[]
for a,b,w in pal:
    if w.lower().startswith("luz") and _p and _p[-1][2].lower().rstrip(",.")=="dará":
        _p.append((a,b,"à "+w))
    else: _p.append((a,b,w))
pal=_p
em_realce=lambda a,b: any(not(b<=ri or a>=rf) for ri,rf,_ in REALCE)

blocos=[]; cur=[]
for a,b,w in pal:
    if em_realce(a,b):
        if cur: blocos.append(cur); cur=[]
        continue
    cand=cur+[(a,b,w)]
    if cur and (larg(" ".join(x[2] for x in cand),NORM)>LARG or a-cur[-1][1]>0.55):
        mover=[]
        while len(cur)>2 and cur[-1][2].strip(",.;:!?").lower() in LIG:
            mover.insert(0,cur.pop())
        blocos.append(cur); cur=mover+[(a,b,w)]
    else: cur=cand
if cur: blocos.append(cur)

itens=[(c[0][0], c[-1][1]+0.16, [x[2] for x in c], "n") for c in blocos if c]
itens+=[(ri,rf,[tx],"d") for ri,rf,tx in REALCE]
itens.sort()
fin=[]
for i,(a,b,ws,k) in enumerate(itens):
    if i+1<len(itens): b=min(b, itens[i+1][0]-0.02)
    if b<=a+0.1: continue
    fin.append((a,b,ws,k))

# funde blocos curtos demais com o vizinho que melhor couber (evita piscar)
MIN=0.58
mudou=True
while mudou:
    mudou=False
    for i,(a,b,ws,k) in enumerate(fin):
        if k!="n" or (b-a)>=MIN: continue
        cands=[]
        if i>0 and fin[i-1][3]=="n": cands.append((i-1,i))
        if i+1<len(fin) and fin[i+1][3]=="n": cands.append((i,i+1))
        cands=[(p,q) for p,q in cands
               if larg(" ".join(fin[p][2]+fin[q][2]),NORM)<=LARG+170]
        if not cands: continue
        p,q=min(cands, key=lambda pq: larg(" ".join(fin[pq[0]][2]+fin[pq[1]][2]),NORM))
        fin[p:q+1]=[(fin[p][0], fin[q][1], fin[p][2]+fin[q][2], "n")]
        mudou=True; break

FAIXA_Y0, FAIXA_H = 1130, 250
FPS=30; FADE=0.12

def monta(ws,k,ult_cor,a):
    fnt=BIG if k=="d" else NORM
    if k=="d":
        partes=[(ws[0],BRANCO)]; usou=False
    else:
        partes=[(w,BRANCO) for w in ws]; usou=False
        partes=[(t+(" " if i<len(partes)-1 else ""),c) for i,(t,c) in enumerate(partes)]
    tot=sum(larg(t,fnt) for t,_ in partes)
    x=(W-tot)//2; y=Y-(30 if k=="d" else 0)-FAIXA_Y0
    img=Image.new("RGBA",(W,FAIXA_H),(0,0,0,0))
    sob=Image.new("RGBA",(W,FAIXA_H),(0,0,0,0)); ds=ImageDraw.Draw(sob); xx=x
    for t,_ in partes: ds.text((xx,y),t,font=fnt,fill=(0,0,0,205)); xx+=larg(t,fnt)
    img=Image.alpha_composite(img, sob.filter(ImageFilter.GaussianBlur(15)))
    dd=ImageDraw.Draw(img); xx=x
    for t,c in partes: dd.text((xx,y),t,font=fnt,fill=c); xx+=larg(t,fnt)
    return np.asarray(img,dtype=np.float32), usou

import numpy as np, subprocess
camadas=[]; ult_cor=-99.0; ncor=0
for a,b,ws,k in fin:
    a=max(a,0.0)
    ws=[FIX.get(w,w) for w in ws]
    arr,usou=monta(ws,k,ult_cor,a)
    if usou or k=="d":
        if usou: ult_cor=a; ncor+=1
    camadas.append((a,b,arr))

NF=int(round(DUR*FPS))
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba",
    "-s",f"{W}x{FAIXA_H}","-r",str(FPS),"-i","-","-c:v","qtrle","legendas.mov"],
    stdin=subprocess.PIPE)
vazio=np.zeros((FAIXA_H,W,4),dtype=np.float32)
for f in range(NF):
    t=f/FPS
    out=vazio.copy()
    for a,b,arr in camadas:
        if t < a-FADE/2 or t > b+FADE/2: continue
        if t < a+FADE/2:   al=(t-(a-FADE/2))/FADE
        elif t > b-FADE/2: al=((b+FADE/2)-t)/FADE
        else:              al=1.0
        al=min(max(al,0.0),1.0)
        if al<=0: continue
        src=arr.copy(); src[...,3]*=al
        sa=src[...,3:4]/255.0; da=out[...,3:4]/255.0
        oa=sa+da*(1-sa)
        with np.errstate(invalid="ignore",divide="ignore"):
            rgb=np.where(oa>0,(src[...,:3]*sa+out[...,:3]*da*(1-sa))/np.maximum(oa,1e-6),0)
        out=np.concatenate([rgb,oa*255.0],axis=2)
    p.stdin.write(np.clip(out,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
print("legenda toda branca; destaque so pelo tamanho")
print(f"{len(fin)} blocos · {sum(1 for x in fin if x[3]=='d')} grandes · {ncor} palavras na cor")
print(f"camada: faixa y {FAIXA_Y0}-{FAIXA_Y0+FAIXA_H}, crossfade de {FADE*1000:.0f} ms, {NF} quadros")
