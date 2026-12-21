"""Working equipment fitted to the posts, sill and paving of each bay."""
import math
import random
from .facade import ledge,nail,timber
from .relief import Relief, leaf, glazing, surround, arch


def glass(p,x,y,h,key):
    # Three silhouettes fit the same shelf pitch. The meniscus floats below
    # the shoulder and the labels wrap around the shadow side of the glass.
    shape=(x+y+h)%3
    w=(6,7,5)[shape];neck=(2,3,2)[shape]
    t=y-h
    shoulder=t+round(h*(.42,.29,.49)[shape])
    p.oval(x+1,y+1,w+1,2,'oak',24)
    p.block(x-neck,t,x+neck,shoulder,key,134,1)
    if shape==0:
        p.oval(x,(shoulder+y)//2,w,(y-shoulder)//2+1,key,78)
    else:
        p.patch([(x-w+1,y),(x-w,shoulder+3),(x-neck,shoulder-2),(x+neck,shoulder-2),
                 (x+w,shoulder+3),(x+w-1,y)],key,81,1)
    level=min(y-4,shoulder+3+(x%3))
    for j in range(-w+1,w):
        edge=round((j/w)**2*2)
        p.line([(x+j,level+edge),(x+j,y-1-edge)],key,round(153-62*(j/w)**2-j*4))
    p.oval(x,level,w-1,1,key,186)
    p.line([(x-w+2,shoulder+2),(x-w+2,y-4)],'lime',201)
    p.line([(x-2,y-1),(x+2,y-1)],key,179)
    if shape==1 or (h>21 and x%3==1):
        p.block(x-3,y-7,x+3,y-3,'lime',173,1)
        p.line([(x-2,y-5),(x+1,y-5)],'oak',89)
    p.block(x-neck-1,t-2,x+neck+1,t+2,'oak',143,1)
    p.line([(x-neck,t-1),(x+1,t-1)],'oak',199)
    p.line([(x-neck-1,t+3),(x+neck+1,t+3)],key,193,2)


def binding(p,x,y,w,key,level=133):
    """A closed book on its long side. Pages sit short of the cover."""
    p.block(x,y-9,x+w,y,key,level,1,24)
    p.block(x+4,y-7,x+w-2,y-2,'lime',169,1)
    p.line([(x+5,y-6),(x+w-3,y-6)],'lime',215)
    p.line([(x+8,y-4),(x+w-4,y-4)],'ashlar',140)
    p.line([(x+1,y-9),(x+w,y-9)],key,level+45)
    p.line([(x+2,y-7),(x+2,y-3)],'brass',170)


def volumes(p,a,z,y,h):
    # Lay the row out first. A run of bindings can be laid on its side
    # without moving the remaining spines or advancing the building stream.
    row=[]
    x=a
    while x<z-6:
        w=min(p.r.randrange(6,14),z-x)
        t=y-h+p.r.randrange(0,12)
        key=p.r.choice(('petal','oak','verdigris','chestnut','slate'))
        row.append((x,w,t,key,p.r.randint(92,163),p.r.randrange(3)==1))
        x+=w+1
    if len(row)>9:
        count=3+(len(row)>13)
        left=(y//30+a)%2
        pile=row[:count] if left else row[-count:]
        row=row[count:] if left else row[:-count]
        u=pile[0][0];width=pile[-1][0]+pile[-1][1]-u-3
        for i,(_,_,_,key,light,_) in enumerate(pile[:min(3,h//10)]):
            binding(p,u+i%2*3,y-i*10,width-i*2,key,light)
    for x,w,t,k,light,label in row:
        tilt=min(3,z-x-w) if (x+t)%5==0 else 0
        def at(u,v):return (x+u+tilt*(y-v)/(y-t),v)
        p.patch([at(0,t+1),at(2,t-1),at(w-1,t),at(w-1,y),at(0,y)],k,light,1)
        p.line([at(2,t+2),at(2,y-2)],k,light+46,2)
        p.line([at(w-2,t+1),at(w-2,y-2)],k,light-41,1)
        for v in (t+4,y-4):
            p.line([at(1,v+1),at(w-2,v+1)],k,light-29)
            p.line([at(1,v),at(w-2,v)],'brass',187)
        if w>=9:
            if label:
                p.poly([at(2,t+7),at(w-3,t+7),at(w-3,t+12),at(2,t+12)],'lime',173)
                p.line([at(3,t+9),at(w-4,t+9)],'oak',66)
            else:
                mid=(t+y)//2
                p.line([at(w//2,mid-2),at(w//2+2,mid),at(w//2,mid+2),at(w//2-2,mid),at(w//2,mid-2)],'brass',164)


def flame(p,u,v,h,r,curl,light):
    """Separate the sweeping outer mantle, orange fold and hot core."""
    phase=(u%11)*.48
    for j in range(h):
        t=j/h
        x=u+curl*t*math.sin(4*t+phase)+r*.23*math.sin(9*t+phase)
        w=r*(1-t)**.81*(1+.23*math.sin(13*t+phase))
        p.line([(x-w,v-j),(x+w,v-j)],'brass',round(light+43-67*t))
        if t<.92:
            p.line([(x-w*.86,v-j),(x+w*.57,v-j)],'honey',round(light+83-83*t))
        if t<.64:
            q=w*(1-t/.64)**.54
            p.line([(x-q*.62,v-j),(x+q*.52,v-j)],'honey',round(light+138-78*t))


def ember(p,x,y,w,h,heat):
    p.oval(x,y+1,w+1,h+1,'brass',heat)
    p.patch([(x-w,y),(x-w//2,y-h),(x+w-2,y-h+1),(x+w,y+1),
             (x+w//3,y+h),(x-w+1,y+h-1)],'chestnut',max(12,heat-121),1)
    p.line([(x-w+1,y),(x-w//2,y-h),(x+w-3,y-h+1)],'honey',heat+18)
    p.line([(x-w//2,y-h),(x+1,y-1),(x,y+2)],'brass',heat-16)


def hearth(p,x,t,r,b):
    outside=r
    r=min(68,r-6)
    sparks=random.Random(x*817+t)
    # Coursed firebrick wraps back into the opening under a stone arch.
    for j,y in enumerate(range(t+4,b-4,14)):
        for u in range(x-outside+5,x+outside-8,28):
            lo=max(x-outside+5,u-(j%2)*13);hi=min(x+outside-5,u+26-(j%2)*13)
            if hi-lo>5:p.block(lo,y,hi,min(y+12,b),'terracotta',sparks.randint(62,113),2)
    surround(p,x,t+3,r,b,10)
    p.poly(arch(x,t+5,r-2,b),'slate',25)
    for j in range(6):
        p.poly(arch(x,t+9+j*5,r-5-j*3,b),'honey',26+j*13)
    for j,y in enumerate(range(t+31,b-10,13)):
        w=min(r-8,y-t-4)
        for u in range(x-w,x+w-5,23):
            a=max(x-w,u-10*(j%2));z=min(x+w,u+21-10*(j%2))
            if z-a>5:
                p.block(a,y,z,y+11,'terracotta',58+j*11,1)
                p.line([(a+1,y+10),(z-1,y+10)],'honey',89+j*14)
    for sign in (-1,1):
        for j in range(3):
            u=x+sign*(r-5-j)
            p.line([(u,t+r+4),(u,b-7)],'honey',171-j*32)
    firebed(p,x,b,r,sparks)


def firebed(p,x,b,r,sparks):
    # Coals are sorted into a rear bed and a darker lip in front of the fire.
    coals=[]
    for j in range(26):
        u=x+p.r.randrange(-r+6,r-6)
        coals.append((b-p.r.randrange(3,17),u,p.r.randrange(3,9),p.r.randrange(120,251)))
    coals.sort()
    tongues=[]
    for j in range(12):
        u=x+p.r.randrange(-r+13,r-13)
        h=p.r.randint(31,82)-abs(u-x)//3
        tongues.append((h,u))
    for h,u in sorted(tongues,reverse=True)[:6]:
        flame(p,u,b-23,h-5,12,sparks.randint(-10,10),58)
    for v,u,w,k in coals[:17]:ember(p,u,v-17,w,5,k-24)
    for i,(h,_) in enumerate(tongues[::2]):
        u=x+round((i-2.5)*(r-10)/3)+sparks.randint(-3,3)
        height=round((h-8)*(1-abs(u-x)/r*.54))
        flame(p,u,b-24,height,min(14,r//5),(-1)**i*7,103)
        if height>28:
            flame(p,u+(-1)**i*6,b-23,height//2,6,5,113)
    for v,u,w,k in coals[17:]:ember(p,u,v-18,w+1,5,k-51)
    for j in range(-r+10,r-6,14):
        ember(p,x+j,b-22-(j%5),7,4,sparks.randint(106,191))
    for i in range(15):
        u=x+sparks.randrange(-r+7,r-7);v=b-sparks.randrange(31,89)
        p.line([(u,v),(u+1,v-3)],'honey',sparks.randint(176,236))
    p.beam((x-r-5,b),(x+r+5,b),9,103,'slate')
    for u in range(x-r+7,x+r-3,14):
        p.line([(u,b+1),(u,b-20)],'slate',59,4)
        p.line([(u-1,b-18),(u-1,b-5)],'honey',165)
    p.line([(x-r,b-4),(x+r,b-4)],'honey',183,2)
    for j in range(-r+2,r-2):
        glow=round(169-90*(j/r)**2)
        p.line([(x+j,b-18),(x+j,b-16)],'brass',glow)
        p.line([(x+j,b-15),(x+j,b-14)],'slate',44)
    for side in (-1,1):
        for j in range(6):
            u=x+side*(r-3+j)
            p.line([(u,b-37+j*2),(u,b-7)],'honey',169-17*j)


def tools(p,a,z,t):
    # A recessed plank back and one pierced iron hook for each working tool.
    layout=p.r
    p.r=random.Random(a*191+t)
    for u in range(a,z-5,19):
        v=min(u+18,z)
        p.block(u,t-14,v,t+88,'oak',76+(u%23),2)
        timber(p,t-10,t+85,(u+v)//2,8,78,True)
    grain=p.r
    p.r=layout
    p.beam((a,t),(z,t),8,137)
    p.line([(a,t+6),(z,t+6)],'oak',40,3)
    lengths=[p.r.randrange(36,60) for u in range(a+13,z-7,25)]
    p.r=grain
    for i,length in enumerate(lengths):
        x=a+round((i+.5)*(z-a)/len(lengths))
        y=t+length+6
        k=i%4
        p.shadow([(x-4,t),(x+4,t),(x+6,y-10),(x+12,y-9),(x+12,y+8),(x-13,y+8),(x-11,y-9),(x-3,y-10)],74,3,4,4)
        p.block(x-4,t-5,x+4,t+12,'slate',72,2)
        nail(p,x,t-2)
        if k==2:
            for s in (-1,1):
                pts=[(x+s*6,t+9),(x+s*9,t+27),(x-s*4,y-8),(x-s*8,y+4),(x-s*3,y+10)]
                p.line(pts,'slate',46,7);p.line(pts,'slate',154,4)
                p.line([(u-1,v) for u,v in pts],'slate',203)
            nail(p,x,y-14,size=3)
        else:
            p.beam((x,t+6),(x+1,y+8),8,151)
            for v in (t+16,t+20,y-13,y-10):p.line([(x-3,v),(x+3,v-1)],'chestnut',79,2)
            if k==1:
                p.patch([(x-8,y-6),(x+10,y-15),(x+15,y-9),(x+15,y+10),(x+6,y+5),
                         (x-8,y+6)],'slate',120,2)
                p.patch([(x+9,y-13),(x+14,y-10),(x+14,y+8),(x+10,y+4)],'slate',194,1)
            elif k==3:
                p.patch([(x-7,y-13),(x+7,y-13),(x+7,y+9),(x-7,y+11)],'slate',116,2)
                p.line([(x-6,y+8),(x+6,y+7)],'slate',207,3)
            else:
                p.patch([(x-14,y-6),(x+11,y-9),(x+14,y-3),(x+14,y+7),(x-12,y+8)],'slate',126,2)
                p.line([(x-12,y-5),(x+10,y-7)],'slate',207,2)
                p.block(x-14,y-7,x-9,y+8,'slate',162,1)
            nail(p,x,y-2,'slate')
        p.line([(x-5,t+6),(x-5,t+10),(x+4,t+10),(x+4,t+6)],'brass',174,2)
    p.r=layout


def indoors(q):
    return q['opening']=='casement' and q['front'] in ('chair','desk')


def reading_furniture(p,q):
    """Only solid furniture. Both feet sit on the near floorboard inside the glass."""
    x=q['socket'][0]
    floor=q['sill']-11
    r=q['radius']
    if q['front']=='chair':
        if r>=65:x+=13
        armchair(p,x,floor,min(40,r-15),inside=True)
    else:
        writing_desk(p,x,floor,min(62,r-12),inside=True,room=r,head=q['socket'][1]+29)


def reading_bay(p,q,fittings):
    """Recessed wood floor, back wall, furniture and finally the outer glazing."""
    x,y=q['socket'];r=q['radius'];s=q['sill']
    a,z=x-r,x+r
    t=y+29
    floor=s-11
    # A raised sill leaves too little glass for both a leaded transom and
    # the reading light. Use a single tall pane in these shorter openings.
    transom=floor-t>=100
    rail=t+17 if transom else t
    p.block(a,t-5,z,s+6,'oak',76,4,70)
    p.block(a+3,t,z-3,s,'oak',33,2)
    # Receding jambs frame the rear bookcase. A patch of warm wall takes
    # the silhouette of the chair or green shade clear of the book spines.
    for u,sign in ((a,1),(z,-1)):
        p.poly([(u+3*sign,t),(u+15*sign,t+10),(u+15*sign,s-25),(u+3*sign,s-3)],
               'oak',65 if sign==1 else 122)
    for u in range(a+13,z-12):
        p.line([(u,t+6 if transom else t),(u,s-24)],'honey',round(91+78*math.cos((u-x)/r*1.7)))
    for v in (s-31,s-55):
        p.block(a+13,v-21,z-13,v+2,'oak',47,1)
        for j,u in enumerate(range(a+15,z-20,6)):
            h=11+(j*13+v)%10
            key=('chestnut','slate','oak','verdigris','terracotta')[(j+v)%5]
            p.block(u,v-h,u+5,v-1,key,75+(u*7+v)%46,1)
            p.line([(u+1,v-h+3),(u+4,v-h+3)],'brass',158)
        p.line([(a+13,v),(z-13,v)],'oak',151,2)
    p.poly([(a+4,s-3),(a+14,s-26),(z-14,s-26),(z-4,s-3)],'oak',131)
    for u in range(a+10,z-5,17):
        start=x+round((u-x)*(r-15)/(r-5))
        p.line([(start,s-25),(u,s-4)],'oak',68,2)
        p.line([(start+2,s-24),(u+2,s-4)],'oak',170)
    for v in (s-25,s-18,s-7):
        p.line([(a+12,v),(z-12,v)],'oak',85)
    p.oval(x,floor-1,min(62,r-9),4,'oak',47)
    if q['front']=='chair' and r>=65:
        p.oval(x-min(r-27,54),floor,14,3,'oak',43)
        reading_lamp(p,x-min(r-27,54),floor-1,16,65,inside=True,head=t)
    # Cast shadows stay in the room. Transfer only the solid pigment layer,
    # with no sill, floor or curtains in the furniture silhouette.
    pieces=Relief(p.mat.size,fittings,weathered=True)
    reading_furniture(pieces,q)
    box=pieces.mat.getbbox()
    material=pieces.mat.crop(box)
    mask=material.point([0]+[255]*255)
    keys={v:p.ink(k) for k,v in pieces.ids.items()}
    p.mat.paste(material.point([keys.get(i,0) for i in range(256)]),box,mask)
    p.light.paste(pieces.light.crop(box),box,mask)
    # Keep curtains and mullions clear of the shade in the shorter pane.
    if transom:
        p.block(a+3,t+1,z-3,t+16,'honey',165,2)
        for u in range(a+13,z-10,18):
            p.line([(u-9,t+9),(u,t+2),(u+9,t+9),(u,t+16),(u-9,t+9)],'oak',85,2)
            p.oval(u,t+9,2,2,'brass',193)
        p.beam((a+4,rail),(z-4,rail),5,124)
    for u,sign in ((a,1),(z,-1)):
        width=min(32,r//3) if transom else r//5
        p.beam((u,t-2),(u,s+1),9,122)
        for j in range(4,0,-1):
            w=width*j//4
            p.patch([(u,t),(u+sign*w,t),(u+sign*w*.8,t+26),(u+sign*(3+j),s-42),
                     (u+sign*w*.72,s-5),(u,s-5)],'petal',142-j*23,1)
        p.line([(u,s-39),(u+sign*9,s-42)],'brass',191,3)
        p.oval(u+sign*8,s-37,2,4,'brass',137)
        if transom and r>=74:
            m=u+sign*(width+8)
            p.beam((m,rail+1),(m,s-3),4,107)
        p.line([(u+sign*3,rail),(u+sign*3,s-4)],'oak',70,3)
        p.line([(u+sign*4,rail+1),(u+sign*4,s-4)],'oak',164)
        p.line([(u+sign*6,rail+1),(u+sign*6,s-6)],'brass',110)
        if sign==1:
            k=u+width+4
            p.line([(k,t+34),(k+8,t+22)],'lime',195,2)
            p.line([(k+4,t+36),(k+10,t+27)],'lime',161)
            if r>=56:
                p.line([(k+13,t+45),(k+26,t+24)],'lime',173)
                p.line([(k+16,t+46),(k+21,t+38)],'lime',151)
        else:
            p.line([(u-8,s-15),(u-16,s-5)],'lime',152)
    p.beam((a-3,t-2),(z+3,t-2),7,151)
    p.block(a+2,s-5,z-2,s,'oak',90,1)
    ledge(p,a,z,s,'oak')


def casement(p,x,t,r,b):
    """A deep window seat with leaded glass and tied-back velvet drapes."""
    a,z=x-r,x+r
    p.block(a,t-5,z,b+6,'oak',76,4,70)
    p.block(a+5,t,z-5,b,'oak',31,3)
    # Amber light falls off toward the recessed jambs.
    for i in range(12):
        p.block(a+8+i,t+4+i,z-8-i,b-6-i,'honey',92+10*i,1)
    for u in range(a+17,z-15):
        v=(u-x)/r
        p.line([(u,t+14),(u,b-14)],'honey',round(154+45*math.cos(v*4)+12*math.sin(u*.12)))
    for u in range(a+14,z-18,7):
        v=b-13
        h=10+(u*13)%19
        p.block(u,v-h,u+6,v,('oak','chestnut','verdigris')[u%3],78,1)
        p.line([(u+1,v-4),(u+5,v-4)],'brass',154)
    for u in range(a+21,z-21,26):
        p.line([(u-11,t+17),(u,t+6),(u+11,t+17),(u,t+28),(u-11,t+17)],'oak',93,2)
        nail(p,u,t+17,size=1)
    for u in range(x-r+17,x+r-19,29):
        p.line([(u,t+42),(u+12,t+23)],'lime',199,3)
        p.line([(u+4,t+45),(u+16,t+26)],'honey',227,2)
    for u in ([x] if r<62 else [x-r//3,x+r//3]):
        p.beam((u,t+3),(u,b-3),6,91)
    for v in (t+31,b-39):
        p.beam((a+5,v),(z-5,v),6,115)
    for u,s in ((a,1),(z,-1)):
        p.beam((u,t-2),(u,b+1),9,122)
        width=min(37,r//2)
        for j in range(4,0,-1):
            w=width*j//4
            p.patch([(u,t),(u+s*w,t),(u+s*(w*0.8),t+28),(u+s*(5+j*2),b-44),
                     (u+s*(w*.77),b-4),(u,b)],'petal',138-21*j,2,32)
        for i in (7,14,21):
            if i<width:
                p.line([(u+s*i,t+4),(u+s*i*.82,t+23),(u+s*i*.48,b-46)],'petal',156,2)
        p.line([(u,b-40),(u+14*s,b-44)],'brass',197,4)
        p.oval(u+13*s,b-38,3,6,'brass',150)
    p.beam((a-3,t-2),(z+3,t-2),7,151)
    ledge(p,a,z,b,'oak')


def opening(p,q,fittings):
    x,y=q['socket']
    r=q['radius']
    b=q['sill']
    t=y+29
    kind=q['opening']
    if indoors(q):
        reading_bay(p,q,fittings)
        return
    if kind=='blank':return
    if kind=='display':
        p.block(x-r,t,x+r,b,'oak',45,3)
        ledge(p,x-r,x+r,b,'oak')
        return
    if kind=='casement':
        casement(p,x,t,r,b)
        return
    if kind=='glass':
        for u in ([-r//2,r//2] if r>=60 else [0]):
            glazing(p,x+u,t,min(39,(r-10)//2 if u else r-7),b,6)
        return
    a,z=x-r,x+r
    p.block(a,t-6,z,b+7,'oak',75,4,82)
    p.block(a+5,t,z-5,b,'oak',32,2)
    if kind=='fire':
        hearth(p,x,t,r,b)
        return
    for j in range(8):
        p.block(a+8+j,t+2+j,z-8-j,b-3-j,'honey',39+j*5,1)
    if kind=='rack':
        tools(p,a+10,z-10,t+17)
    else:
        for i in range(3):
            v=b-4-36*i
            p.block(a+6,v-34,z-6,v-2,'oak',54+i*7,2)
            p.line([(a+7,v-32),(z-7,v-32)],'oak',26,3)
            if kind=='library':
                volumes(p,a+9,z-9,v-3,31)
            elif kind=='bottles':
                for u in range(a+16,z-13,17):
                    glass(p,u,v-4,p.r.randrange(15,27),p.r.choice(('verdigris','honey','petal')))
            p.poly([(a+4,v+1),(a+10,v-4),(z-10,v-4),(z-4,v+1)],'oak',157)
            p.beam((a+4,v),(z-4,v),6,128)
            p.line([(a+5,v-3),(z-5,v-3)],'oak',202,2)
    for u in (a+4,z-4):
        p.beam((u,t),(u,b+2),8,136)
        p.line([(u-2,t+5),(u-2,b-5)],'oak',181)
        for v in (t+6,b-6):nail(p,u,v)
    ledge(p,a,z,b,'oak' if kind=='library' else 'ashlar')


def bunch(p,x,y,h):
    p.line([(x,y),(x+1,y+10)],'oak',175,2)
    for j in range(9):
        dx=p.r.randint(-12,12)
        v=p.r.randint(h//2,h)
        p.line([(x,y+8),(x+dx,y+v)],'foliage',122,2)
        leaf(p,x+dx,y+v-3,p.r.randint(5,10),1.4-dx/19,p.r.randint(96,192))
        if j%3==1:
            for k in range(4):p.oval(x+dx+k%2,y+v+k*2,2,3,'petal',125+k*23)
    for i in (-6,-2,3,7):
        v=y+h+2-abs(i)//2
        p.line([(x,y+9),(x+i,v)],'oak',164)
        for j in range(3):
            p.oval(x+i+(j%2)*2,v-j*3,2,2,'brass' if x%3 else 'chestnut',147+j*19)
    p.line([(x-4,y+10),(x+4,y+8)],'honey',194,3)
    p.oval(x,y+9,2,2,'oak',105)


def canopy(p,q):
    x,y=q['socket'];r=q['radius']+6
    a,z=x-r,x+r
    style=q['canopy']
    if style=='lintel':
        p.beam((a,y+15),(z,y+15),12,124)
        return
    for u,s in ((a,1),(z,-1)):
        p.beam((u,y+58),(u+s*25,y+20),7,120)
    p.shadow([(a,y),(z,y),(z+4,y+40),(a,y+40)],75,5)
    if style=='hood':
        p.patch([(a,y+31),(x-28,y-16),(x+26,y-16),(z,y+31)],'slate',96,4,75)
        p.poly([(a+1,y+30),(x-27,y-14),(x-17,y-14),(a+28,y+30)],'slate',132)
        p.poly([(z-2,y+30),(x+25,y-14),(x+15,y-14),(z-33,y+30)],'slate',59)
        p.patch([(a,y+31),(z,y+31),(z-12,y+40),(a+12,y+40)],'slate',48,1)
        p.line([(x-45,y+38),(x+45,y+38)],'honey',100,2)
        for u in range(a+8,z-6,18):
            p.line([(x+(u-x)*.21,y-12),(u,y+29)],'slate',152,3)
            p.oval(u,y+26,2,2,'brass',181)
        p.beam((a,y+32),(z,y+32),7,98,'slate')
    elif style=='shade':
        n=max(4,r//10)
        for j in range(n):
            u=a+round(2*r*j/n);v=a+round(2*r*(j+1)/n)
            k='lime' if j%2 else 'verdigris'
            p.patch([(u+3,y+2),(v-3,y+2),(v,y+29),(u,y+29)],k,186,2)
            for m in range(2,v-u-2):
                p.line([(u+m,y+6),(u+m,y+27)],k,round(158-31*math.cos(m*math.tau/(v-u))))
            p.oval((u+v)//2,y+29,(v-u)//2,8,k,127)
            p.line([(u+2,y+31),((u+v)//2,y+35),(v-2,y+31)],k,189,2)
            p.line([(u+2,y+26),(v-2,y+26)],k,220,2)
        p.beam((a,y+2),(z,y+2),6,131)
    else:
        rail=4 if style=='herbs' else 14
        p.beam((a,y+rail),(z,y+rail),10,140)
        for u in range(a+10,z-4,17):
            p.beam((u,y+rail-14),(u-4,y+rail+5),6,130)
        if style=='herbs':
            # The tallest cork begins 37 pixels below the header. Leave
            # a gap even for the lowest flower tip (nine pixels past the stem).
            for u in range(a+17,z-6,32):bunch(p,u,y+3,p.r.randrange(17,24))
        else:
            for u in range(a+5,z-3,7):
                v=y+12+round(7*math.sin(u*.06))
                for j in range(4):
                    leaf(p,u,v+p.r.randint(-6,8),p.r.randint(7,14),p.r.random()*5,87+j*27)
                if u%3==0:bunch(p,u,v+4,24)


def pot(p,x,b,r,key):
    y=b-round(r*1.3)
    p.oval(x,b,r+3,5,'oak',37)
    p.patch([(x-r,y),(x+r,y),(x+r*.65,b),(x-r*.65,b)],key,108,3,68)
    for u in range(-r+3,r-2):
        v=round(158-60*(u/r)**2-30*u/r)
        p.line([(x+u,y+2),(x+u*.68,b-4)],key,v)
    for j in (6,9):
        for i in range(-r+2,r-1):
            u=x+i*(1-j/(r*4))
            v=y+j+round(4*(1-(i/r)**2))
            p.line([(u,v),(u+1,v+1)],key,(77 if j==6 else 178)-round(i/r*26))
    p.oval(x,y,r+2,7,key,191)
    p.oval(x,y,r-2,4,'oak',40)
    for j in range(21):
        a=p.r.uniform(-2.9,-.2);h=p.r.uniform(.63,1.6)*r
        u,v=x+h*math.cos(a),y+h*math.sin(a)
        p.line([(x,y),(u,v)],'foliage',111,2)
        leaf(p,u,v,r*.48,a,p.r.randrange(84,201))
    for j in range(4):
        u=x+p.r.randint(-r//2,r//2);v=y-p.r.randint(r,r*2)
        p.line([(x,y-3),(u,v)],'foliage',150,2)
        for i in range(5):p.oval(u+i%2*3,v-i*3,3,3,'petal',125+22*i)


def anvil(p,x,b,r):
    y=b-43
    p.block(x-23,y+5,x+23,b,'oak',97,4,86)
    for u in range(x-19,x+19,6):p.line([(u,y+12),(u+1,b-3)],'oak',143,2)
    for v in (y+15,b-8):p.beam((x-23,v),(x+23,v),6,98,'slate')
    p.patch([(x-r,y-21),(x+r,y-21),(x+r-2,y-9),(x+13,y-7),(x+12,y+1),
             (x+23,y+8),(x-23,y+8),(x-11,y),(x-13,y-6),(x-r+12,y-11)],'slate',91,3,74)
    p.patch([(x-r,y-22),(x-19,y-28),(x+r-1,y-28),(x+r,y-20),(x-r+7,y-17)],'slate',184,2)
    p.line([(x-11,y-8),(x-5,y-2),(x+11,y-4)],'slate',129,2)
    p.line([(x-13,y-15),(x+15,y-15)],'slate',157,2)
    for u in (-14,15):
        p.oval(x+u,y+5,2,2,'brass',153)
    p.line([(x-r+9,y-19),(x+r-1,y-21)],'lime',202,2)
    p.oval(x+17,y-25,4,2,'slate',40)


def open_book(p,x,b,w):
    for s in (-1,1):
        for j,key in ((5,'chestnut'),(2,'lime'),(0,'lime')):
            p.patch([(x,b-69+j),(x+s*w*.5,b-76+j),(x+s*w,b-71+j),
                     (x+s*(w+2),b-45+j),(x+s*17,b-49+j),(x,b-43+j)],key,208-j*16,2,28)
        for i in range(5):
            v=b-67+4*i
            p.line([(x+5*s,v),(x+s*17,v-3),(x+s*(w-4),v-2)],'oak',128)
    p.line([(x,b-68),(x,b-42)],'oak',106,2)
    p.line([(x-8,b-47),(x-12,b-31),(x-16,b-26)],'petal',134,3)


def reading_lamp(p,x,b,r,height=57,*,inside=False,head=None):
    """Counterweighted brass stem and a ribbed green glass shade."""
    y=b-height
    # The finial reaches 23 pixels above the rim. Keep six pixels clear.
    if head is not None:y=max(y,head+23+6)
    if not inside:p.oval(x,b,13,5,'oak',42)
    p.oval(x,b-3,12,4,'brass',143)
    p.oval(x-2,b-5,7,2,'brass',216)
    p.beam((x,b-5),(x,y-4),6,155,'brass')
    for v in (b-9,y+14):
        p.oval(x,v,5,4,'brass',137)
        p.oval(x-1,v-2,2,2,'brass',222)
    pull=min(y+21,b)
    p.line([(x+r-6,y+3),(x+r-6,pull)],'brass',155,2)
    p.oval(x+r-6,pull,2,3,'brass',210)
    p.oval(x,y+6,8,7,'honey',224)
    p.oval(x,y+5,5,6,'honey',253)
    p.oval(x,y-18,4,5,'brass',164)
    p.patch([(x-r,y+3),(x-r+7,y-12),(x-r//2,y-18),(x+r//2,y-18),
             (x+r-6,y-12),(x+r,y+3)],'verdigris',99,3,52)
    for u in range(-r+6,r-3,6):
        p.line([(x+u,y),(x+u*.59,y-14)],'verdigris',160-u*2,2)
    p.line([(x-r+8,y-9),(x-r//2,y-14),(x+2,y-14)],'verdigris',223,2)
    p.oval(x,y+4,r,4,'brass',155)
    p.oval(x,y+5,r-3,3,'honey',229)


def armchair(p,x,b,r,*,inside=False):
    """Buttoned back, projecting wings and rolled arms around a sprung seat."""
    if r>=60:
        reading_lamp(p,x-r+21,b-2,20,128)
        x+=14
        r-=14
    r=min(r-1,49)
    for s in (-1,1):
        u=x+s*(r-11)
        p.beam((u,b-28),(u+3*s,b-2),10,85)
        p.oval(u+3*s,b-4,6,4,'oak',114)
        if inside:
            p.line([(u-2,b-14),(u+3*s-2,b-5)],'oak',166,2)
            p.line([(u+3*s-5,b-3),(u+3*s+5,b-3)],'oak',62,2)
    top=b-(78 if inside else 115)
    p.patch([(x-r+5,b-22),(x-r+2,top+16),(x-r+12,top+4),(x,top-2),
             (x+r-12,top+4),(x+r-2,top+16),(x+r-5,b-22)],'oak',83,4,75)
    p.oval(x,top+19,r-7,19,'petal',122)
    p.block(x-r+7,top+17,x+r-7,b-27,'petal',93,6)
    for j in range(2 if inside else 3):
        v=top+(13+j*12 if inside else 20+j*17)
        for i in range(-1,2):
            spacing=max(8,(r-19)*.77) if inside else (r-19)*.77
            u=x+round(i*spacing)+4*(j%2)
            p.oval(u-2,v-3,9,9,'petal',116)
            p.line([(u-5,v-4),(u,v),(u+5,v-6)],'petal',74,2)
            p.oval(u,v,3,3,'petal',48)
            p.oval(u-1,v-1,1,1,'brass',174)
    p.block(x-r+3,b-39,x+r-3,b-15,'petal',64,4,49)
    back=b-(43 if inside else 54)
    p.patch([(x-r+4,b-37),(x-r+15,back),(x+r-15,back),(x+r-4,b-37),
             (x+r-8,b-26),(x-r+8,b-26)],'petal',136,4,45)
    p.line([(x-r+8,b-33),(x,b-31),(x+r-8,b-33)],'petal',180,2)
    for s in (-1,1):
        u=x+s*(r-9)
        p.patch([(u-s*8,top+27),(u+s*4,top+17),(u+s*9,top+33),
                 (u+s*7,b-24),(u-s*6,b-24)],'petal',100,4,52)
        roll=b-(42 if inside else 59)
        p.block(u-8,roll-1,u+8,b-17,'petal',86,4,54)
        for rad,val in ((10,49),(9,121),(6,160),(4,91)):
            p.oval(u,roll,rad,rad,'petal',val)
        for v in range(roll+14,b-20,7):p.oval(u,v,1,1,'brass',209)
    p.line([(x-r+6,b-17),(x+r-6,b-17)],'oak',130,3)


def writing_desk(p,x,b,r,*,inside=False,room=0,head=None):
    y=b-(39 if inside else 66)
    for s in (-1,1):
        u=x+s*(r-10)
        p.beam((u,y+8),(u,b-4),10,99)
        for v in (b-6,b-14,y+22):p.oval(u,v,7,4,'oak',143)
        if inside:
            p.block(u-5,b-8,u+5,b,'oak',82,1)
            p.line([(u-4,b-7),(u+3,b-7)],'oak',169)
            p.line([(u+4,b-14),(u+4,b-4)],'oak',48,2)
    p.block(x-r+4,y,x+r-4,y+19,'oak',83,3,46)
    p.block(x-r+11,y+3,x+r-11,y+16,'oak',127,2)
    p.oval(x,y+11,4,3,'brass',198)
    p.patch([(x-r,y+4),(x-r+6,y-11),(x+r-6,y-11),(x+r,y+4)],'oak',175,2)
    p.beam((x-r,y+4),(x+r,y+4),7,151)
    if inside:
        reading_lamp(p,x+r-12,y-7,min(17,r//2),21,inside=True,head=head)
    else:
        reading_lamp(p,x+r-19,y-8,min(23,r//2))
    if (room-2 if inside else r)>=53:
        # Include the one-pixel raised binding in the same clearance.
        height=42 if head is None else min(42,y-6-head-7)
        volumes(p,x-r+4,x-r+29,y-6,height)
    if inside:
        open_book(p,x-8,y+45,min(32,r-10))
    else:
        open_book(p,x-8,y+41,min(32,r-12))


def counter(p,q):
    x,b=q['foot'];r=min(65,q['radius']-2)
    k=q['front']
    if k=='clear' or indoors(q):return
    p.oval(x,b+2,r+3,5,'oak',49)
    if k=='chair':
        armchair(p,x,b,r)
        return
    if k=='desk':
        writing_desk(p,x,b,r)
        return
    if k in ('plants','planter'):
        if k=='plants' and r>44:
            pot(p,x-21,b-1,19,'terracotta')
            pot(p,x+22,b+3,14,'verdigris')
        else:pot(p,x,b,min(24,r//2),'chestnut')
        return
    if k=='anvil':
        anvil(p,x,b,min(r,51))
        return
    a,z=x-r,x+r
    iron=k=='tools'
    # Rear stretcher under the overhang, two mortised legs, then the thick top.
    p.beam((a+8,b-13),(z-8,b-13),8,79)
    for u,sign in ((a+10,1),(z-10,-1)):
        p.oval(u,b,9,3,'oak',31)
        p.beam((u,b-10),(u+17*sign,b-32),7,96)
        p.block(u-6,b-36,u+6,b-1,'oak',100,2,43)
        timber(p,b-29,b-3,u,8,124,True)
        p.block(u-6,b-7,u+6,b-3,'slate' if iron else 'oak',90,1)
        nail(p,u,b-11,'slate' if iron else 'brass')
    p.block(a+1,b-43,z-1,b-28,'oak',112,2,52)
    timber(p,a+4,z-4,b-35,10,119)
    p.patch([(a,b-42),(a+7,b-54),(z-7,b-54),(z,b-42)],'oak',173,2)
    for j in (46,50):p.line([(a+5,b-j),(z-4,b-j)],'oak',122)
    p.line([(a+2,b-42),(z-2,b-42)],'oak',199,2)
    for u in (a+8,z-8):
        p.block(u-5,b-40,u+5,b-29,'slate' if iron else 'oak',90,2)
        nail(p,u,b-35)
    if iron:
        # Hammer resting across a pair of tongs, stock piled at the far end.
        if r>49:
            for i in range(3):
                v=b-48-i*8
                p.patch([(a+5,v),(a+9,v-7),(a+28,v-7),(a+31,v)],'slate',121+i*19,2)
                p.line([(a+11,v-6),(a+26,v-6)],'slate',188)
        for sign in (-1,1):
            pts=[(x-21,b-48+sign*4),(x+15,b-53-sign*3),(z-15,b-58-sign*5),(z-8,b-54-sign)]
            p.line(pts,'slate',33,6);p.line(pts,'slate',145,3)
        nail(p,x+4,b-51)
        p.beam((x-19,b-46),(x+12,b-72),8,157)
        p.patch([(x-2,b-71),(x+9,b-80),(x+25,b-62),(x+13,b-53)],'slate',109,2,38)
        p.patch([(x+12,b-55),(x+22,b-63),(x+28,b-58),(x+17,b-49)],'slate',168,2)
        p.line([(x+4,b-70),(x+14,b-60)],'slate',202,2)
    elif k=='stack':
        for i in range(4):
            u=x-18+p.r.randint(-5,4);v=b-47-i*10
            binding(p,u,v,39,('chestnut','slate','verdigris','petal')[i])
        if r>51:
            volumes(p,a+6,x-24,b-49,47)
            binding(p,x+18,b-45,r-23,'oak')
    elif k=='folio':
        open_book(p,x,b,min(r-4,41))
        if r>50:
            u=z-10
            p.oval(u,b-44,8,3,'brass',123)
            p.block(u-3,b-68,u+3,b-47,'lime',222,1)
            p.oval(u,b-74,4,7,'honey',177)
            p.oval(u,b-73,2,5,'honey',250)
