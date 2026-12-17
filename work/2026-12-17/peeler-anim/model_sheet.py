import sys, cairo
sys.path.insert(0, '.')
import characters as C
W, H = 2400, 1500
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)
ctx.set_source_rgb(0.97, 0.96, 0.93); ctx.paint()
man_expr = [dict(), dict(eyes="wide", brows="up", mouth="open", arms="up"),
            dict(eyes="squint", brows="furrow", mouth="wavy", arms="think"),
            dict(eyes="open", mouth="talk", talk=0.8, arms="phone", held=lambda c,x,y,s: C.phone(c,x,y-10*s,s))]
wom_expr = [dict(), dict(eyes="happy", mouth="grin", arms="up"),
            dict(eyes="open", brows="sad", mouth="o", arms="hold", held=lambda c,x,y,s: C.peeler(c,x,y,0.8*s,0.3,broken=1.0)),
            dict(eyes="open", mouth="talk", talk=0.6, arms="phone", held=lambda c,x,y,s: C.phone(c,x,y-10*s,s))]
for i, e in enumerate(man_expr):
    C.draw_man(ctx, 220 + i * 300, 700, 0.55, **e)
for i, e in enumerate(wom_expr):
    C.draw_woman(ctx, 220 + i * 300, 1420, 0.55, **e)
C.peeler(ctx, 1450, 420, 1.2)
C.peeler(ctx, 1700, 420, 1.2, broken=0.8)
C.phone(ctx, 1950, 380, 1.4)
C.potato(ctx, 2200, 350, 1.2); C.potato(ctx, 2200, 520, 1.2, peeled=True)
C.parcel(ctx, 1550, 1150, 1.0)
C.laptop(ctx, 2050, 1250, 0.9)
surf.write_to_png('review_model_sheet.png')
