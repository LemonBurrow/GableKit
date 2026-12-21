"""Assemble wall bays, roof volumes and socket-mounted fittings."""
import math
import random
from PIL import Image, ImageDraw
from .structure import project, assemble, check_structure, front_inset
from .relief import Relief, entrance, glazing, lamp, leaf
from .fittings import opening, canopy, counter, indoors
from .facade import plaster,finish_frame


def stonework(p,l,t,r,b,height=18):
    y=t
    while y<=b:
        x=l
        while x<=r:
            end=min(x+p.r.randint(24,48),r)
            p.block(x,y,end,min(b,y+height-1),'ashlar',p.r.randint(114,181),2)
            if end-x>15:
                p.line([(x+5,y+3),(x+8,y+3)],'ashlar',196)
            x=end+1
        y+=height


def frame(p,d,fittings):
    l,_,r,_=d['facade'];dx=d['door_px'][0]
    s=d['shell'];e=s['plate'];b=s['foundation'];header=s['header']
    p.block(l,e,r,b,'lime',169,4)
    for y in range(e+4,b-38):
        p.d.line((l+3,y,r-4,y),round(194-63*math.exp(-(y-e)/28)-41*math.exp((y-b+38)/20)))
    rough=p.r
    p.r=random.Random(d['streams']['finish'] ^ 0xFACADE)
    plaster(p,l,e+25,r,b-42)
    p.r=rough
    inset=front_inset(s)
    joint=s['return'][0] if inset else None
    levels={x:b for x in s['posts']}
    ranges=[(l,r,b)]
    if inset:
        west=joint<dx
        levels[s['posts'][0 if west else -1]]-=inset
        lo,hi=(l,joint) if west else (joint,r)
        ranges=[(l,joint,b-inset if west else b),(joint,r,b if west else b-inset)]
        p.m.rectangle((lo,b-inset+1,hi,b),0)
        p.shadow([(lo,e),(hi,e),(hi,b-inset),(lo,b-inset)],41,2,0,0)
    for lo,hi,base in ranges:
        stonework(p,lo,base-39,hi,base,20)
        p.beam((lo,base-40),(hi,base-40),6,165,'ashlar')
    for x,base in levels.items():
        p.beam((x,e),(x,base-17),15,112)
        p.block(x-10,base-24,x+10,base,'ashlar',168,2,53)
        for y in (header+11,base-31):p.oval(x-2,y,3,3,'brass',121)
    for q in d['bays']:
        a,z=q['posts'];x=q['socket'][0]
        if q['upper']:
            y=q['upper'][1]
            for u in ([x] if z-a<155 else [x-(z-a)//4,x+(z-a)//4]):
                glazing(p,u,y,22,header-13,4)
                for side in (-1,1):p.block(u+side*30-4,y+17,u+side*30+4,header-12,'oak',123,2)
        else:
            for u,side in ((a,1),(z,-1)):
                p.beam((u,header),(u+side*32,e+5),9,128)
        opening(p,q,fittings)
    if d['recipe']['floors']==2:
        glazing(p,dx,e+17,30,header-12,5)
    p.beam((l+1,header),(r-2,header),13,126)
    entrance(p,dx,b,False)
    p.r=random.Random(d['streams']['finish'] ^ 0xBEA7)
    finish_frame(p,d,reading=any(indoors(q) for q in d['bays']))
    lamp(p,dx-69,b-159)
    for q in d['bays']:canopy(p,q)
    if inset:
        # End grain, a short side wall and a stepped stone plinth expose the
        # recessed shopfront below the same post that carries the roof step.
        x=joint;u=x+(-12 if x<dx else 12)
        p.patch([(x,e),(u,e),(u,b-inset),(x,b)],'oak',78,1,55)
        p.beam((x,e),(x,b-31),14,155)
        p.patch([(x,b-42),(u,b-42-inset),(u,b-inset),(x,b)],'ashlar',99,2)
        p.block(x-7,b-42,x+7,b,'ashlar',152,2)
        for y in range(e+35,b-65,45):p.oval(x,y,2,2,'brass',164)
    for x in s['posts']:
        p.block(x-6,e,x+6,e+19,'oak',79,2,56)
        p.block(x-8,e+1,x+8,e+9,'oak',156,2)
    p.shadow([(l,e),(r,e),(r,e+12),(l,e+12)],52,4)


def dormer(p,s,f,key):
    """Fit the wall under the rooflet and return the cheeks to its two valleys."""
    left,right=[[project(s,t) for t in line] for line in f['valleys']]
    a,b=[project(s,t) for t in f['lip']]
    u=project(s,f['spine'])
    x,y=f['at'];r=min(x-a[0],b[0]-x);lip=a[1]
    glazed=f['type']=='glasshouse'
    p.shadow([left[0],right[0],right[1],right[2],left[2],left[1]],78,5,5,6)
    for path,edge in ((left,a),(right,b)):
        p.patch([edge,path[1],path[2]],'oak',86,2)
        p.beam(path[1],path[2],5,100,'slate')
    p.block(a[0],lip,b[0],y,'lime',167,2)
    for pt in (a,b):p.beam(pt,(pt[0],y),8,113)
    if glazed:
        p.block(x-r+4,lip+4,x+r-4,y-5,'oak',48,2)
        for h in range(x-r+11,x+r-9,12):
            p.block(h-5,lip+7,h+5,y-6,'verdigris',p.r.randint(128,183),1)
            p.line([(h-4,lip+13),(h+3,lip+26)],'verdigris',207,2)
            leaf(p,h,y-16,p.r.randrange(6,13),p.r.uniform(-2.8,-.3),109)
        p.beam((x-r+5,y-24),(x+r-5,y-24),5,125)
    else:
        n=3 if f['type']=='lantern' and r>80 else 2
        width=(2*r-15)//n
        for i in range(n):
            glazing(p,x+(2*i+1-n)*width//2,lip+6,min(width//2-5,23),y-9,4)
    p.beam((x-r-4,y),(x+r+4,y),9,133)
    p.beam(a,b,8,118)
    if f['type']!='lantern':
        p.patch([a,b,u],'lime',178,2)
        p.beam(u,(x,lip),7,125)
        for sign in (-1,1):
            p.beam((x,lip),(x+sign*r*.5,(u[1]+lip)/2),6,122)
        p.oval(x,lip-7,4,4,'brass',164)
    else:
        p.tiles([a,b,u],key,a,(1,0),(0,1),18,16,1,recede=True)
    for sign,path,edge in ((-1,left,a),(1,right,b)):
        back,seat,_=path
        p.tiles([u,back,seat,edge],key,u,(0,.8),(sign*.81,.56),21,17,
                7 if sign<0 else -51,recede=True)
        p.beam(back,seat,5,91,'slate')
        p.ridge(u,edge,key,12)
    p.ridge(left[0],u,key,12)
    if glazed:runner(p,x,y,r-6)
    else:
        p.block(x-r+10,y-4,x+r-10,y+5,'oak',128,2,48)
        for h in range(x-r+20,x+r-10,19):p.oval(h,y,2,2,'brass',176)


def flue(p,s,f,courses):
    """Cut the host pitch. Lap soakers with its courses, then expose the stack."""
    rim=f['rim']
    cut=[project(s,q) for q in rim]
    a,b,br,c,d,al=cut
    crown=f['axis'][-1][2]
    cap=[project(s,[x,y,crown]) for x,y,_ in rim]
    u,v,vr,w,z,ul=cap
    base=a[1]
    p.shadow([d,c,(c[0]+46,c[1]+14),(b[0]+37,base+10),a],65,4,2,2)
    p.shadow(cut,87,2,1,2)
    # Keep only the shingle lips which cover the back pan and the outer
    # part of each side flashing. Nothing is pasted over the opening itself.
    tiles=p.mat.copy(),p.light.copy()
    p.m.polygon(list(map(tuple,cut)),0)
    p.d.polygon(list(map(tuple,cut)),0)
    p.poly([d,c,(c[0]+5,c[1]-6),(d[0]-5,d[1]-6)],'slate',96)
    cover=Image.new('L',p.mat.size)
    mask=ImageDraw.Draw(cover)
    mask.polygon([(d[0]-6,d[1]-6),(c[0]+6,c[1]-6),(c[0]+4,c[1]-2),(d[0]-4,d[1]-2)],255)
    for sign,toe,knee,head in ((-1,a,al,d),(1,b,br,c)):
        def edge(y,offset):
            q,h=(toe,knee) if y>knee[1] else (knee,head)
            ratio=(q[1]-y)/(q[1]-h[1])
            return (round(q[0]+(h[0]-q[0])*ratio)+sign*offset,y)
        rows=[base]+[y for y in reversed(courses) if head[1]+4<y<base-4]+[head[1]]
        for low,high in zip(rows,rows[1:]):
            p.patch([edge(low,0),edge(low,8),edge(high-2,8),edge(high-2,0)],'slate',109,1)
            mask.polygon([edge(low,6),edge(low,9),edge(high,9),edge(high,2)],255)
            p.line([edge(low,1),edge(low,6)],'slate',60,2)
    mask.polygon(list(map(tuple,cut)),0)
    for layer,src in zip((p.mat,p.light),tiles):layer.paste(src,mask=cover)
    p.poly(cut,'ashlar',75)
    p.poly(cap,'ashlar',109)
    # Project the brick joints on the returns. Each bottom course is clipped
    # by the slanted intersection, not a horizontal plinth at the eaves.
    for j,k,value in ((4,5,106),(3,2,67),(5,0,165),(2,1,89)):
        near,far=cut[k],cut[j]
        q,h=cap[k],cap[j]
        p.poly([near,far,h,q],'ashlar',value)
        for height in range(15,crown-int(rim[k][2]),15):
            start=project(s,[*rim[k][:2],crown-height])
            end=project(s,[*rim[j][:2],crown-height])
            if end[1]>far[1]:
                t=(start[1]-near[1])/(far[1]-near[1]+start[1]-end[1])
                end=[near[m]+t*(far[m]-near[m]) for m in (0,1)]
            p.line([start,end],'ashlar',50,2)
            p.line([(start[0],start[1]+1),(end[0],end[1]+1)],'ashlar',value+21)
    l,t=u;r=v[0]
    p.block(l,t,r,base,'ashlar',69,1)
    stonework(p,l,t,r,base,14)
    for sign,foot,turn in ((-1,a,al),(1,b,br)):
        p.line([turn,foot],'slate',66,5)
        p.line([(turn[0]+sign,turn[1]),(foot[0]+sign,base)],'slate',148,2)
    # Only the thin lower apron laps onto the exposed downhill course.
    p.patch([(l-1,base-2),(r+1,base-2),(r+3,base+3),(l-3,base+3)],'slate',97,1,29)
    p.line([(l,base-2),(r,base-2)],'slate',167)
    p.line([(l-3,base+3),(r+3,base+3)],'slate',64,1)
    # The bond strap and coping turn the corner along the same projected
    # extrusion. Recess the dark mouth inside the top face.
    for y0,y1,over,material,light in ((10,16,2,'slate',112),(-5,5,5,'ashlar',171)):
        # The top face bridges both returns, including the one-pixel tips
        # of the diagonals where they meet the shaft.
        p.poly([(ul[0]-over,ul[1]+y0),(vr[0]+over,vr[1]+y0),
                (vr[0]+over,vr[1]+y1),(r+over,t+y1),(l-over,t+y1),
                (ul[0]-over,ul[1]+y1)],material,light-19)
        p.block(l-over,t+y0,r+over,t+y1,material,light,1,43)
        for step,corner,back in ((-1,l,ul),(1,r,vr)):
            i=corner+step*over
            j=back[0]+step*over
            p.patch([(i,t+y0),(j,back[1]+y0),(j,back[1]+y1),(i,t+y1)],
                    material,light-(46 if step>0 else 12),1)
    for i in (l+4,r-4):p.oval(i,t+13,2,2,'brass',147)
    p.patch([(l-5,t-5),(ul[0]-5,ul[1]-5),(z[0]-4,z[1]-7),
             (w[0]+4,w[1]-7),(vr[0]+5,vr[1]-5),(r+5,t-5)],'ashlar',192,1)
    p.poly([(l+2,t-8),(z[0]+7,z[1]-4),(w[0]-7,w[1]-4),(r-2,t-8)],'slate',25)
    p.line([(l+2,t-8),(r-2,t-8)],'ashlar',120)


def runner(p,x,y,w):
    """Woody stems, folded leaf clusters and seed heads crease over the sill."""
    nodes=[(x+i,y+round(6*math.sin(i/14))) for i in range(-w,w+1,5)]
    p.line(nodes,'foliage',42,7)
    for j,(u,v) in enumerate(nodes):
        if j%7==0:
            n=p.r.randrange(16,44)
            p.line([(u,v),(u+5,v+n//2),(u+2,v+n)],'foliage',86,2)
            for k in range(6,n,6):leaf(p,u+3,v+k,7,2.7 if k%4 else .3,96+k*2)
        for i in range(5):
            leaf(p,u+p.r.randint(-6,6),v+p.r.randint(-9,8),p.r.randint(6,12),
                 p.r.random()*math.tau,63+i*25+p.r.randint(-18,17))
        if j%4==1:
            for k in range(6):
                p.oval(u+4*math.cos(k),v+4*math.sin(k),3,3,'lime',201+k*6)
            p.oval(u,v,3,3,'honey',169)


def fitting(p,s,f,key,courses):
    kind=f['type']
    if kind=='flue':
        flue(p,s,f,courses)
        return
    if 'valleys' in f:
        dormer(p,s,f,key)
        return
    a,b,c,d=[project(s,q) for q in f['rim']]
    p.patch([a,b,c,d],'slate',74,3,66)
    def at(u,v):
        return [round(((1-u)*a[j]+u*b[j])*(1-v)+((1-u)*d[j]+u*c[j])*v)
                for j in (0,1)]
    if kind=='skylight':
        for j in range(3):
            start=.04+j*.31
            end=start+.29
            p.patch([at(start,.08),at(end,.08),at(end,.94),at(start,.94)],
                    'verdigris',103+j*17,3)
            p.line([at(start+.04,.55),at(end-.02,.79)],'verdigris',197,3)
            p.line([at(start+.02,.28),at(end-.05,.47)],'verdigris',177,2)
        p.beam(d,c,6,161)
        p.beam(d,a,7,146)
        p.beam(c,b,7,92)
        p.beam(at(0,.49),at(1,.49),5,127)
        p.beam(a,b,8,131)
        runner(p,(a[0]+b[0])//2,a[1],max(6,(b[0]-a[0])//2-5))
    else:
        for i in range(5):
            h=.08+i*.14
            p.beam(at(.08,h),at(.92,h),7,107+i*12,'slate')
            p.line([at(.1,h-.04),at(.9,h-.04)],'honey',113-i*8)
        p.patch([at(-.02,.75),at(.09,1),at(.91,1),at(1.02,.75)],'slate',127,3,65)
        p.beam(at(0,.75),at(1,.75),6,159,'slate')


def surface(p,s,block,key,tone,course):
    """Draw only the visible pitches. The back falls away behind the ridge."""
    a,b,c,d,u,v=[project(s,q) for q in block]
    for outer,back,high,sign in ((a,d,u,-1),(b,c,v,1)):
        if (block[0][0]==block[4][0] if sign<0 else block[1][0]==block[5][0]):
            continue
        if (back[0]-outer[0])*(high[1]-outer[1])*sign >= (back[1]-outer[1])*(high[0]-outer[0])*sign:
            continue
        p.tiles([outer,back,high],key,high,(0,.81),(sign*.79,.48),
                course,21,tone+(7 if sign<0 else -48),recede=True)
        p.beam(outer,back,6,97,key)
        p.oval(*back,5,5,key,108)
        p.ridge(back,high,key,10)
    courses=p.tiles([a,b,v,u],key,u,(1,0),(0,1),course,22,tone-8,recede=True)
    if block[0][0]!=block[4][0]:p.ridge(u,a,key,13)
    if block[1][0]!=block[5][0]:p.ridge(v,b,key,13)
    p.ridge(u,v,key,18)
    return courses


def abutment(p,s,key):
    left,right=s['blocks']
    a=project(s,left[1])
    high,low=sorted([project(s,left[5]),project(s,right[4])],key=lambda q:q[1])
    # A stepped end exposes a vertical wall between the two ridge heights.
    p.poly([high,low,a],'oak',82)
    p.beam(high,low,7,98)
    p.patch([high,low,a],'oak',85,1)
    for i in range(1,7):
        def along(pt):
            return [round(pt[k]+(a[k]-pt[k])*i/7) for k in (0,1)]
        p.line([along(high),along(low)],'oak',123,2)
    p.beam(high,a,7,127,key)
    p.beam(low,a,6,109,'slate',38)
    p.line([low,a],'slate',171)


def fascia(p,l,r,e):
    """A narrow soffit, rafter tails, and a lighter projecting drip edge."""
    p.patch([(l-3,e-1),(r+3,e-1),(r-6,e+10),(l+8,e+10)],'oak',66,2,39)
    for x in range(l+14,r-4,39):
        p.block(x-5,e+2,x+5,e+12,'oak',93,2,33)
        p.line([(x-4,e+9),(x+3,e+9)],'oak',157)
    p.beam((l-2,e),(r+2,e),8,130,shadow=32)
    p.line([(l+3,e-3),(r-2,e-3)],'oak',186,2)


def roof(p,d):
    s=d['shell'];spec=d['roof'];key=spec['material']
    blocks=s['blocks']
    courses=[]
    for v in blocks:
        tone=spec['tone']-(14 if v[4][2]<max(q[4][2] for q in blocks) else 0)
        courses.append(surface(p,s,v,key,tone,spec['course']))
    if len(blocks)==2:abutment(p,s,key)
    l,r=blocks[0][0][0],blocks[-1][1][0]
    e=s['plate']
    fascia(p,l,r,e+3)
    gutter=[project(s,q) for q in s['gutter']]
    p.line(gutter,'oak',63,5)
    p.line([(x,y-1) for x,y in gutter],'oak',155,2)
    for x,y in gutter[::2]:
        p.block(x-3,y-2,x+3,y+6,'brass',103,1)
    for f in spec['fixtures']:fitting(p,s,f,key,courses[f['block']])
    if spec['structure']=='garden':
        runner(p,l+67,e+5,37)
        runner(p,r-64,e+4,42)


def render(d):
    """Render a validated design. No scene, file or network access."""
    if 'shell' not in d:
        d=assemble(dict(d,roof=dict(d['roof'])))
        check_structure(d)
    streams=d['streams']
    p=Relief(tuple(d['canvas']),random.Random(streams['finish']),weathered=True)
    p.covering=d['roof'].get('covering')
    p.book_fittings=d['version']=='0.2.1'
    fittings=random.Random(streams['fittings'])
    from .worlds import draw, workbench
    if 'world' in d:

        draw(p,d,fittings)
    else:
        if d['shell'].get('form','jetty')=='jetty':
            frame(p,d,fittings)
            if 'form' in d:
                from .bodies import jetty
                jetty(p,d)
        else:
            from .worlds import frontage
            frontage(p,d,fittings)
        p.r=random.Random(streams['structure'])
        roof(p,d)
    # Only the two end bays take furniture. When the left one is outdoors,
    # it still gets the first sample even if the right one was drawn inside.
    p.r=fittings if indoors(d['bays'][0]) else random.Random(streams['fittings'])
    for q in d['bays']:
        if q['opening']=='display':
            from .custom import display
            display(q,p)
        elif 'world' not in d or not workbench(p,d['world'],q):
            counter(p,q)
    p.r=random.Random(streams['finish'])
    image=p.finish()
    l,t,r,b=image.getchannel('A').getbbox()
    if l<=0 or t<=0 or r>=image.width or b>=image.height:
        raise ValueError('Building intersects its canvas edge')
    return image
