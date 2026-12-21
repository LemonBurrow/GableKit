"""Street-facing joinery, dressed openings and finishes below the eaves."""
import math
from .relief import arch, leaf


def nail(p,x,y,key='brass',size=2):
    p.oval(x,y+1,size+1,size+1,'oak',43)
    p.oval(x,y,size,size,key,125)
    p.oval(x-1,y-1,1,1,key,203)


def timber(p,a,z,y,height,light,vertical=False):
    """Split grain flows around the knot, with shorter fibres at the ends."""
    def at(u,t):return (y+t,u) if vertical else (u,y+t)
    h=height//2
    if z-a<12:return
    p.line([at(a,-h),at(z,-h)],'oak',light+43)
    p.line([at(a,h),at(z,h)],'oak',light-42,2)
    x=p.r.randint(a+6,z-6)
    for i in range(1-h,h,2):
        start=a+p.r.randint(0,5)
        while start<z-6:
            stop=min(z,start+p.r.randint(11,47))
            def fibre(u):
                offset=(1 if i>0 else -1)*2.3*math.exp(-((u-x)/7)**2)
                return at(u,i+offset+.66*math.sin(u/7+i))
            p.line([fibre(u) for u in range(start,stop,3)],'oak',light+p.r.choice((-29,-16,22,33)))
            start=stop+p.r.randint(3,9)
    if height>=10:
        for r,k,v in [(5,2,62),(4,1,155),(2,1,68)]:
            p.oval(*at(x,0),k if vertical else r,r if vertical else k,'oak',v)


def plinth(p,a,z,b,forge):
    """Dressed rubble with broken arrises and a projecting water table."""
    for y0,y1 in ((b-36,b-20),(b-19,b-1)):
        u=a
        while u<=z-8:
            v=min(z,u+p.r.randint(20,48))
            if z-v<13:v=z
            t=y0+p.r.randint(0,2);h=p.r.randint(3,6)
            key='ashlar' if not forge or p.r.randrange(3) else 'slate'
            light=p.r.randint(126,167) if not forge else p.r.randint(92,135)
            p.patch([(u,t+3),(u+h,t),(v-4,t),(v,t+2),(v-1,y1-3),
                     (v-h,y1),(u+2,y1-1),(u,y1-5)],key,light,2)
            p.poly([(u+2,t+4),(u+h,t+1),(v-6,t+1),(v-10,t+3),(u+h,t+5)],key,light+29)
            p.line([(v-2,t+4),(v-3,y1-5),(v-8,y1-2)],key,light-36)
            for i in range(3):
                x=p.r.randint(u+4,v-5);y=p.r.randint(t+4,y1-3)
                p.line([(x,y),(x+2,y-1)],key,light-29)
                p.line([(x,y+1),(x+1,y+1)],key,light+17)
            if p.r.randrange(4)==0:p.line([(u+8,t),(u+11,t+5),(u+9,t+9)],key,light-52)
            u=v+1
    p.line([(a,b-36),(z,b-36)],'ashlar',64,3)
    for x in range(a,z,42):
        end=min(z,x+41)
        p.block(x,b-44,end,b-38,'ashlar',p.r.randrange(134,177),1)
        p.line([(x+1,b-43),(end,b-43)],'ashlar',197)


def plaster(p,l,t,r,b):
    """Lime wash skips over small pockets of exposed fired brick."""
    for _ in range((r-l)*(b-t)//750):
        x=p.r.randint(l+3,r-4);y=p.r.randint(t+1,b-2)
        w=min(r-x,p.r.randint(3,14))
        p.poly([(x,y),(x+3,y-1),(x+w,y-1),(x+w-2,y+1),(x+1,y+2)],'lime',p.r.randint(143,186))
    for x in range(l+7,r-14,87):
        y=b-p.r.randint(6,17)
        for i in range(3):
            u=x+(i%2)*14+(i//2)*5;v=y-(i//2)*8
            if u+13<r:p.block(u,v,u+12,v+6,'terracotta',p.r.randrange(98,154),1)


def ledge(p,l,r,y,key='ashlar'):
    """A sill with a lit top, drip groove, and two stepped corbels."""
    for u in (l+8,r-8):
        p.block(u-4,y+3,u+4,y+13,'oak',77,1,42)
        p.block(u-6,y+5,u+5,y+9,'oak',137,1)
        p.line([(u-3,y+10),(u-2,y+13)],'oak',172,2)
    p.block(l-3,y+2,r+3,y+8,key,110,1,45)
    p.patch([(l-3,y+3),(l+2,y-3),(r-1,y-3),(r+4,y+3)],key,176,1)
    p.line([(l-2,y+3),(r+2,y+3)],key,214)
    p.line([(l,y+7),(r,y+7)],key,68)


def pane(p,x,t,r,b,cloth,variant,*,bookcase=False):
    """Warm rooms and cooler reflected sky sit behind a rebated arched sash."""
    a,z=x-r,x+r
    p.poly(arch(x,t,r,b),'oak',41)
    # One indoor light family. Only the angle of the reflected sky varies.
    light=(191,128,171,102)[variant%4]
    for i in range(2,9):
        p.poly(arch(x,t+i,r-i,b-i),'honey',42+round((light-42)*i/8))
    start=t+r
    # A reflected arch high in the glass. Keep the bottom of the room warm.
    for j in range(-r+4,r-3):
        edge=round(math.sqrt((r-4)**2-j*j))
        p.line([(x+j,start-edge),(x+j,start+1)],'honey',light-45+edge-abs(j)//2)
    # A glimpse inside only a few rooms. The glass goes over these silhouettes.
    furnishing=variant//4
    if b-start>38:
        for j in range(9):
            p.line([(a+4,b-4-j),(z-4,b-4-j)],'honey',132-6*j)
    if bookcase:
        # The back bookcase continues behind otherwise empty middle lights.
        for j,u in enumerate(range(a+6,z-8,5)):
            h=8+(u*7+b)%10
            key=('oak','slate','oak','brass','oak')[(j+x)%5]
            p.block(u,b-h-17,u+4,b-18,key,85+(u%7)*5,1)
            for v in (b-21,b-h-15):
                p.line([(u+1,v),(u+3,v)],'brass',161)
        p.line([(a+3,b-17),(z-3,b-17)],'oak',73,3)
        p.line([(a+3,b-18),(z-3,b-18)],'oak',153)
    if furnishing in (1,2):
        side=-1 if variant%2 else 1
        u=x+side*(r//2)
        p.line([(a+3,b-4),(z-3,b-4)],'oak',78,2)
        if furnishing==1:
            for i in range(max(2,r//6)):
                j=a+5+i*5
                h=6+(i*7+variant)%10
                p.block(j,b-5-h,j+4,b-5,('oak','chestnut','slate')[i%3],67,1)
                p.line([(j+1,b-h-3),(j+3,b-h-3)],'brass',135)
        else:
            p.oval(u,b-8,5,4,'terracotta',89)
            for i in range(3):
                leaf(p,u-3+i*3,b-15-(i%2)*4,5,-2.5+i*.85,78+i*13)
    if cloth and furnishing!=3:
        for u,s in ((a+3,1),(z-3,-1)):
            w=max(5,r//4)
            for k in range(3):
                q=w-2*k
                p.patch([(u,start-3),(u+s*q,start-8),(u+s*(3-k),b-19),
                         (u+s*q,b-6),(u,b-5)],cloth,106+k*28,1)
            p.line([(u,b-19),(u+s*5,b-20)],'brass',170,2)
    if light<150:
        u=x-r+6
        p.line([(u,start-1),(u+3,start-r//2),(x-4,t+6)],'slate',138,2)
    p.line([(x-7,start-2),(x-4,start-7)],'lime',194,2)
    p.line([(x+4,start+10),(x+9,start+3)],'lime',176)
    p.line([(x,start-r+3),(x,b-2)],'oak',68,3)
    p.line([(x-1,start-r+4),(x-1,b-2)],'oak',164)
    p.line([(a+2,start+1),(z-2,start+1)],'oak',80,3)
    p.line([(a+3,start),(z-3,start)],'oak',157)
    if b-start>38:
        if furnishing in (1,2):p.beam((a+3,b-20),(z-3,b-20),3,133,shadow=22)
        p.beam((a+3,start+24),(z-3,start+24),3,115,shadow=22)
        for s in (-1,1):
            p.line([(x+s*5,start+18),(x+s*14,start+6)],'lime',182,2)
            p.line([(x+s*10,start+19),(x+s*14,start+13)],'lime',170)

    for side in (-1,1):
        u=x+side*(r-1)
        p.line([(u,start),(u,b-2)],'oak',67 if side<0 else 151,3)
        p.line([(x,start),(x+side*(r-6)*.7,start-(r-6)*.7)],'oak',112,2)
    p.line(arch(x,t+2,r-2,start)[1:-1],'oak',53,1)
    nail(p,x,start+1,size=1)


def upper_window(p,x,t,r,b,cloth,variant):
    pane(p,x,t+2,r-1,b-2,cloth,variant)
    for sign in (-1,1):
        u=x+sign*(r+8)
        p.block(u-4,t+21,u+4,b-1,'oak',94,1,29)
        for v in range(t+26,b-5,8):
            p.line([(u-3,v),(u+3,v-1)],cloth or 'verdigris',158,3)
            p.line([(u-3,v+1),(u+3,v)],'oak',72)
        for v in (t+22,b-5):nail(p,u,v,'slate',1)
    ledge(p,x-r-3,x+r+3,b)


def portal(p,x,b,openings):
    """An oak door cut to the old arch, with trade-specific fanlight and hardware."""
    forge='fire' in openings
    ink='slate' if forge else 'verdigris' if 'bottles' in openings else 'chestnut'
    metal='slate' if forge else 'brass'
    y=b-171
    for s in (-1,1):
        u=x+s*48
        for j in range(4):
            v=b-10-j*27
            p.line([(u-5,v-4),(u-4,v-19),(u-1,v-22)],'ashlar',202,2)
            p.line([(u+4,v-19),(u+5,v-8),(u+2,v-3)],'ashlar',98)
            if j%2==0:p.poly([(u,v-2),(u+5,v-7),(u+6,v-2)],'ashlar',110)
        p.block(u-10,y+38,u+10,y+45,'ashlar',159,1,49)
        p.line([(u-9,y+39),(u+9,y+39)],'ashlar',209,2)
    p.patch([(x-11,y-18),(x+11,y-18),(x+7,y-1),(x-6,y+1)],'ashlar',166,2,46)
    p.poly([(x,y-15),(x+4,y-10),(x,y-4),(x-4,y-10)],ink,117)
    p.line([(x-3,y-10),(x,y-14),(x+2,y-12)],'brass',172)
    p.patch(arch(x,y+8,32,b-12),'oak',77,3)
    for i in range(-3,4):
        u=x+i*9
        t=y+44-round(math.sqrt(30**2-(i*9)**2))
        p.block(u-4,t,u+4,b-14,'oak',p.r.randint(96,131),1)
        timber(p,t+3,b-15,u,6,116,True)
    # These lights are mortised into the moving leaf. No shelf or room props.
    if forge:
        for u in range(x-25,x+26,10):
            p.line([(u,b-134),(u,b-27)],'oak',66,2)
        for v in (b-133,b-32):
            p.block(x-29,v-4,x+29,v+4,metal,79,1)
            p.line([(x-28,v-3),(x+27,v-3)],metal,141)
            for u in (x-24,x,x+24):nail(p,u,v,metal)
        p.beam((x-27,b-36),(x+26,b-89),9,122)
    else:
        library='casement' in openings
        garden='bottles' in openings
        r=16 if garden else 22
        top=y+19
        z=b-(109 if library else 101)
        glass='honey'
        p.patch(arch(x,top-3,r+3,z+3),ink,71,2)
        for j in range(5):
            p.poly(arch(x,top+j,r-j,z-j),glass,82+j*23)
        for sign in (-1,1):
            u=x+sign*(r-3)
            p.line([(x,top+4),(u,top+r),(x,z-3),(x,top+4)],'oak',68,3)
            p.line([(u,top+r),(x,top+r)],'oak',109,2)
            p.line([(x+sign*3,top+14),(x+sign*5,top+11)],'lime',198,2)
        if library:
            p.oval(x,top+r,6,6,'brass',150)
            p.oval(x,top+r,4,4,'verdigris',99)
        else:nail(p,x,top+r)
        for s in (-1,1):
            u=x+15*s
            p.block(u-11,b-84,u+11,b-27,'oak',60,2)
            p.block(u-9,b-82,u+9,b-29,'oak',113,2)
            timber(p,b-77,b-33,u,12,109,True)
            if library:p.line([(u-5,b-38),(u-5,b-71),(u,b-78),(u+5,b-71),(u+5,b-38)],'oak',159)
    for v in (b-91,b-22):
        p.beam((x-31,v),(x+31,v),8,137)
        p.poly([(x-32,v-4),(x-13,v-2),(x-6,v),(x-13,v+3),(x-32,v+4)],metal,76)
        p.line([(x-30,v-3),(x-12,v-1)],metal,162)
        p.block(x-34,v-7,x-30,v+6,metal,114,1)
        for u in (x-27,x-15):nail(p,u,v,metal,1)
    u=x+20;v=b-77
    p.block(u-6,v-8,u+6,v+13,metal,90,2,45)
    p.oval(u,v,6,6,'brass',152);p.oval(u-2,v-2,2,2,'brass',223)
    p.oval(u,v+8,2,3,'oak',44)
    for j in range(3):
        v=b-7+j*9;w=54+j*6
        p.line([(x-w+3,v+7),(x+w-3,v+7)],'ashlar',101,2)
        p.line([(x-w+4,v+1),(x-11,v+1),(x+4,v+2),(x+w-5,v+1)],'ashlar',209)
        for i in range(7):
            u=x+p.r.randrange(-32,28)
            p.line([(u,v+4),(u+4,v+3)],'ashlar',p.r.randrange(132,212))


def finish_frame(p,d,*,reading=False):
    """Join frame members and light rooms without consuming the roof stream."""
    s=d['shell'];e=s['plate'];b=s['foundation'];y=s['header'];dx=d['door_px'][0]
    kinds={q['opening'] for q in d['bays']}
    forge='fire' in kinds
    cloth='petal' if 'casement' in kinds else 'verdigris' if 'library' in kinds else 'chestnut'
    # Space occupied windows apart on each floor, including across bay joints.
    def rooms():
        occupied=False
        previous=None
        while True:
            hue=p.r.choice([i for i in range(4) if i!=previous])
            previous=hue
            item=p.r.choice((0,3,4) if occupied else (0,1,2,3,4))
            occupied=item in (1,2)
            yield hue+4*item
    loft=rooms()
    street=rooms()
    for q in d['bays']:
        x=q['socket'][0];a,z=q['posts'];base=q['foot'][1]
        plinth(p,a+9,z-9,base,forge)
        if q['upper']:
            for u in ([x] if z-a<155 else [x-(z-a)//4,x+(z-a)//4]):
                upper_window(p,u,e+18,22,y-13,cloth,next(loft))
        if q['opening']=='glass':
            r=q['radius']
            for off in ([-r//2,r//2] if r>=60 else [0]):
                u=x+off;rad=min(39,(r-10)//2 if off else r-7)
                pane(p,u,y+31,rad-1,q['sill']-2,cloth,next(street),
                     bookcase=reading and q['front']=='clear')
                ledge(p,u-rad-5,u+rad+5,q['sill'])
    if d['recipe']['floors']==2:
        upper_window(p,dx,e+17,30,y-12,cloth,0)
    for x in s['posts']:
        timber(p,y+10,b-42,x,10,106,True)
        for v in (y+11,b-45):
            p.block(x-7,v-4,x+7,v+4,'slate' if forge else 'oak',88,1,20)
            nail(p,x,v,'brass' if not forge else 'slate')
        p.line([(x-5,y+21),(x-5,b-51)],'oak',164)
    l,_,r,_=d['facade']
    timber(p,l+3,r-3,y,10,121)
    for x in s['posts']:
        p.patch([(x-6,y-6),(x+6,y-6),(x+4,y+5),(x-5,y+5)],'oak',157,1)
        nail(p,x,y,'slate' if forge else 'brass')
    portal(p,dx,b,kinds)
