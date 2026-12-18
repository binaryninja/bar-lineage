"""Timed cut-paper animatic of Make a Wish, for early sound and edit review."""
import argparse
import bisect
import math
import subprocess
from pathlib import Path
import cairo

ROOT = Path(__file__).resolve().parent
W, H = 1280, 720
TAU = math.tau
sin, cos, pi = math.sin, math.cos, math.pi
cream, plum, coral, butter, mint = "fff0d1", "394251", "e96360", "f6c75f", "80cec4"
boards = [cairo.ImageSurface.create_from_png(str(ROOT/f"tx_board_{s}.png")) for s in "ab"]


def rgb(c):
    return tuple(int(c[i:i+2], 16)/255 for i in (0, 2, 4))


def paint(c):
    ctx.set_source_rgb(*rgb(c))


def path(points, c, width=0):
    ctx.new_path()
    ctx.move_to(*points[0])
    for p in points[1:]:
        ctx.line_to(*p)
    paint(c)
    if width:
        ctx.set_line_width(width)
        ctx.stroke()
    else:
        ctx.close_path()
        ctx.fill()


def rect(x,y,w,h,c):
    paint(c)
    ctx.rectangle(x,y,w,h)
    ctx.fill()


def ellipse(x,y,rx,ry,c):
    if min(rx,ry)<=0: return
    ctx.save()
    ctx.translate(x,y)
    ctx.scale(rx,ry)
    paint(c)
    ctx.arc(0,0,1,0,TAU)
    ctx.fill()
    ctx.restore()


def curve(x,y,p1,p2,p3,c,width):
    ctx.move_to(x,y)
    ctx.curve_to(*p1,*p2,*p3)
    paint(c)
    ctx.set_line_width(width)
    ctx.stroke()


def interp(t, keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t < b:
            v = max(0,(t-a)/(b-a))
            return x + (y-x)*v
    return keys[-1][1]


def scene_back(t):
    global ctx
    grad = cairo.LinearGradient(0,-350,0,380)
    grad.add_color_stop_rgb(0,*rgb("73bccb"))
    grad.add_color_stop_rgb(1,*rgb("f7dfb2"))
    ctx.set_source(grad)
    ctx.paint()
    ellipse(1160,90,54,54,"fff2c1")
    for i in range(12):
        x = (i*237+t*1.1)%2400-560
        y = 105+(i*57)%118
        for dx,dy,r in [(-23,3,26),(0,-3,37),(31,3,22)]:
            ellipse(x+dx,y+dy,r,r*.38,"fcebd1")
    rect(-1800,286,5000,250,"61b5b1")
    for i in range(180):
        x=(i*391+t*(3+i%4))%3600-1200
        y=291+(i*53)%180
        path([(x,y),(x+8+i%24,y)],"a4d9c6",1.5)
    for i in range(9):
        x=i*355-870
        y=284+(i%2)*3
        path([(x,y),(x+20,y-39),(x+20,y)],cream)
        path([(x+23,y-27),(x+35,y),(x+23,y)],coral)
        path([(x-3,y+3),(x+38,y+3),(x+31,y+8),(x+5,y+8)],plum)
    rect(-1700,417,4700,15,"eee4c1")
    for i in range(-8,16):
        rect(i*145,432,10,100,"d6cfb2")
    rect(-1700,478,4700,150,"ffeed0")
    rect(-1700,621,4700,300,"e58c71")
    rect(-1700,619,4700,11,"fff4d3")
    for i in range(-20,40):
        path([(i*78,646),(i*78+57,646)],"c77867",2)
    for i in range(-12,20):
        x=i*118
        c = cream if i%2 else butter
        path([(x,-110),(x+118,-110),(x+106,35),(x-12,35)],c)
        ellipse(x+47,35,59,18,c)
    for i in range(-10,20):
        x=i*93; y=83+14*sin(x/260)
        path([(x,y),(x+93,83+14*sin((x+93)/260))],"77695d",2)
        path([(x+8,y+1),(x+37,y+3),(x+23+4*sin(t+i),y+29)], [coral,mint,butter][i%3])


def fan(x,t,n):
    y=345
    ellipse(x+9,485,74,9,"d8c5a9")
    rect(x-9,y+60,18,78,"c79894")
    ellipse(x,477,51,8,"dc9b94")
    ellipse(x,y,87,87,"b67d7c")
    ellipse(x,y-2,83,83,"ffd3bb")
    ellipse(x,y-2,74,74,"7c9c99")
    ctx.save()
    ctx.translate(x,y-2)
    ctx.rotate(t*(2.3+n*.25))
    for i in range(4):
        ctx.rotate(pi/2)
        ctx.move_to(4,-2)
        ctx.curve_to(20,-65,72,-63,63,-30)
        ctx.curve_to(53,-12,26,-7,4,-2)
        paint("f1b2a7")
        ctx.fill()
    ctx.restore()
    for r in (38,69):
        paint("f8cdb6");ctx.arc(x,y-2,r,0,TAU);ctx.set_line_width(2);ctx.stroke()
    for i in range(12):
        a=i*pi/6
        path([(x+13*cos(a),y-2+13*sin(a)),(x+72*cos(a),y-2+72*sin(a))],"e2b19e",1.5)
    ellipse(x,y-2,12,12,"fff0d3")


def eyes(x,y,t,awake,wide=1):
    for dx in (-7,7):
        if not awake or t%4.8<.13:
            curve(x+dx-3,y,(x+dx-1,y+2),(x+dx+2,y+2),(x+dx+4,y),plum,1.8)
        else:
            ellipse(x+dx,y,2.3,3.7*wide,plum)


def character(name,x,y,t,opening,angle,awake):
    ctx.save();ctx.translate(x,y);ctx.rotate(angle)
    opening=max(.11,opening)
    for dx in (-8,8):
        path([(dx,-3),(dx,3),(dx+5,3)],plum,2.3)
    if name=="neon":
        path([(0,-2),(0,-86)],"775b45",3.5)
        w=53*opening
        h=24+28*(1-opening)
        top=-82
        for i in range(6):
            a=-w+i*w/3; b=a+w/3
            edge=top+h+5*cos(i*pi/3)
            path([(0,top),(a,edge),(b,top+h+5*cos((i+1)*pi/3))],["ff8270","c94f53","f26e65"][i%3])
        ellipse(0,top-2,3,3,"b3464b")
        ellipse(0,-33,12,10,"f2bf96")
        eyes(0,-34,t,awake)
        if 53.5<t<58:
            ellipse(-5,-28,7,3,cream);ellipse(5,-28,7,3,cream)
    elif name=="fable":
        for i in range(12):
            a=pi*1.5+(i/12-.5)*2.55*opening
            b=pi*1.5+((i+1)/12-.5)*2.55*opening
            path([(0,-4),(49*cos(a),-4+49*sin(a)),(49*cos(b),-4+49*sin(b))],
                 ["e9a945","ffe59b","edb442","ffda76"][i%4])
        ellipse(0,-5,4,4,"ba8643"); eyes(0,-22,t,awake)
    else:
        path([(-37,-30),(37,-30),(21,-4),(-17,-3)],"599fae")
        path([(-37,-30),(-5,-15),(31,-27),(-17,-3)],"a3ddd6")
        path([(-5,-15),(37,-30),(21,-4)],"38788d")
        path([(0,-27),(0,-30-42*opening),(27,-31)],"edf3db")
        path([(-2,-29),(-2,-30-34*opening),(-24,-29)],"75c2c4")
        eyes(1,-16,t,awake)
    ctx.restore()


def world(t):
    return interp(t,[(0,-570),(27.2,-570),(28,-536),(51.6,-292),(75,0),(110,89),(123,179),(138,537)])


def dessert(t):
    ctx.save();ctx.translate(world(t),0)
    ellipse(8,550,173,19,"d9b89c")
    ellipse(0,539,176,21,"a39192");ellipse(0,535,176,20,"e8cbb4")
    ellipse(0,529,61,10,"c79d5b");ellipse(0,526,60,9,butter)
    path([(-10,482),(10,482),(13,523),(-13,523)],"d3a04c")
    for i,(x,y,r,c) in enumerate([(-48,447,43,"df8e80"),(42,448,46,"97c5aa"),(-4,431,44,"fff0c1")]):
        ellipse(x,y,r,r*.84,c)
        for j in range(8):
            a=j*2.4+i
            dx,dy=cos(a)*r*.7,sin(a)*r*.45
            path([(x+dx,y+dy),(x+dx+4,y+dy-2)],[coral,"ca9165",mint][j%3],2)
    ctx.move_to(-98,451);ctx.curve_to(-90,498,85,507,98,451);ctx.close_path();paint(butter);ctx.fill()
    curve(-98,451,(-54,462),(61,462),(98,451),"ffe5a2",5)
    for i in range(-3,4):
        curve(i*24,461,(i*22,470),(i*15,487),(i*11,490),"ddab55",2)
    rect(-3,367,8,63,cream)
    for i in range(5):
        path([(-3,374+i*11),(5,367+i*11),(5,372+i*11),(-3,379+i*11)],coral)
    path([(1,368),(1,362)],plum,2)
    # Origami wrapper shows the incoming gust before the little flame bends.
    amp=2+7*(sin(t*2.8)**8) if 45<t<138 else 2
    path([(1,408),(16,401),(27,404+amp*sin(9*t)),(39,401+amp*sin(9*t+.7))],"e37a74",3)
    strength=interp(t,[(0,0),(13.45,0),(13.6,1),(49,1),(51.7,.55),(56,1),(71,1),(75,.16),(106,.16),(109,1),(148,1),(149,.88),(150,1),(171.6,1),(171.8,0)])
    if strength>0:
        ctx.save();ctx.translate(1,362)
        ctx.rotate(.07*sin(t*7)+(.45*sin(t*4) if 49<t<53 or 68<t<74 else 0))
        ctx.scale(.45+.55*strength,strength)
        for size,c in [(1,"f69343" if strength>.25 else "498bd8"),(.56,"ffdf68" if strength>.25 else "badcf8")]:
            ctx.save();ctx.scale(size,size)
            ctx.move_to(0,1);ctx.curve_to(-17,-3,-7,-21,3,-34+sin(t*10)*2)
            ctx.curve_to(1,-17,20,-3,0,1);paint(c);ctx.fill();ctx.restore()
        ctx.restore()
    if t>=171.8:
        for i in range(3):
            a=min(1,(t-171.8)/1.4)
            curve(1,359,(20*sin(t+i),338),(20*cos(t+i),329),(9*sin(t+i),359-65*a),"d7c9ba",1.8)
    nx=interp(t,[(0,-64),(50,-53),(51.6,-48),(52,-86),(56,-62),(63,-23),(73,-29),(108,-32),(145,-27),(166,-22),(169,-63)])
    fx=interp(t,[(0,58),(62,51),(70,22),(74,17),(93,29),(106,27),(157,22),(159,54)])
    ax=interp(t,[(0,90),(59,82),(68,43),(73,36),(100,41),(109,13),(159,19),(161,83)])
    active=110<t<138
    phase=sin((t-110)*pi/2.13) if active else 0
    opening=interp(t,[(0,.12),(15.1,.12),(15.35,1),(165.9,1),(168.8,.15)])
    hop=sin(t*7)*2 if 28<t<138 else 0
    character("neon",nx+phase*15,419+hop,t,opening,.09*sin(t*2)+(sin((t-51.6)*6)*.55 if 51.6<t<53 else 0),15.2<t<177)
    character("astra",ax+phase*8,444-hop,t,interp(t,[(0,.12),(20,.12),(21,1),(159,1),(161,.16)]),.055*sin(t*2.6),20.2<t<177)
    character("fable",fx-phase*12,420+hop,t,interp(t,[(0,.13),(17.5,.13),(18,1),(71,1),(72.6,.16),(92,.16),(93.4,1),(156,1),(158,.14)]),.07*sin(3*t),17.5<t<177)
    if 10<=t<15.1:
        mx=interp(t,[(10,-110),(12,-70),(13.45,0),(14,0),(15.1,-110)])
        path([(mx-86,314),(mx,363)],"8d654a",5)
        ellipse(mx,363,5,6,coral)
        if 12<t<14.9: ellipse(mx,356,6,12,"ffcc60")
    ctx.restore()


shots=[(0,0,290,.8),(5,0,310,1),(10,-36,354,2.8),(12.5,0,360,3.6),(15,-58,375,2.8),
(17.5,54,390,3.3),(20,77,409,3.2),(23,7,426,1.9),(26,4,490,1.8),(30,60,390,1.6),
(34.5,0,360,.89),(38,0,405,1.9),(42,-10,410,1.65),(46,-58,376,2.6),(49,0,366,3.4),
(51.5,-54,384,2.05),(53.5,-65,380,2.9),(58,0,370,1),(61,-32,382,2.8),(63,45,390,2.9),
(65,33,413,2.9),(67,-19,389,2.7),(69,13,398,2.6),(71,24,389,3.15),(73,0,365,3.5),
(75,3,380,2.8),(79,3,391,2.6),(92,29,390,3.1),(95,28,390,2.7),(99.5,37,411,2.9),
(103,10,391,2.25),(107,0,365,3.1),(110,0,361,1.08),(114,0,390,2.3),(117,0,391,2.7),
(120,0,394,2),(123,0,396,1.8),(138,0,369,1.04),(141.5,0,397,2.0),(146,2,390,2.5),
(148,2,383,2.6),(151,0,388,1.7),(156,26,394,3.2),(159,49,414,3.0),(161.5,-32,377,2.75),
(165,-32,375,2.8),(169,0,377,2.6),(173,0,392,2.2),(178,0,312,1)]
times=[s[0] for s in shots]


def board(i,t):
    ctx.save()
    # Parallel slats, knots and a hanging board framed by the kiosk.
    w=820 if i==0 else 850
    h=w*.625
    x=(1280-w)/2; y=92 if i==0 else 85
    for dx in (120,w-120):
        path([(x+dx-9,-25),(x+dx,y+7)],"88735e",5)
    rect(x-14,y-13,w+28,h+26,"a67451")
    rect(x-7,y-6,w+14,h+12,"dbac77")
    ctx.translate(x,y);ctx.scale(w/1600,h/1000);ctx.set_source_surface(boards[i]);ctx.paint();ctx.restore()


def frame(t):
    idx=bisect.bisect_right(times,t)-1
    start,dx,cy,zoom=shots[idx]
    ctx.save()
    if t<10 or t>=178:
        scene_back(t);board(int(t>=178),t);ctx.restore();return
    if start==123:
        zoom+=.12*sin((t-123)/15*pi);dx+=17*sin((t-123)/15*pi)
    elif start!=79:
        zoom*=1+.016*min(1,(t-start)/4)
    cx=world(t)+dx
    ctx.translate(W/2,H/2);ctx.scale(zoom,zoom);ctx.translate(-cx,-cy)
    scene_back(t)
    for i,x in enumerate((-292,0,296)):
        fan(x,t,i)
    if t>=138:
        cx=world(t)+140
        by=355+2*sin(t*2)
        path([(cx-28,by),(cx-35,by-28),(cx-15,by-17),(cx-8,by-39),(cx+4,by-18),(cx+23,by-33),(cx+19,by)],butter)
    dessert(t)
    ctx.restore()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--still",type=float)
    parser.add_argument("--first", type=int, default=0)
    parser.add_argument("--last", type=int, default=4320)
    parser.add_argument("--output", default="animatic.mp4")
    args=parser.parse_args()
    surface=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H)
    ctx=cairo.Context(surface)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND);ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if args.still is not None:
        frame(args.still);surface.write_to_png(str(ROOT/"animatic-still.png"))
    else:
        cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr0","-s",f"{W}x{H}",
             "-r","24","-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt",
             "yuv420p","-movflags","+faststart",str(ROOT/args.output)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for n in range(args.first, args.last):
            frame(n/24);surface.flush();proc.stdin.write(surface.get_data())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError("Animatic encoding failed")
