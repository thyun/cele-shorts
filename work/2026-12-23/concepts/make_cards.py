"""First-screen mockups: real frame + title + first caption, in the shorts' own layout."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
tmp=Path(tempfile.mkdtemp()); (tmp/"p.json").write_text('{"shorts":[]}')
os.environ|={"SHORTS_PLAN":str(tmp/"p.json"),"SHORTS_SOURCE":"x","SHORTS_OUTPUT":str(tmp),"SHORTS_PNG":str(tmp)}
sys.path.insert(0,str(ROOT/"shorts"))
import build,layout
from PIL import Image,ImageFilter,ImageEnhance
C=[("1_seoinyoung","seo1",42.05,(.17,.02,.68,.91),"서인영이 이혼할 때\n유일하게 안고 나온 것",["유일하게"],["서인영"],"어, 저거만 들고 나왔어","개과천선 서인영"),
("2_ryuhyunjin","ryu2",42.1,(.26,.06,.74,.80),"류현진 찐팬이 눈앞의\n류현진을 못 알아봄",["못 알아봄"],["류현진"],"물건 한번 확인해 보세요","배지현 BaeJihyun"),
("3_choieunkyung","choi1",17.0,(.17,.0,.77,.82),"다이소 휴지통 바닥에\n구멍이 뚫린 이유",["구멍이 뚫린"],["다이소"],"이게 뭐냐면","최은경의 관리사무소")]
cards=[]
for name,clip,t,(x0,y0,x1,y1),title,hi,names,cap,src in C:
    f=tmp/f"{name}.png"; subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",str(HERE/f"{clip}.mp4"),"-frames:v","1",str(f)],check=True)
    im=Image.open(f).convert("RGB"); w,h=im.size
    s=1920/h; bg=im.resize((round(w*s),1920)); l=(bg.width-1080)//2; bg=ImageEnhance.Brightness(bg.crop((l,0,l+1080,1920)).filter(ImageFilter.GaussianBlur(40))).enhance(.7)
    fg=im.crop((round(w*x0),round(h*y0),round(w*x1),round(h*y1))); fg=fg.resize((1080,round(1080*fg.height/fg.width)),Image.LANCZOS)
    bg.paste(fg,(0,(1920-fg.height)//2-40)); bg=bg.convert("RGBA")
    p=str(tmp/"o.png"); short={"id":name,"title":title,"title_highlights":hi,"title_names":names,"highlight_color":[1.0,.55,.35],"source":src}
    build.title_png(p,short); bg.alpha_composite(Image.open(p))
    build.text_png(p,cap,build.caption_font(cap),build.CAPTION_Y,(255,255,255,255),build.CAPTION_STROKE,center=True); bg.alpha_composite(Image.open(p))
    build.text_png(p,f"출처: {src}",layout.SOURCE_SIZE,layout.SOURCE_Y,(255,255,255,255),layout.SOURCE_STROKE,center=True,face=layout.ui_font); bg.alpha_composite(Image.open(p))
    bg=bg.convert("RGB"); bg.save(HERE/f"card_{name}.png"); cards.append(bg.resize((540,960)))
sheet=Image.new("RGB",(540*3+40,960),"white")
for i,c in enumerate(cards): sheet.paste(c,(i*560,0))
sheet.save(HERE/"cards.png")
