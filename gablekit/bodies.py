"""Projected wall sections, raised floors and separate foundations."""
import random


def arrange(d,choice):
    world=d.get('world','timber')
    if isinstance(world,dict):
        auto={'spire':'treehouse','vault':'reef','swept':'veranda','terrace':'arcade','module':'pods'}[world['roof']]
    else:auto={'timber':'jetty','east-asian':'veranda','oasis':'arcade','outpost':'pods'}[world]
    form=auto if choice=='auto' else choice
    s=d['shell'];l,e,r,b=d['facade'];h=s['header'];dx=d['door_px'][0]
    s['form']=form
    rng=random.Random(d['streams']['structure']^0xFACE)
    s['entry']=[dx-69,h,dx+69,b]
    s['sections']=[]
    s['supports']=[]
    # Timber returns are already computed by the original hipped sections.
    if form=='jetty' and world=='timber':
        offset=rng.randint(9,16)
        for q in d['bays']:
            a,z=q['posts'];base=q['foot'][1]
            s['sections'].append(dict(span=[a,z],floor=base,projection=offset,
                                      upper=[a-offset,e,z+offset,h]))
        s['supports']=[[x,b-18] for x in s['posts']]
        return
    high_left=rng.getrandbits(1)
    for q in d['bays']:
        a,z=q['posts'];x=q['socket'][0];fire=q['opening']=='fire'
        margin={'jetty':5,'veranda':14,'arcade':11,'pods':13,'reef':9,'treehouse':16}[form]
        depth={'jetty':6,'veranda':22,'arcade':10,'pods':26,'reef':13,'treehouse':28}[form]
        depth+=rng.randrange(0,10)+int(q['opening']=='library')*5
        high=bool(x<dx)==high_left
        if q['upper']:
            depth={'jetty':9,'veranda':32,'arcade':13,'pods':34,'reef':20,'treehouse':40}[form]
            depth+=rng.randint(16,32) if high else rng.randint(-9,0)
        if fire:depth=0
        depth=max(depth,b-q['foot'][1])
        if q['opening'] in ('display','casement','library','bottles','rack'):
            depth=min(depth,h-e-15)
        base=b-depth
        inset=min(max(0,(z-a-116)//2),int((z-a)*{
            'veranda':.075,'pods':.08,'reef':.035,'arcade':.03,'treehouse':.12,'jetty':.04}[form]))
        if fire:inset=0
        u=a+margin;v=z-margin
        if high:u+=inset
        else:v-=inset
        x=(u+v)//2
        if fire:x=(a+z)//2
        ratio={'jetty':.84,'veranda':.72,'arcade':.62,'pods':.80,'reef':.57,'treehouse':.69}[form]
        radius=min(q['radius'],max(35,round((v-u)*ratio/2)+rng.randint(-4,5)))
        if fire:radius=min(q['radius'],max(35,(v-u)//2-5))
        if q['opening']=='casement':radius=max(min(43,q['radius']),radius)
        shift=min(depth,h-e-29)
        q.update(form=form,radius=radius,sill=base-56,foot=[x,base],socket=[x,h-shift])
        if q['upper']:q['upper']=[x,e+13]
        cap=h-shift
        loft=max(e+8,cap-55)
        if form=='arcade':loft=e+rng.randrange(4,18)
        if form=='treehouse':loft=e+rng.randrange(4,13)
        q['upper']=[x,loft+6] if q['upper'] and cap-loft>40 else None
        if not q['upper'] and cap-loft>40 and d['recipe']['floors']==1:loft=cap-36
        # The foot of each outside assembly is the near edge of its own platform.
        section=dict(span=[u,v],floor=base,level=cap,loft=loft,
                     projection=depth,legs=[u+8,v-8],seat=[a,e,z,e])
        s['sections'].append(section)
        for leg in section['legs']:s['supports'].append([leg,b-5])
    s['supports']+=[[dx-66,b-6],[dx+66,b-6]]
    check_body(d)


def jetty(p,d):
    s=d['shell'];l,e,r,b=d['facade'];h=s['header'];dx=d['door_px'][0]
    a=s['sections'][0]['projection']
    if d['recipe']['floors']==2:
        # Boxed ends project beyond the lower posts. Corbels bear on the lower wall.
        for x,sign in ((l,-1),(r,1)):
            p.patch([(x,e),(x+sign*a,e),(x+sign*a,h-4),(x,h+5)],'oak',92,2)
            p.block(min(x,x+sign*a)+2,e+12,max(x,x+sign*a)-2,h-14,'lime',133,1)
        p.beam((l-a,h-5),(r+a,h-5),14,132)
        for x in s['posts']:
            p.patch([(x-10,h-2),(x+10,h-2),(x+6,h+15),(x-6,h+15)],'oak',99,2,47)
    else:
        # Low, braced work sheds ahead of the two wall returns.
        for q in d['bays']:
            u,v=q['posts'];x=q['socket'][0]
            if q['opening']=='fire':continue
            o=a if u==s['posts'][0] else 0
            k=a if v==s['posts'][-1] else 0
            p.patch([(u,e+13),(v,e+13),(v+k,h-2),(u-o,h-2)],'oak',136,2,63)
            for j in range(u+4,v,15):
                p.line([(j,e+14),(j-o+(o+k)*(j-u)/(v-u),h-3)],'oak',78,3)
            p.beam((u-o,h-2),(v+k,h-2),7,104)
            for post in (u-o,v+k):
                if abs(post-dx)<80:continue
                p.block(post-5,h,post+5,q['foot'][1]-13,'oak',108,2,52)
                p.block(post-7,q['foot'][1]-17,post+7,q['foot'][1],'ashlar',147,2)


def mass(p,d,body,trim,base,windows):
    from .worlds import chamfer, lattice, port
    from .relief import arch
    s=d['shell'];form=s['form'];l,e,r,b=d['facade'];x=d['door_px'][0];h=s['header']
    if form=='pods':
        p.patch(chamfer(x-78,e,x+78,b,19),body,92,4)
        p.patch(chamfer(x-71,h-15,x+71,b,16),trim,151,3)
    elif form=='treehouse':
        p.patch([(x-84,e),(x+84,e),(x+60,h+70),(x+85,b),(x-85,b),(x-60,h+70)],trim,96,3)
    else:
        p.block(x-71,e,x+71,b,body,114,3)
    p.block(l-3,e-2,r+3,e+12,trim,93,2)
    if d['recipe']['floors']==2:
        if windows=='outpost':port(p,x-51,e+16,x+51,h-13)
        elif windows=='east-asian':lattice(p,x-44,e+16,x+44,h-14)
        else:p.patch(arch(x,e+19,24,h-13),trim,65,2)
    for q,part in zip(d['bays'],s['sections']):
        a,z=q['posts'];u,v=part['span'];floor=part['floor'];level=part['level'];top=part['loft']
        x=q['socket'][0];rad=(v-u)//2
        if form=='veranda':
            p.block(u,top,v,floor,body,92,3)
            for edge in (u,v):
                p.beam((edge,top),(edge,floor),8,89,trim)
            p.patch([(u,top),(u+13,top+14),(u+13,floor-5),(u,floor)],trim,62,2)
            p.patch([(u,floor-4),(v,floor-4),(z,b-11),(a,b-11)],'oak',157,2)
            for j in range(u+8,v,16):
                p.line([(j,floor-4),(j+(j-x)*.18,b-11)],'oak',83,2)
            p.block(a,b-11,z,b,base,95,2)
        elif form=='arcade':
            p.block(a+3,top,z-3,b,body,147,4)
            p.patch([(a+3,top),(u,top+18),(u,b-18),(a+3,b)],body,102,3)
            p.patch(arch(x,top+3,min(rad+6,90),floor),trim,76,4,54)
            p.patch(arch(x,top+12,min(rad,84),floor),body,59,4)
            p.block(u,floor-19,v,b,base,131,3)
        elif form=='pods':
            # Independent capsules share only the plate and a rear utility bridge.
            p.block(a,level+45,z,level+95,trim,50,3)
            p.patch(chamfer(u-8,top,v+8,floor,22),trim,61,4,65)
            p.patch(chamfer(u-4,top+4,v+4,floor-6,19),body,155,4)
            p.patch(chamfer(u+3,floor-39,v-3,floor-8,8),base,79,2)
            for j in range(u+13,v-10,9):
                p.line([(j,floor-32),(j-3,floor-16)],trim,154,3)
        elif form=='reef':
            p.oval(x,(top+floor)//2,rad+11,(floor-top)//2,body,129)
            p.oval(x,(top+floor)//2,rad+5,(floor-top)//2-6,body,159)
            p.block(x-16,e,x+16,top+18,trim,109,2)
            p.block(u,level+18,v,floor-24,body,149,5)
            for c in (u,v):
                p.oval(c,level+91,15,55,trim,127)
                p.oval(c-2,level+88,9,43,body,176)
            p.oval(x,floor-15,rad,20,base,109)
        elif form=='treehouse':
            p.patch([(u-11,top),(v+11,top),(v-4,level+90),(v+1,floor),
                     (u-1,floor),(u+4,level+90)],body,145,4)
            p.patch([(u,top),(x,top),(x-12,level),(u+6,level+31)],trim,74,3)
            # The platform returns to the central trunk behind the branch forks.
            inner=z if x<d['door_px'][0] else a
            edge=v if x<d['door_px'][0] else u
            p.patch([(inner,e+11),(edge,top+9),(edge,floor-9),(inner,floor-24)],'oak',73,2)
            p.beam((inner,e+26),(edge,level+30),10,123,'oak')
            p.block(a+3,floor-13,z-3,floor,base,115,2)
            for j in range(u,v,17):p.oval(j,floor-7,4,4,'oak',72)
        else:
            p.block(u,top,v,floor,body,156,3)
            p.block(u,floor-35,v,b,base,132,3)
            p.block(a,top,z,level,trim,117,3)
        if form in ('reef','arcade','veranda','treehouse'):
            for side in (-1,1):
                edge=x+side*(q['radius']+8)
                end=u+3 if side<0 else v-3
                if abs(end-edge)<11:continue
                p.patch([(edge,level+14),(end,level+28),(end,floor-40),(edge,floor-50)],
                        body,100 if side==1 else 177,2)
                if form=='veranda':
                    for j in range(min(edge,end)+3,max(edge,end),6):
                        p.line([(j,level+30),(j,floor-51)],trim,77,3)
                elif form=='arcade':
                    p.beam((end,level+30),(end,floor-28),10,146,trim)
                elif form=='reef':
                    for y in range(level+45,floor-55,29):
                        p.oval((edge+end)//2,y,8,11,base,91)
                        p.oval((edge+end)//2-2,y-2,5,7,'ion',149)
        if q['upper'] and level-top>40:
            t=top+6
            if form=='reef':
                rr=min(26,(level-t-6)//2)
                for c in ([x] if rad<73 else [x-28,x+28]):
                    p.oval(c,t+rr,rr,rr,trim,138)
                    p.oval(c,t+rr,rr-5,rr-5,'ion',74)
                    p.oval(c-5,t+rr-5,4,5,'ion',189)
            elif windows=='outpost':port(p,u+5,t,v-5,level-5)
            elif windows=='east-asian':lattice(p,u+4,t,v-4,level-5)
            else:
                for c in ([x] if rad<65 else [x-rad//2,x+rad//2]):
                    p.patch(arch(c,t,14,level-5),trim,58,2)
                    p.patch(arch(c,t+5,9,level-8),'honey',128,1)
        if q['opening']=='blank':
            p.block(u+7,level+25,v-7,floor-38,body,121,3)
            for j in range(u+13,v-8,23):p.line([(j,level+32),(j,floor-41)],trim,86,3)
        if form not in ('pods','reef','treehouse'):
            p.block(u,floor-36,v,floor-17,base,135,2)
        if form=='reef':
            p.line([(x-8,e),(x-8,top+6)],trim,166,3)
        elif top>e+9:
            p.block(u+6,e,v-6,top+3,trim,76,2)


def supports(p,d,trim,base):
    from .worlds import chamfer
    s=d['shell'];form=s['form'];l,e,r,b=d['facade'];dx=d['door_px'][0]
    for q,part in zip(d['bays'],s['sections']):
        a,z=q['posts'];u,v=part['span'];floor=part['floor'];h=part['level']
        if form=='pods':
            for x,direction in zip(part['legs'],(-1,1)):
                p.patch(chamfer(x-8,floor-20,x+8,b,4),trim,130,2)
                p.block(x-4,floor-12,x+4,b-4,base,80,1)
                p.block(x-12,b-10,x+12,b,trim,157,2)
                p.line([(x-direction*12,floor-8),(x,b-10)],trim,108,5)
            for x in (u,v):
                p.block(x-4,h+16,x+4,h+33,'ion',196,1)
        elif form=='treehouse':
            x=(u+v)//2
            p.patch([(x-23,floor-17),(x+23,floor-17),(x+13,b-14),(v+5,b),
                     (u-5,b),(x-13,b-14)],'oak',74,3)
            for side,end in ((-1,u),(1,v)):
                for j in range(3):
                    start=x+side*(12+j*3)
                    tip=end-side*j*9
                    p.beam((start,floor-14),(tip,b-5),11,113+j*14,'oak')
                p.block(end-13,b-10,end+13,b,base,112,1)
            for x in (a+5,z-5):
                p.beam((x,e),(x,h+18),12,115,trim)
        elif form=='reef':
            for x in part['legs']:
                p.oval(x,floor-14,16,20,base,129)
                p.patch([(x-8,floor-18),(x+8,floor-18),(x+14,b),(x-14,b)],base,115,3)
                p.oval(x,b-5,13,6,trim,148)
        elif form=='arcade':
            for x in (a,z):
                p.patch([(x-7,e),(x+7,e),(x+12,b),(x-12,b)],trim,151,4,44)
                p.block(x-14,b-28,x+14,b,base,156,3)
                p.block(x-11,e+11,x+11,h+8,trim,137,3)
        else:
            for x in (a,z):
                p.block(x-7,e,x+7,b-15,trim,120,2,63)
                p.line([(x-4,e+2),(x-4,b-18)],trim,178,2)
                p.block(x-10,b-19,x+10,b,base,149,2)
                for j in range(3):
                    rad=11+7*j;y=e+22-8*j
                    p.block(x-rad,y,x+rad,y+7,trim,110+j*17,2)
                    for end in (x-rad+4,x+rad-4):p.oval(end,y+3,3,3,'brass',180)
    for x in (dx-66,dx+66):
        p.block(x-7,e,x+7,b,trim,114,2)
        p.block(x-9,b-16,x+9,b,base,122,2)


def check_body(d):
    """Verify actual bearing, aperture and height relationships in the projected plan."""
    s=d['shell'];l,e,r,b=d['facade'];dx=d['door_px'][0]
    if (s['entry']!=[dx-69,s['header'],dx+69,b] or s['foundation']!=b or
            s['plate']!=e or len(s['sections'])!=len(d['bays']) or
            s['posts']!=sorted({x for q in d['bays'] for x in q['posts']})):
        raise ValueError('Broken body supports')
    expected=[[x,b-5] for part in s['sections'] for x in part['legs']]
    if s.get('supports')!=expected+[[dx-66,b-6],[dx+66,b-6]]:
        raise ValueError('Detached foundation supports')
    for q,part in zip(d['bays'],s['sections']):
        a,z=q['posts'];x,h=q['socket'];u,v=part['span']
        if not (a<u<x<v<z and (z<dx-62 or a>dx+62) and x==(u+v)//2
                and a+8<x-q['radius']<x+q['radius']<z-8
                and part['floor']==q['foot'][1]==q['sill']+56==b-part['projection']
                and part['seat']==[a,e,z,e] and e<part['loft']<=h==part['level']<q['sill']-60
                and part['legs']==[u+8,v-8]):
            raise ValueError('Detached bay, entrance overlap or broken sill')
        if q['opening']=='fire':
            f=next((f for f in d['roof']['fixtures'] if f['type']=='flue'),None)
            if (not f or any(pt[0]!=x for pt in f['axis']) or q['canopy']!='hood'
                    or q['foot'][1]!=b or h!=s['header']):
                raise ValueError('Discontinuous flue')


def reading(p,w,q,fittings):
    from .worlds import chamfer, reader, ebook
    from .fittings import open_book
    from .relief import leaf
    grove=q['form']=='treehouse'
    reef=q['form']=='reef'
    sand=w=='oasis' and not reef
    x,h=q['socket'];r=q['radius'];s=q['sill'];floor=s-11
    a=x-r;z=x+r;tech=w=='outpost'
    k='alloy' if tech else 'oak' if grove else 'tile' if reef else 'adobe' if sand else 'lacquer'
    p.patch(chamfer(a,h+28,z,s,10 if tech else 3),k,102,3)
    p.patch(chamfer(a+5,h+34,z-5,s-6,7),'ion' if tech else 'lime',49 if tech else 167,2)
    p.patch([(a+5,s-5),(a+11,s-22),(z-11,s-22),(z-5,s-5)],k,126,2)
    if reef or sand or grove:
        p.patch(chamfer(a+5,h+34,z-5,s-21,8),'verdigris' if reef else 'foliage' if grove else 'adobe',94,2)
        for u in range(a+12,z-6,16):
            if reef:
                v=h+47+(u*7)%32
                p.oval(u,v,4,5,'ion',157)
                p.oval(u-1,v-2,2,2,'lime',212)
            elif grove:
                leaf(p,u,h+45,11,u*.31,163)
            else:
                p.line([(u-5,h+37),(u,h+48),(u+5,h+37)],'brass',188,3)
    elif tech:
        for j in range(a+12,z-9,13):
            p.block(j-3,h+39,j+4,h+60,'alloy',103,1)
            p.line([(j-2,h+55),(j+3,h+55)],'ion',221,2)
    else:
        for u in range(a+10,z-7,11):
            p.line([(u,h+35),(u,s-23)],'oak',80,2)
    if q['front']=='desk':
        width=min(45,r-10)
        if grove:
            p.patch([(x-15,floor-31),(x+15,floor-31),(x+8,floor-9),(x+24,floor),
                     (x-24,floor),(x-8,floor-9)],'oak',117,2)
        elif reef:
            p.oval(x,floor-16,17,17,'lime',156)
            p.oval(x,floor-16,10,11,'ion',92)
        else:
            for u in (x-width+6,x+width-6):p.block(u-4,floor-31,u+4,floor,k,134,1)
        p.block(x-width,floor-38,x+width,floor-29,k,156,2)
        if tech and p.book_fittings:ebook(p,x-6,floor-37,min(30,width-7))
        elif tech:reader(p,x-5,floor-37,min(26,width-6))
        else:open_book(p,x-4,floor+6,min(23,width-6))
        u=x+width-9
        p.block(u-2,floor-57,u+2,floor-37,'brass',153,1)
        if grove or reef or sand:
            p.oval(u,floor-61,9,11,'verdigris',154)
            p.oval(u-2,floor-64,4,5,'honey',217)
        else:p.patch([(u-10,floor-57),(u-6,floor-69),(u+6,floor-69),(u+10,floor-57)],'verdigris',152,1)
        p.line([(u-8,floor-56),(u+8,floor-56)],'honey',239,2)
    elif grove or reef or sand:
        # A low floor cushion, scallop chair or bent-branch back, all on the room floor.
        if grove:
            for i in (-1,1):
                p.beam((x+i*17,floor-2),(x+i*24,floor-56),7,126,'oak')
                leaf(p,x+i*12,floor-48,19,i*.9,168)
            p.block(x-23,floor-25,x+23,floor-13,'oak',153,2)
            p.oval(x,floor-26,20,8,'foliage',169)
        elif reef:
            p.oval(x,floor-8,23,8,'lime',157)
            for i in range(-2,3):
                p.oval(x+i*10,floor-33+abs(i)*5,10,29-abs(i)*4,'petal',164-i*17)
            p.oval(x,floor-14,26,11,'lime',193)
        else:
            p.block(x-28,floor-12,x+28,floor,'brass',144,2)
            p.oval(x,floor-18,28,13,'verdigris',144)
            p.oval(x,floor-31,23,12,'petal',170)
            p.line([(x-21,floor-30),(x+21,floor-30)],'honey',188,2)
    else:
        p.block(x-20,floor-6,x+20,floor,k,148,1)
        p.block(x-5,floor-28,x+5,floor-4,k,121,2)
        p.patch(chamfer(x-23,floor-75,x+23,floor-24,9),k,157,2)
        p.patch(chamfer(x-17,floor-69,x+17,floor-31,7),'ion' if tech else 'verdigris',105,2)
        for u in (x-26,x+26):p.block(u-4,floor-45,u+4,floor-22,k,139,2)
        p.block(x-26,floor-32,x+26,floor-19,k,176,2)
        if tech and p.book_fittings:
            u=x-r+11
            p.block(u-5,floor-4,u+6,floor,k,148,1)
            p.line([(u,floor-3),(u,floor-79),(u+14,floor-88)],k,169,5)
            p.patch(chamfer(u+6,floor-90,u+31,floor-78,4),k,173,2)
            p.line([(u+9,floor-77),(u+28,floor-77)],'honey',231,4)
            ebook(p,x+3,floor-22,min(23,r-16))
    p.block(a,s-5,z,s+2,k,126,2)
