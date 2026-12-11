"""Outro WorldCut Daily (3,5 s, validée par Yohann le 11/12/2026), collée à la fin de chaque vidéo par flash.py.
Regénérer : python3 pipeline/outro_jingle.py puis python3 pipeline/outro.py (depuis la racine du dépôt)."""
import os, sys, subprocess, numpy as np, wave
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from PIL import Image, ImageDraw
from render import font, RED, BG
W,H,FPS,DUR=1080,1920,30,3.5
def eo(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c1=1.70158; c3=c1+1; return 1+c3*(x-1)**3+c1*(x-1)**2
fL=font("bi",150); fT=font("bi",54); fB=font("bi",62); fH=font("sb",44)
tmp=Image.new("RGB",(10,10)); td=ImageDraw.Draw(tmp)
wW=td.textlength("WORLDCUT",font=fL); wD=td.textlength("DAILY.",font=fL)
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",os.path.join(HERE,"outro-jingle.wav"),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest",os.path.join(HERE,"outro.mp4")],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)):
    t=i/FPS; im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    # red diagonal sweep
    s=eo(t/0.45); x0=-900+s*2400
    if t<0.7: d.polygon([(x0,0),(x0+500,0),(x0+100,H),(x0-400,H)],fill=RED)
    # dark red slanted band behind logo
    b=eo((t-0.25)/0.5)
    if b>0: d.polygon([(W-b*W,700),(W,700),(W,1010),(W-b*W-80,1010)],fill="#2A0306")
    # WORLDCUT from left
    a=eo((t-0.3)/0.5); cx=(W-wW)/2
    if a>0: d.text((cx-(1-a)*1200,560),"WORLDCUT",font=fL,fill="white")
    # DAILY. block from right
    a2=eo((t-0.45)/0.5)
    if a2>0:
        bx=(W-wD-60)/2+(1-a2)*1200; y=740
        d.polygon([(bx+20,y),(bx+wD+80,y),(bx+wD+60,y+175),(bx,y+175)],fill=RED)
        d.text((bx+30,y-5),"DAILY.",font=fL,fill="white")
    # tagline
    a3=eo((t-0.95)/0.4)
    if a3>0:
        tw=td.textlength("THE WORLD. IN SECONDS.",font=fT)
        col=tuple(int(10+(255-10)*a3) for _ in range(3))
        d.text(((W-tw)/2,1000+(1-a3)*40),"THE WORLD. IN SECONDS.",font=fT,fill=col)
    # subscribe pill
    a4=back((t-1.35)/0.45)
    if (t-1.35)>0:
        bw,bh=560*a4,120*a4; cxp,cyp=W/2,1290
        if bw>4:
            d.rounded_rectangle([cxp-bw/2,cyp-bh/2,cxp+bw/2,cyp+bh/2],radius=bh/2,fill=RED)
            if a4>0.85:
                txt="ABONNE-TOI"; tw=td.textlength(txt,font=fB); d.text((cxp-tw/2,cyp-38),txt,font=fB,fill="white")
    a5=eo((t-1.7)/0.4)
    if a5>0:
        tw=td.textlength("@worldcut_daily",font=fH); col=tuple(int(10+(210-10)*a5) for _ in range(3))
        d.text(((W-tw)/2,1400),"@worldcut_daily",font=fH,fill=col)
    # fade out
    f=1-eo((t-3.0)/0.5) if t>3.0 else 1
    if f<1: im=Image.blend(Image.new("RGB",(W,H),(0,0,0)),im,f)
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
