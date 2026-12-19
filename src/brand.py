"""Foto de perfil y banner de Modo Desastre."""
import math, random
from PIL import Image, ImageDraw
import chars as C
OUT="/home/user/youtube/"
# Foto de perfil 800x800: B-0T0 con tostadas saltando
av=Image.new("RGB",(800,800),(255,206,40)); d=ImageDraw.Draw(av)
for i in range(16):
    a=i*22.5; d.pieslice([-500,-500,1300,1300],a,a+11,fill=(255,170,30))
C.boto(d,400,800,k=1.75,eyes="happy",toast=True)
av.save(OUT+"foto_perfil.png")
# Banner 2560x1440 (zona segura central 1546x423)
W,H=2560,1440
bn=Image.new("RGB",(W,H)); d=ImageDraw.Draw(bn)
for y in range(H):
    k=y/H; d.line([(0,y),(W,y)],fill=(int(124+(255-124)*k*0.6),int(58+(92-58)*k),int(237-(237-168)*k)))
random.seed(5)
for _ in range(60):
    x=random.randint(0,W); y=random.randint(0,H); r=random.randint(10,40)
    d.ellipse([x-r,y-r,x+r,y+r],fill=random.choice([(255,206,40),(60,240,255),(255,255,255)]))
fl=H//2+205
C.bruno(d,W//2-640,fl,k=0.62,mood="happy",arms_up=True)
C.boto(d,W//2+500,fl,k=0.62,eyes="happy",toast=True)
C.abuela(d,W//2+690,fl,k=0.62,mood="smug")
d.text((W//2-60,H//2-40),"MODO DESASTRE",font=C.font(112),fill=(255,206,40),anchor="mm",stroke_width=16,stroke_fill=C.OUT)
d.text((W//2-60,H//2+75),"Planes infalibles que salen FATAL",font=C.font(50),fill="white",anchor="mm",stroke_width=7,stroke_fill=C.OUT)
bn.save(OUT+"banner.png")
pv=bn.copy(); dd=ImageDraw.Draw(pv); dd.rectangle([W/2-773,H/2-211,W/2+773,H/2+211],outline="red",width=6)
pv.resize((1280,720)).save("/tmp/claude-0/s/143769910906/scratchpad/bp.png")
av.resize((300,300)).save("/tmp/claude-0/s/143769910906/scratchpad/ap.png")
