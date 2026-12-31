import subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, "shorts")
import layout
J = "work/2026-12-31/multi-source-test"; R = f"{J}/renders/multi-source-test"
def gothic(size, style):
    for i in range(20):
        f = ImageFont.truetype(layout.UI_FONT, size, index=i)
        if f.getname() == ("Apple SD Gothic Neo", style): return f
def base(kind):
    subprocess.run(["ffmpeg","-v","error","-y","-ss","73.0","-i",f"{J}/long.mp4","-frames:v","1",f"{R}/still.png"],check=True)
    im = Image.open(f"{R}/still.png").convert("RGB"); w,h = im.size
    bg = im.resize((round(w*1920/h),1920)); l=(bg.width-1080)//2
    bg = bg.crop((l,0,l+1080,1920)).filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v*.75))
    sq = im.crop(((w-h)//2,0,(w+h)//2,h)).resize((1080,1080)) if kind=="shot" else Image.open(f"{R}/t1_insert1.png").resize((1080,1082))
    bg.paste(sq,(0,380)); bg = bg.convert("RGBA")
    for n in ("t1_title.png","t1_source1.png"): bg.alpha_composite(Image.open(f"{R}/{n}"))
    return bg
T, Y = "틀보다 큰 걸 써야 잘 붙어요", layout.CAPTION_Y
def text(im, f, fill, stroke=0, shadow=None, box=None, y=Y):
    d = ImageDraw.Draw(im); b = d.textbbox((540,y),T,font=f,anchor="mm")
    if box:
        px,py,r,c = box; lay = Image.new("RGBA",im.size); ImageDraw.Draw(lay).rounded_rectangle((b[0]-px,b[1]-py,b[2]+px,b[3]+py),r,fill=c); im.alpha_composite(lay)
    if shadow:
        lay = Image.new("RGBA",im.size); ImageDraw.Draw(lay).text((540,y+3),T,font=f,anchor="mm",fill=(0,0,0,255),stroke_width=shadow,stroke_fill=(0,0,0,255))
        lay = lay.filter(ImageFilter.GaussianBlur(9)); im.alpha_composite(lay); im.alpha_composite(lay)
    ImageDraw.Draw(im).text((540,y),T,font=f,anchor="mm",fill=fill,stroke_width=stroke,stroke_fill=(0,0,0,255))
S = [("현재", lambda im: text(im, layout.font(58),"white",box=(40,24,28,(0,0,0,184)))),
     ("A", lambda im: text(im, gothic(64,"Bold"),"white",shadow=5)),
     ("B", lambda im: text(im, gothic(56,"Bold"),(25,25,28),box=(30,20,14,(255,255,255,245)))),
     ("C", lambda im: text(im, layout.font(70),(255,232,120),stroke=8))]
sheet = Image.new("RGB",(4*560+20,2*600+90),"white"); d = ImageDraw.Draw(sheet)
for c,(n,f) in enumerate(S):
    d.text((20+c*560+270,45),n,font=gothic(48,"Bold"),fill="black",anchor="mm")
    for r,k in enumerate(("shot","insert")):
        im = base(k); f(im); sheet.paste(im.convert("RGB").crop((0,640,1080,1740)).resize((540,550)),(20+c*560,90+r*600))
sheet.save(f"{J}/narration_styles.png")
