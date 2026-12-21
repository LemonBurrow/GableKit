"""Projected sections for curved tile roofs, earth terraces and pressure shells."""
import math
import random

from .fittings import opening, canopy, bunch, pot, firebed, glass, volumes, binding, indoors
from .relief import arch, lamp


def style(world,field):
    if not isinstance(world,dict):return world
    return {'posts':'east-asian','earth':'oasis','panels':'outpost',
            'lattice':'east-asian','arch':'oasis','lock':'outpost','glass':'outpost',
            'vault':'vault','spire':'spire','swept':'east-asian',
            'terrace':'oasis','module':'outpost'}[world[field]]


def construct(d,world):
    """All bearing lines and penetrations here use the same screen pixels as bays."""
    l,e,r,b=d['facade']
    old=d['roof']
    posts=sorted({x for q in d['bays'] for x in q['posts']})
    dx=d['door_px'][0]
    d['world']=world
    custom=isinstance(world,dict)
    world=style(world,'roof')
    d['shell']=dict(posts=posts,foundation=b,plate=e,header=old['header'])
    rng=random.Random(d['streams']['structure'])
    finish=None if custom else {'east-asian':('tile','verdigris','tile'),
            'oasis':('adobe','adobe','lime'),
            'outpost':('alloy','alloy','alloy')}[world]
    material=d['world']['cover'] if custom else finish[('terracotta','chestnut','slate').index(old['material'])]
    roof=dict(structure=old['structure'],material=material,tone=old['tone'],
              course=old['course'],fixtures=[])
    d['roof']=roof
    fire=next((q for q in d['bays'] if q['opening']=='fire'),None)
    if world in ('spire','vault'):
        roof.update(eaves=[l-17,r+17],top=max(49,e-d['world']['height']))
    elif world=='east-asian':
        run=min((r-l)//4,old['pitch']*2)
        roof.update(eaves=[l-36,r+36],ridge=[l+run,r-run],top=max(55,old['top']),
                    lift=rng.randint(36,55))
    else:
        # The raised portion is carried by the entrance jambs or a full extra bay.
        a,z=dx-69,dx+69
        if old['structure']=='stepped':
            if posts.index(a)>1:a=posts[posts.index(a)-1]
            elif posts.index(z)<len(posts)-2:z=posts[posts.index(z)+1]
        depth=min(e-old['top']-70,65+12*d['lot'][1]+rng.randint(0,17))
        roof.update(deck=e-depth,core=[a,z],top=max(39,e-depth-rng.randint(68,103)))
    if custom and world=='east-asian':
        roof['top']=max(55,e-d['world']['height'])
    if custom and 'deck' in roof:
        rise=min(e-39,d['world']['height'])
        roof.update(top=e-rise,deck=e-max(58,round(rise*.56)))
    for bay in d['bays']:
        if bay['opening']=='glass':
            bay['screen']=rng.choice(('open','screen'))
    if fire:
        x=fire['socket'][0]
        rad=min(22,fire['radius']-14)
        # Intersect the near slope or the open terrace outside the raised core.
        y=(e-20 if world in ('spire','vault') else
           e-round((e-roof['top'])*.38) if world=='east-asian'
           else round((roof['deck']+e)/2))
        if not fire['posts'][0]<x-rad-9<x+rad+9<fire['posts'][1]:
            raise ValueError('Exhaust must clear both bearings')
        roof['fixtures'].append(dict(type='flue',at=[x,y],radius=rad,
            axis=[[x,h] for h in (b,fire['sill'],old['header'],e,y,roof['top']-19)],
            rim=[[x-rad-6,y],[x-rad,y-10],[x+rad,y-10],[x+rad+6,y],[x+rad,y+9],[x-rad,y+9]]))
    check_section(d)
    return d


def check_section(d):
    s=d['shell'];roof=d['roof'];l,e,r,b=d['facade'];posts=s['posts']
    dx=d['door_px'][0]
    if (posts!=sorted({x for q in d['bays'] for x in q['posts']}) or
            [dx-69,dx+69] not in [posts[i:i+2] for i in range(len(posts)-1)] or
            not roof['top']<e==s['plate']<s['header']<b==s['foundation']):
        raise ValueError('Broken plate or doorway supports')
    for q in d['bays']:
        if 'form' in d:continue  # check_body uses the actual projected sill.
        a,z=q['posts'];x,h=q['socket']
        if not (a+9<x-q['radius']<x+q['radius']<z-9 and h==s['header'] and
                q['foot']==[x,b] and q['sill']==b-56 and (z<dx-62 or a>dx+62)):
            raise ValueError('Bay crosses an opening or lacks its footing')
    if 'ridge' in roof:
        a,z=roof['eaves'];u,v=roof['ridge']
        if not (0<a<l<u<v<r<z<d['canvas'][0] and u-a==z-v and a+z==l+r
                and roof['top']<e-roof['lift']):
            raise ValueError('Unbalanced tiled roof')
    elif 'eaves' in roof:
        if roof['eaves']!=[l-17,r+17]:raise ValueError('Detached crown')
    else:
        a,z=roof['core']
        if not (a in posts and z in posts and a<dx<z and roof['top']<roof['deck']<e):
            raise ValueError('Unseated roof module')
    fire=[q for q in d['bays'] if q['opening']=='fire']
    if len(fire)!=len(roof['fixtures']):
        raise ValueError('Missing exhaust')
    for q,f in zip(fire,roof['fixtures']):
        x,y=f['at'];axis=f['axis'];rad=f['radius']
        if not (f['type']=='flue' and x==q['socket'][0] and q['canopy']=='hood'
                and axis==[[x,h] for h in (b,q['sill'],s['header'],e,y,roof['top']-19)]
                and all(i[1]>j[1] for i,j in zip(axis,axis[1:]))
                and len(f['rim'])==6 and all(abs(u-x)<=rad+6 and roof.get('deck',roof['top'])<v<e for u,v in f['rim'])
                and ('core' not in roof or x+rad+6<a or x-rad-6>z)):
            raise ValueError('Broken or obstructed exhaust')


def chamfer(a,t,z,b,c):
    return [(a+c,t),(z-c,t),(z,t+c),(z,b-c),(z-c,b),(a+c,b),(a,b-c),(a,t+c)]


def lattice(p,a,t,z,b):
    p.block(a,t,z,b,'lacquer',77,2,48)
    p.block(a+4,t+4,z-4,b-4,'lime',186,1)
    for x in range(a+11,z-5,10):
        p.line([(x,t+4),(x,b-4)],'oak',63,2)
    for y in (t+11,t+16,b-16,b-11):
        p.line([(a+3,y),(z-3,y)],'oak',68,2)
    for x in range(a+25,z-10,30):
        p.block(x-2,t,x+2,b,'lacquer',101,1)


def port(p,a,t,z,b):
    p.patch(chamfer(a,t,z,b,10),'alloy',59,3,70)
    p.patch(chamfer(a+5,t+5,z-5,b-5,7),'ion',30,2)
    for y in range(t+8,b-7):
        p.line([(a+9,y),(z-9,y)],'ion',round(41+71*(y-t)/(b-t)))
    for x in range(a+30,z-12,44):
        p.poly([(x-16,b-9),(x-7,b-9),(x+9,t+9),(x,t+9)],'ion',123)
        p.block(x-3,t+2,x+3,b-2,'alloy',93,1)
    p.line([(a+11,t+6),(z-11,t+6)],'ion',212,2)


def portal(p,d):
    x,b=d['door_px'];b-=1
    w=style(d.get('world','timber'),'door')
    if w=='timber':
        from .facade import portal as wooden
        wooden(p,x,b,{q['opening'] for q in d['bays']})
        return
    if w=='east-asian':
        p.block(x-58,b-190,x+58,b,'oak',26,4)
        for c in (x-25,x+25):
            p.block(c-24,b-181,c+24,b-6,'lacquer',116,3)
            lattice(p,c-21,b-175,c+21,b-76)
            p.block(c-20,b-69,c+20,b-16,'lacquer',71,3)
            p.block(c-16,b-65,c+16,b-20,'lacquer',126,2)
            u=c+(14 if c<x else -14)
            p.oval(u,b-84,5,6,'brass',173)
            p.oval(u,b-84,3,4,'oak',46)
        for u in (x-68,x+68):
            p.line([(u,b-207),(u,b-182)],'brass',109,3)
            p.oval(u,b-155,15,26,'lacquer',128)
            p.oval(u-3,b-155,9,22,'honey',162)
            for y in range(b-174,b-131,6):
                p.line([(u-13,y),(u+13,y)],'lacquer',79,2)
            for y in (b-180,b-131):p.block(u-9,y-2,u+9,y+3,'brass',100,1)
            p.line([(u,b-129),(u,b-112)],'lacquer',155,4)
        key='slate'
    elif w=='oasis':
        for r,k,v in [(63,'lime',187),(55,'adobe',68),(48,'oak',30),(43,'verdigris',96)]:
            p.patch(arch(x,b-139-r,r,b),k,v,3,42)
        for u in range(-39,42,9):
            top=b-139-round(math.sqrt(43**2-u*u))
            p.line([(x+u,top),(x+u,b-3)],'verdigris',53,2)
            p.line([(x+u+2,top+2),(x+u+2,b-3)],'verdigris',149)
        for y in (b-129,b-45):
            p.block(x-42,y,x+42,y+7,'brass',91,2)
            for u in range(x-36,x+42,12):p.oval(u,y+3,2,2,'brass',194)
        for u in (x-10,x+10):
            p.oval(u,b-92,6,7,'brass',188)
            p.oval(u,b-92,4,5,'oak',43)
        lamp(p,x-69,b-142)
        key='adobe'
    else:
        for i,v in [(0,152),(7,58),(13,21)]:
            p.patch(chamfer(x-61+i,b-191+i,x+61-i,b+2,20-i//2),'alloy',v,3,66)
        for side in (-1,1):
            a=x-45 if side<0 else x+2
            p.patch(chamfer(a,b-171,a+43,b-5,9),'alloy',122,3)
            port(p,a+4,b-154,a+39,b-98)
            p.block(a+6,b-61,a+37,b-17,'alloy',74,2)
            for y in range(b-53,b-23,6):p.line([(a+11,y),(a+31,y)],'alloy',32,3)
        p.block(x-26,b-92,x+26,b-67,'alloy',49,3,71)
        for k,r,v in [('alloy',17,168),('alloy',12,27),('brass',9,171),('alloy',5,64)]:
            p.oval(x,b-80,r,r,k,v)
        p.block(x-23,b-186,x+23,b-181,'ion',238,1)
        key='alloy'
    for i in range(2):
        p.block(x-55-i*6,b-8+i*8,x+55+i*6,b+1+i*8,key,159-i*29,2,42)


def fabric(p,a,z,y,k):
    n=max(4,(z-a)//17)
    p.shadow([(a,y),(z,y),(z,y+36),(a,y+36)],78,4)
    for i in range(n):
        u=a+round((z-a)*i/n);v=a+round((z-a)*(i+1)/n)
        h=y+18+round(8*math.sin(math.pi*(i+.5)/n))
        color='lime' if i%4==1 else k
        p.patch([(u,y),(v,y),(v,h),(u,h)],color,153+i%3*12,2)
        p.poly([(u,h),(v,h),(v-2,h+5),((u+v)//2,h+9),(u,h+4)],color,104)
        p.line([(u,h-5),(v,h-5)],'honey',186,2)
        p.line([((u+v)//2,h+8),((u+v)//2,h+13)],'brass',155,2)
    p.beam((a-2,y),(z+2,y),5,110)


def frontage(p,d,fittings):
    l,e,r,b=d['facade'];s=d['shell'];h=s['header'];w=style(d.get('world','timber'),'wall')
    windows=style(d.get('world','timber'),'windows')
    east=w=='east-asian';sand=w=='oasis'
    body,post,base={'timber':('lime','oak','ashlar'),'east-asian':('lime','lacquer','slate'),
                    'oasis':('adobe','adobe','adobe'),
                    'outpost':('alloy','alloy','alloy')}[w]
    if isinstance(d.get('world'),dict):
        body,base,post=(d['world'][key] for key in ('body','base','trim'))
    if 'form' in d:
        from .bodies import mass
        mass(p,d,body,post,base,windows)
    else:
        p.block(l,e,r,b,body,163 if east or sand else 83,5)
        if sand:
            for _ in range((r-l)*2):
                x=p.r.randint(l+4,r-11);y=p.r.randint(e+5,b-5)
                p.line([(x,y),(x+p.r.randrange(2,8),y)],body,p.r.randint(129,184),2)
        for a,z in zip(s['posts'],s['posts'][1:]):
            if w=='outpost':
                p.patch(chamfer(a+4,e+6,z-4,b-28,15),body,146,4,66)
            for j in range(2):
                y=b-38+j*19
                p.block(a,y,z,y+18,base,120-j*23,3,41)
                if w=='outpost':
                    for u in range(a+15,z-12,13):
                        p.line([(u,y+5),(u-4,y+13)],base,48,5)
            if d['recipe']['floors']==2:
                if windows=='east-asian':lattice(p,a+14,e+18,z-14,h-9)
                elif windows=='oasis':
                    for x in range(a+32,z-20,48):
                        p.patch(arch(x,e+19,15,h-13),'adobe',74,3)
                        p.patch(arch(x,e+25,10,h-13),'oak',40,2)
                        for u in (-5,0,5):p.line([(x+u,e+33),(x+u,h-14)],'brass',133,2)
                else:port(p,a+15,e+17,z-15,h-11)
        p.block(l,h-8,r,h+5,post,120,2,56)
        for x in s['posts']:
            if east:
                p.block(x-8,e,x+8,b-19,post,110,2,69)
                p.line([(x-4,e),(x-4,b-26)],post,172,3)
                for i in range(3):
                    y=e+23-9*i;rad=12+8*i
                    p.block(x-rad,y,x+rad,y+8,'verdigris' if i%2 else post,129,2,46)
                    for u in (x-rad+4,x+rad-4):p.oval(u,y+3,3,3,'brass',174)
            elif sand:
                p.patch([(x-8,e),(x+8,e),(x+11,b),(x-11,b)],body,179,4,57)
            else:
                p.block(x-10,e,x+10,b,post,39,2,64)
                for y,end in ((e,h+10),(h+12,b-32)):
                    p.block(x-7,y,x+7,end,post,154,2)
                    p.block(x-3,y+7,x+3,end-7,post,64,1)
                p.block(x-4,h+22,x+4,h+47,'ion',206,1)
            p.block(x-12,b-25,x+12,b,base,153,3,54)
    for q in d['bays']:
        if q['opening']=='blank':continue
        x,y=q['socket'];rad=q['radius'];a=x-rad;z=x+rad;t=y+29
        h=y
        if w=='timber':
            opening(p,q,fittings)
            canopy(p,q)
            continue
        if sand:
            # Shallow segmental arch above the full rectangular work opening.
            for off,v in ((6,195),(1,66)):
                arc=[(x+round((rad+off)*math.cos(i*math.pi/28)),
                      t+12-round((34+off)*math.sin(i*math.pi/28))) for i in range(29)]
                p.patch([(z+off,q['sill'])]+arc+[(a-off,q['sill'])],body,v,3,48)
        if q['opening']=='glass':
            if windows=='east-asian':
                lattice(p,a,t,z,q['sill'])
                if q['screen']=='open':
                    p.block(a+13,t+13,z-13,q['sill']-12,'oak',47,2)
                    p.block(a+17,t+18,z-17,q['sill']-15,'honey',132,2)
                    pot(p,x,q['sill']-8,14,'terracotta')
            elif windows=='oasis':
                p.block(a,t,z,q['sill'],'oak',39,3)
                for u in (a,z-22):
                    p.block(u,t,u+22,q['sill'],'verdigris',103,2)
                    for v in range(t+7,q['sill']-4,7):
                        p.line([(u+3,v),(u+18,v)],'verdigris',157,3)
                p.block(a+24,t+3,z-24,q['sill']-5,'honey',104,3)
                if q['screen']=='open':pot(p,x,q['sill'],14,'terracotta')
                else:
                    for u in range(a+27,z-24,10):
                        p.line([(u,t+3),(u,q['sill']-5)],'oak',63,3)
                    for v in range(t+14,q['sill']-6,20):
                        p.line([(a+23,v),(z-23,v)],'oak',66,3)
            else:
                port(p,a,t,z,q['sill'])
                if q['screen']=='screen':
                    for j in range(4):
                        p.block(a+6,t+4+j*9,z-6,t+12+j*9,'alloy',131-j*12,1)
        elif q['opening'] in ('fire','rack','library','bottles'):
            workshop(p,w,q)
        elif 'form' in d and indoors(q):
            from .bodies import reading
            reading(p,w,q,fittings)
        else:opening(p,q,fittings)
        if q['canopy']=='hood':
            if east:canopy(p,q)
            elif sand:
                for j in range(5):
                    width=rad-j*(rad-20)//4
                    p.block(x-width,h+30-10*j,x+width,h+41-10*j,'adobe',136+j*8,2,52)
                p.block(a,h+36,z,h+41,'oak',49,1)
            else:
                p.patch(chamfer(a,h-5,z,h+37,10),'alloy',119,3,65)
                for u in range(a+10,z-8,9):
                    p.line([(u,h+4),(u-3,h+21)],'alloy',42,5)
                p.block(a+10,h+29,z-10,h+32,'brass',189,1)
            p.block(x-21,e+3,x+21,h-3,base,101,2,48)
            for u in range(x-16,x+20,8):p.line([(u,e+8),(u,h-6)],base,165,3)
        elif w=='outpost':
            p.patch(chamfer(a-4,h+3,z+4,t-3,6),'alloy',83,2,63)
            p.block(a+6,t-12,z-6,t-7,'ion',225,1)
            for u in (a,z):
                p.block(u-4,t,u+4,q['sill']+3,'alloy',149,2)
                for v in (t+6,q['sill']-4):p.oval(u,v,2,2,'alloy',40)
            if q['canopy'] in ('herbs','trellis'):
                for u in range(a+12,z-5,28):bunch(p,u,h+5,17)
        elif sand:
            if q['canopy']!='lintel':
                fabric(p,a-3,z+3,h-3,'petal' if q['canopy']=='shade' else 'verdigris')
        elif q['canopy']=='shade':
            p.beam((a,h+3),(z,h+3),6,121,'lacquer')
            for u in range(a+2,z-15,21):
                p.patch([(u,h+5),(u+19,h+5),(u+18,t+5),(u,t+3)],'verdigris',96,1)
                p.oval(u+9,h+18,5,5,'lime',174)
                p.oval(u+9,h+18,3,3,'verdigris',101)
        elif q['canopy']=='lintel':
            lattice(p,a,h+5,z,t-2)
        else:canopy(p,q)
        p.block(a-4,q['sill']+2,z+4,q['sill']+10,base,159,2,48)
    if 'form' in d:
        from .bodies import supports
        supports(p,d,post,base)
    portal(p,d)


def tiled(p,d):
    roof=d['roof'];a,z=roof['eaves'];u,v=roof['ridge']
    t=roof['top'];e=d['shell']['plate'];k=roof['material']
    n=round((z-a)/19);rows=round((e-t)/roof['course'])
    # The swept corners and the ridge share the same longitudinal parameter.
    def at(i,j):
        f=i/n;g=j/rows
        x=(u+(v-u)*f)*(1-g)+(a+(z-a)*f)*g
        y=t+(e-t)*(1.46*g-.46*g*g)-abs(f*2-1)**5*(14+g*(roof['lift']-14))
        return round(x),round(y)
    edge=[at(i,rows) for i in range(n+1)]
    # A deep soffit ties the lifted verge back into the end brackets.
    p.poly(edge+[(z-35,e+9),(a+35,e+9)],'oak',36)
    for x,y in edge:
        p.line([(x,y),(max(a+38,min(z-38,x)),e+7)],'lacquer',76,5)
    p.shadow(edge+[(x,y+23) for x,y in reversed(edge)],90,5)
    p.patch(edge+[(x,y+14) for x,y in reversed(edge)],'lacquer',84,2)
    for x,y in edge:p.block(x-4,y+3,x+4,y+13,'brass',153,1)
    p.poly([at(i,0) for i in range(n+1)]+edge[::-1],k,42)
    for j in range(rows):
        for i in range(n):
            corners=[at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)]
            tone=round(130-49*j/rows+roof['tone']+p.r.randrange(-13,13))
            p.poly(corners,k,tone)
            p.line(corners[2:],k,tone-44,3)
            p.line([at(i,j+.91),at(i+1,j+.91)],k,tone+29,1)
        for i in range(n+1):
            for offset,width,light in ((2,10,39),(0,8,111),(-2,3,172),(-3,1,206)):
                p.line([(x+offset,y) for x,y in (at(i,j),at(i,j+1))],k,light-j*3,width)
            p.line([at(i-.2,j+1),at(i+.2,j+1)],k,61,2)
    for x,y in edge:
        for rad,val in ((6,45),(5,158),(4,71),(2,139)):p.oval(x,y,rad,rad,k,val)
    for i in (0,n):
        path=[at(i,j/2) for j in range(2*rows+1)]
        # Continuous bed under the verge covers the mitres of the stair-stepped ribs.
        side=-1 if i==0 else 1
        p.poly([(x+side*8,y) for x,y in path]+[(x-side*10,y) for x,y in path[::-1]],k,49)
        for off,width,light in ((0,13,49),(-2,8,119),(-5,3,193)):
            p.line([(x+off,y) for x,y in path],k,light,width)
    ridge=[at(i,0) for i in range(n+1)]
    for offset,width,light in ((0,23,37),(-5,15,106),(-10,4,176)):
        p.line([(x,y+offset) for x,y in ridge],k,light,width)
    for x,y in ridge:p.line([(x,y-11),(x,y+5)],k,73,2)
    for x,y,side in [(u,t-14,-1),(v,t-14,1),(a,e-roof['lift'],-1),(z,e-roof['lift'],1)]:
        p.patch([(x-side*21,y+7),(x+side*6,y+6),(x+side*8,y-25),
                 (x,y-14),(x-side*16,y-9)],k,107,2)
        p.oval(x,y-3,5,5,'brass',164)


def flat(p,d):
    l,e,r,b=d['facade'];roof=d['roof'];t=roof['top'];y=roof['deck']
    a,z=roof['core'];k=roof['material'];sand=style(d['world'],'roof')=='oasis'
    # Deck seams converge towards the rear parapet.
    p.patch([(l,e),(l+14,y),(r-14,y),(r,e)],k,165,3)
    for x in range(l+22,r-8,roof['course']*(1 if sand else 3)):
        u=round(x+14-28*(x-l)/(r-l))
        p.line([(u,y),(x,e)],k,131 if sand else 74,2)
        p.line([(u+2,y),(x+2,e)],k,191,1)
    if p.covering not in (None,'earth','alloy') and sand:
        p.tiles([(l,e),(l+14,y),(r-14,y),(r,e)],k,(l,y),(1,0),(0,1),22,18,0,recede=True)
    if sand:
        p.block(l+12,y-26,r-12,y+5,k,121,3)
        p.block(l+10,y-29,r-10,y-21,'lime',189,2)
        for x,dx in ((l,14),(r,-14)):
            p.patch([(x,e),(x+dx,y-29),(x+2*dx,y-29),(x+dx,e)],k,128,3)
            p.line([(x,e-22),(x+dx,y-26)],'lime',202,7)
        p.shadow([(a,t),(z,t),(z+46,y+39),(a+31,y+39)],68,5)
        p.block(a,t,z,y+18,k,152,5)
        p.block(a-4,t-5,z+4,t+6,'lime',191,2,47)
        for u in range(a+21,z-11,31):
            p.patch(arch(u,t+10,10,y-7),'adobe',65,2)
            p.patch(arch(u,t+14,7,y-9),'oak',38,1)
        for u in (a,z):p.block(u-6,t-16,u+6,t+8,k,183,2)
        for u in (a+5,z-5):
            p.beam((u,y+8),(u,y+52),6,93)
        fabric(p,a+3,z-3,y+3,'petal' if roof['tone']<0 else 'verdigris')
        if roof['structure']=='garden':
            for u in (l+50,r-47):pot(p,u,e-23,19,'terracotta')
        p.block(l,e-29,r,e+7,k,145,4,64)
        p.block(l-3,e-34,r+3,e-25,'lime',186,2)
        for x in d['shell']['posts']:
            p.block(x-11,e-46,x+11,e+9,k,167,3,39)
            p.block(x-12,e-48,x+12,e-42,'lime',192,2)
        for x in range(l+27,r-19,29):
            p.block(x-5,e-5,x+5,e+6,'oak',75,2,49)
    else:
        for v in range(y+10,e-8,29):
            p.line([(l+14,v),(r-14,v)],k,69,3)
            p.line([(l+14,v+2),(r-14,v+2)],k,192,1)
        for u,v in zip(d['shell']['posts'],d['shell']['posts'][1:]):
            if a<=u and v<=z:continue
            p.patch(chamfer(u+5,y-15,v-5,e-9,14),k,112,3,76)
            p.patch(chamfer(u+11,y-11,v-11,e-30,12),k,162,3)
            p.patch(chamfer(u+20,y+4,v-20,e-44,8),k,36,3)
            if p.covering not in (None,'alloy'):
                p.tiles(chamfer(u+14,y-7,v-14,e-31,8),k,(u,y),(1,0),(0,1),21,17,0,recede=True)
            elif roof['structure']=='garden':
                port(p,u+19,y+3,v-19,e-43)
                for x in range(u+33,v-25,23):bunch(p,x,y+12,20)
            elif (u+v)//2%3 and roof['structure']!='vented':
                x=(u+v)//2;cy=(y+e-40)//2
                rad=min((v-u)//2-23,(e-y-48)//2)
                for size,val in ((rad,157),(rad-3,27)):p.oval(x,cy,size,size,k,val)
                for j in range(8):
                    angle=math.pi*j/4
                    p.poly([(x,cy)]+[(x+(rad-5)*math.cos(angle+i),
                                      cy+(rad-5)*math.sin(angle+i)) for i in (0,.48)],k,118)
                p.oval(x,cy,6,6,'ion',170)
            else:
                for j in range(y+10,e-46,8):
                    p.block(u+26,j,v-26,j+4,k,96,1)
            p.block(u+18,e-25,v-18,e-17,'brass',161,1)
        p.patch(chamfer(a,t,z,e-8,21),k,135,5,93)
        p.patch(chamfer(a+9,t+9,z-9,y+11,14),k,62,3)
        port(p,a+17,t+17,z-17,y+2)
        p.patch(chamfer(a+8,y+16,z-8,e-14,10),k,89,3)
        for x in range(a+18,z-19,17):
            p.line([(x,y+25),(x,e-25)],k,42,8)
            p.line([(x-3,y+25),(x-3,e-25)],k,146,2)
        p.block(l-5,e-12,r+5,e+9,k,45,3,62)
        for x in d['shell']['posts']:
            p.patch(chamfer(x-13,e-19,x+13,e+12,5),k,161,2)
            p.block(x-7,e-8,x+7,e-3,'ion',201,1)


def exhaust(p,d,f):
    x,y=f['at'];r=f['radius'];top=f['axis'][-1][1]
    k=d['world']['trim'] if isinstance(d['world'],dict) else {'east-asian':'tile','oasis':'adobe','outpost':'alloy'}[d['world']]
    rim=f['rim']
    p.patch(rim,k,35,2,91)
    p.shadow([(x-r,top),(x+r,top),(x+r,y),(x-r,y)],69,5,12,7)
    for u in range(-r,r+1):
        p.line([(x+u,top),(x+u,y+round(5*(1-(u/r)**2)))],k,
               round(75+95*math.sin(math.pi*(u+r)/(2*r))**2-28*u/r))
    for v in range(y-9,top+14,-24):
        p.block(x-r-2,v-3,x+r+2,v+2,k,114,1,46)
    p.line(rim[3:]+[rim[0]],k,166,4)
    for v in (top+13,top):
        p.block(x-r-6,v,x+r+6,v+7,k,143,2,65)
    p.block(x-r+2,top+6,x+r-2,top+14,'alloy',26,1)
    for u in range(x-r+4,x+r,9):p.line([(u,top+5),(u,top+14)],k,139,3)
    p.oval(x,top,r+5,6,k,182)
    p.oval(x,top,r-3,4,'alloy',26)


def draw(p,d,fittings):
    frontage(p,d,fittings)
    p.r=random.Random(d['streams']['structure'])
    from .custom import crown, ornament
    kind=style(d['world'],'roof')
    if 'eaves' in d['roof'] and p.covering not in (None,'tiles'):
        from .coverings import curved
        curved(p,d)
    elif kind in ('spire','vault'):crown(p,d)
    elif kind=='east-asian':tiled(p,d)
    else:flat(p,d)
    if isinstance(d['world'],dict):ornament(p,d)
    for f in d['roof']['fixtures']:exhaust(p,d,f)


def ebook(p,x,b,r):
    # Two backlit leaves share a folding hinge resting on a narrow cradle.
    p.block(x-12,b-5,x+12,b,'alloy',126,1)
    for side in (-1,1):
        u=x+side*r
        p.patch([(x,b-30),(u,b-38),(u+side*3,b-10),(x,b-3)],'alloy',79,2)
        p.patch([(x+side*2,b-29),(u-side*2,b-35),(u,b-12),(x+side*2,b-6)],'ion',205,1)
        for j in range(4):
            y=b-24+4*j
            p.line([(x+side*5,y),(u-side*(7 if j==3 else 3),y-4)],'slate',84,2)
    p.line([(x,b-28),(x,b-4)],'alloy',49,2)
    p.line([(x+6,b-9),(x+9,b+4),(x+13,b+1)],'petal',173,3)


def reader(p,x,y,r):
    p.block(x-13,y-4,x+13,y+1,'alloy',142,1)
    p.block(x-5,y-15,x+5,y-3,'alloy',71,1)
    p.patch(chamfer(x-r,y-45,x+r,y-9,6),'alloy',143,2,47)
    p.patch(chamfer(x-r+4,y-41,x+r-4,y-13,4),'ion',49,1)
    for j in range(4):
        v=y-36+j*6
        p.line([(x-r+9,v),(x+(j%3)*4,v)],'ion',191-j*14,2)
    p.oval(x+r-11,y-27,5,6,'ion',169)
    p.oval(x+r-11,y-27,3,4,'ion',67)


def workshop(p,w,q):
    x,h=q['socket'];r=q['radius'];b=q['sill'];a=x-r;z=x+r;t=h+29
    kind=q['opening'];tech=w=='outpost';east=w=='east-asian'
    k='alloy' if tech else 'lacquer' if east else 'adobe'
    trim='ion' if tech else 'brass'
    p.patch(chamfer(a,t-3,z,b+4,9),k,110,3,74)
    p.patch(chamfer(a+5,t+2,z-5,b,7),k,33,2)
    if kind=='fire':
        rad=min(65,r-9)
        if tech:
            # Refractory liners taper into the integral extraction throat.
            for i,v in ((0,76),(5,143),(11,32)):
                p.patch(chamfer(a+i,t+i,z-i,b,17-i),k,v,3)
            for u in (a+7,z-7):
                for y in range(t+21,b-15,17):
                    p.block(u-3,y,u+3,y+10,'brass',183,1)
            for u in range(a+17,z-16,14):
                p.block(u-4,t+14,u+5,b-10,'alloy',57,1)
                p.line([(u-3,t+24),(u-3,b-15)],'honey',105,2)
        elif east:
            for u in (a+6,z-6):
                p.block(u-6,t,u+6,b,'slate',96,3)
                for y in (t+17,b-12):p.block(u-7,y,u+7,y+6,'brass',167,1)
            for j in range(4):
                p.block(a+12+j*3,t+8+j*5,z-12-j*3,b,'terracotta',46+j*13,1)
        else:
            for j in range(4):
                p.patch(arch(x,t+3+j*5,rad+6-j*4,b),'adobe',177-j*46,3)
        firebed(p,x,b,rad,random.Random(x*817+t))
    elif kind=='rack':
        if tech:
            for u in range(a+14,z-8,12):
                for y in range(t+11,b-8,12):p.oval(u,y,2,2,k,91)
            for u in range(a+21,z-16,31):
                y=t+p.r.randint(49,68)
                p.block(u-9,t+10,u+9,y,k,141,2,41)
                p.block(u-5,t+16,u+5,y-4,k,54,1)
                p.block(u-3,y-2,u+3,y+23,k,168,1)
                p.block(u-7,y+17,u+7,y+24,trim,162,1)
                for j in range(3):p.line([(u-4,t+24+j*6),(u+4,t+24+j*6)],trim,178,2)
        else:
            for u in (a+15,z-15):p.block(u-3,t+6,u+3,b-5,k,136,1)
            for j in range(3):
                y=t+19+j*32
                rise=1 if east else 12
                p.patch([(a+26,y),(z-24,y-2),(z-9,y-rise-5),(z-18,y+5),
                         (a+26,y+9)],'slate',166,1,49)
                p.line([(a+26,y+8),(z-18,y+4),(z-9,y-rise-5)],'lime',230,2)
                p.block(a+7,y,a+28,y+8,'oak',118,1)
                for u in range(a+9,a+27,5):p.line([(u,y),(u+2,y+7)],trim,174,2)
                p.block(a+26,y-5,a+30,y+14,trim,172,1)
    else:
        for j in range(3):
            y=b-4-j*35
            if tech and kind=='library' and p.book_fittings:
                volumes(p,a+8,z-8,y-2,31)
            elif tech:
                for u in range(a+14,z-10,16 if kind=='library' else 22):
                    height=p.r.randint(18,26)
                    if kind=='library':
                        p.block(u-6,y-height,u+6,y-2,k,123,1)
                        p.block(u-4,y-height+4,u+4,y-10,'ion',75,1)
                        p.line([(u-3,y-6),(u+3,y-6)],'ion',205,2)
                    else:
                        glass(p,u,y-4,height,p.r.choice(('ion','foliage','honey')))
                        p.block(u-6,y-6,u+6,y-1,k,146,1)
            elif kind=='bottles':
                for u in range(a+16,z-13,20):
                    glass(p,u,y-4,p.r.randint(15,25),p.r.choice(('verdigris','honey','petal')))
            elif east and 'form' in q:
                for u in range(a+10,z-32,37):
                    for i in range(p.r.randint(2,3)):
                        binding(p,u,y-2-i*9,31,p.r.choice(('verdigris','slate','chestnut','lime')))
                if z-a<53:binding(p,x-14,y-3,28,'lime')
            elif east:
                for u in range(a+15,z-10,15):
                    p.block(u-6,y-26,u+6,y-1,'lime',172,2)
                    p.block(u-7,y-16,u+7,y-11,'lacquer',111,1)
                    p.oval(u,y-26,6,3,'brass',164)
                    p.oval(u,y-26,3,2,'oak',89)
            else:volumes(p,a+9,z-9,y-3,28)
            p.block(a+4,y-2,z-4,y+3,k,152,1)
            p.line([(a+6,y-2),(z-6,y-2)],trim,163,1)


def workbench(p,w,q):
    w=style(w,'wall')
    kind=q['front']
    if indoors(q) or kind in ('clear','chair','desk'):return False
    x,b=q['foot'];r=min(62,q['radius']-3);a=x-r;z=x+r
    tech=w=='outpost';east=w=='east-asian'
    k='alloy' if tech else 'lacquer' if east else 'adobe'
    if q.get('form')=='treehouse':
        k='oak'
        p.patch([(a-3,b-6),(z+3,b-6),(z+5,b+4),(a-5,b+4)],'oak',118,2)
        p.line([(a-3,b+2),(z+3,b+2)],'brass',150,2)
    p.oval(x,b+1,r+1,4,k,37)
    if kind in ('plants','planter'):
        pot(p,x,b-8,min(23,r//2),'verdigris' if east else k)
        p.patch(chamfer(a,b-21,z,b,6),k,136,2,44)
        for u in range(a+9,z-6,14):
            p.block(u-3,b-15,u+3,b-6,'ion' if tech else 'brass',166,1)
        return True
    y=b-43
    if east:
        for u in (a+9,z-9):
            p.block(u-5,y,u+5,b,k,116,2,41)
            p.block(u-8,b-6,u+8,b,'brass',138,1)
        p.block(a+9,b-19,z-9,b-14,k,87,1)
    else:
        p.patch(chamfer(a+5,y,z-5,b,7),k,114,3,49)
        if tech:
            p.patch(chamfer(a+12,y+9,z-12,b-6,5),k,48,2)
            for u in range(a+17,z-15,10):
                p.line([(u,y+13),(u-3,b-11)],k,113,4)
            p.block(x-13,y+13,x+13,y+17,'ion',206,1)
        else:
            fabric(p,a+7,z-7,y+1,'verdigris')
    p.patch([(a,y),(a+6,y-9),(z-6,y-9),(z,y),(z,y+7),(a,y+7)],k,163,2,36)
    if kind=='anvil':
        p.patch([(a+2,y-21),(z-2,y-21),(z-7,y-11),(x+12,y-10),(x+18,y),
                 (x-18,y),(x-11,y-10),(a+12,y-13)],'alloy' if tech else 'slate',113,2)
        p.line([(a+5,y-20),(z-4,y-20)],'ion' if tech else 'lime',209,3)
    elif tech and p.book_fittings and q['opening']=='library' and kind in ('folio','stack'):
        if kind=='folio':
            ebook(p,x,y-2,min(34,r-6))
        else:
            for j,key in enumerate(('petal','verdigris','slate')):
                binding(p,x-27+j*2,y-3-j*10,32,key)
            # Face-out edition on a sales stand with a ringed planet cover.
            p.block(x+7,y-40,x+28,y-2,'petal',126,2)
            p.line([(x+11,y-37),(x+11,y-4)],'brass',193,2)
            p.oval(x+19,y-24,6,7,'honey',196)
            p.line([(x+12,y-19),(x+26,y-28)],'lime',224,2)
    elif tech:
        reader(p,x,y-2,min(38,r-4))
    elif kind=='tools':
        for j in range(3):
            u=x-19+j*19
            p.block(u-7,y-19,u+7,y-4,'slate',137,2)
            p.oval(u,y-19,7,4,'slate',192)
            p.oval(u,y-19,3,2,'slate',56)
    elif kind=='stack':
        for j in range(3):binding(p,x-18,y-4-j*10,36,('verdigris','chestnut','oak')[j])
    else:
        p.block(a+10,y-37,z-10,y-3,'lime',185,1)
        for u in (a+10,z-10):p.block(u-4,y-42,u+4,y,'brass',138,2)
        for v in range(y-31,y-6,6):p.line([(a+20,v),(z-20,v)],'oak',93)
    return True
