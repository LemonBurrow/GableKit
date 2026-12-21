"""Small sprite-scale roof sections. X runs east, Y north, Z up from the plate."""
from copy import deepcopy
from math import isclose

# A-B-C-D are the eaves, U-V the ridge. A zero hip run is a gable end.
FACES = {'front': (0,1,5,4), 'back': (3,2,5,4), 'west': (0,3,4), 'east': (1,2,5)}


def project(shell,point):
    x,y,z=point
    depth=y/shell['half']
    center=shell['vanish']
    k=1+.088*depth
    return [round(center+(x-center)/k),round(shell['plate']-(z+shell['recede']*depth)/k)]


def section(left,right,half,rise,west,east):
    return [[left,0,0],[right,0,0],[right,2*half,0],[left,2*half,0],
            [left+west,half,rise],[right-east,half,rise]]


def on_pitch(block,x,y):
    return [x,y,block[4][2]*y/block[4][1]]


def limits(block,y):
    a,b,_,_,u,v=block
    return a[0]+(u[0]-a[0])*y/u[1],b[0]+(v[0]-b[0])*y/v[1]


def opening(block,x,near,far,r):
    return [on_pitch(block,u,v) for u,v in ((x-r,near),(x+r,near),(x+r,far),(x-r,far))]


def dormer(block,x,r,front,kind):
    """Intersect each sloping cheek/rafter with the host plane."""
    half,rise=block[4][1:]
    base=on_pitch(block,x,front)[2]
    available=rise-base-6
    plate=base+min(82,round(available*.59))
    peak=plate+min(round(r*.74),available-(plate-base))
    end=plate*half/rise
    apex=peak*half/rise
    # The face of a dormer bears on the header between the nearest posts.
    # Its valleys meet the host plane at the actual intersection elevations.
    lip=[[x-r,front,plate],[x+r,front,plate]]
    # A hipped front sets back the start of the common ridge. Leaving two
    # parallel crests here would expose the host pitch through the rooflet.
    inset=min((apex-front)*.46,half*.31) if kind=='lantern' else 0
    spine=[x,front+inset,peak]
    valleys=[[[x,apex,peak],[x+s*r,end,plate],[x+s*r,front,base]]
             for s in (-1,1)]
    return dict(lip=lip,spine=spine,valleys=valleys)


def front_inset(shell):
    # Apparent difference in ground level for the recessed facade.
    if 'return' not in shell:return 0
    x,y=shell['return']
    return shell['plate']-project(shell,[x,y,0])[1]


def assemble(d):
    roof=d['roof'];l,e,r,b=d['facade'];dx=d['door_px'][0]
    half=d['lot'][1]*64+12
    a,z=l-15,r+14
    recede=round((e-roof['top'])*.36)
    rise=round((e-roof['top']-10)*1.088)-recede
    posts=sorted({u for q in d['bays'] for u in q['posts']})
    left=roof['wing'][0]==posts[0]
    style=roof['structure']
    shell=dict(half=half,plate=e,recede=recede,vanish=(l+r)//2,
               posts=posts,foundation=b,header=roof['header'],
               gutter=[[a,0,-6],[dx,0,-2],[z,0,-6]])
    # A short, flush frontage has one span, even over a furnace. Only a
    # separate end bay beyond another opening can carry a stepped return.
    joint=roof['wing'][1 if left else 0]
    if style=='stepped' and abs(joint-dx)>160:
        # The outer bay sits one short step back under the continuous plate.
        # Its side return bears directly under the change in roof height.
        shell['return']=[joint,round(half*.15)]
        inset=front_inset(shell)
        d['bays']=deepcopy(d['bays'])
        q=d['bays'][0 if left else -1]
        q['foot'][1]-=inset
        q['sill']-=inset
        lower=max(recede+9,rise-min(rise//3,roof['pitch']))
        high,low=(lower,rise) if left else (rise,lower)
        shell['vanish']=joint+(-167 if left else 167)
        wing=min(56,(joint-a if left else z-joint)//3)
        blocks=[section(a,joint,half,high,wing if left else min(135,(joint-a)//3),0),
                section(joint,z,half,low,0,wing if not left else min(135,(z-joint)//3))]
    else:
        run=min((z-a)//3,min(178,dx-a-55,z-dx-55) if style=='pavilion' else 118)
        if style in ('garden','vented'):
            # Reserve the narrower fitting clearance at BOTH ends. An offset
            # stack or greenhouse must not shift the ridge of a straight span.
            run=min(run,(roof['ridge']-a)//2,(z-roof['ridge'])//2)
        blocks=[section(a,z,half,rise,run,run)]
    shell['blocks']=blocks
    d['shell']=shell
    fire=next((q for q in d['bays'] if q['opening']=='fire'),None)
    mounted=[]
    for item in roof['fixtures']:
        kind=item['type'];x=item['at'][0]
        if kind=='flue' and not fire:
            continue
        index=next(i for i,v in enumerate(blocks) if v[0][0]<x<v[1][0])
        v=blocks[index]
        f=dict(type=kind,block=index)
        if kind=='flue':
            # One masonry chase directly behind the hearth, down to its pad.
            y=round(.62*half)
            radius=min(26,fire['radius']-13)
            # Splayed corners have a sloped cut back to each side return.
            rim=[on_pitch(v,x+u,y+t) for u,t in ((6-radius,-23),(radius-10,-23),
                 (radius,-5),(radius,23),(-radius,23),(-radius,-5))]
            cut=on_pitch(v,x,y)
            heights=[e-b,e-fire['sill'],e-fire['socket'][1]+16,0,cut[2],rise+44]
            f.update(axis=[[x,y,h] for h in heights],rim=rim)
            at=project(shell,cut)
        elif kind in ('loft','glasshouse','lantern'):
            y=round(half*(.09 if kind=='glasshouse' else .035))
            # Fit both valleys on the front face, never across a hip or step.
            radius=item['radius']
            rooflet=dormer(v,x,radius,y,kind)
            u,w=limits(v,rooflet['valleys'][0][1][1])
            radius=min(radius,int(min(x-u,w-x))-4)
            f.update(dormer(v,x,radius,y,kind))
            at=project(shell,on_pitch(v,x,y))
        else:
            near,far=round(.30*half),round(.69*half)
            u,w=limits(v,far)
            # Trim to the intersection of the pitch and this framed bay. A
            # steep hip must not push the sash into the next bay's opening.
            bay=next(q for q in d['bays'] if q['socket'][0]==x)
            if kind=='louvers':
                # A vent on the solid high pitch is framed by the rafters.
                # It may cross the line of a wall stud below the plate.
                u,w=int(u)+10,int(w)-10
            else:
                u=max(int(u)+8,bay['posts'][0]+14)
                w=min(int(w)-8,bay['posts'][1]-14)
            radius=min(item['radius'],(w-u)//2,70)
            x=max(u+radius,min(x,w-radius))
            f['rim']=opening(v,x,near,far,radius)
            at=project(shell,on_pitch(v,x,(near+far)/2))
        f.update(radius=radius,at=at)
        mounted.append(f)
    roof['fixtures']=mounted
    return d


def require(ok,message):
    if not ok:raise ValueError(message)


def check_structure(d):
    """Inspect the supplied sections directly, independent of random generation."""
    projected='form' in d and ('world' in d or d['shell']['form']!='jetty')
    if projected:
        from .bodies import check_body
        check_body(d)
    elif 'form' in d:
        require(d['shell'].get('supports')==[[x,d['facade'][3]-18] for x in d['shell']['posts']],
                'Missing timber bearings')
    if 'world' in d:
        from .worlds import check_section
        return check_section(d)
    s=d['shell'];roof=d['roof'];l,e,r,b=d['facade'];dx=d['door_px'][0]
    blocks=s['blocks'];posts=s['posts'];half=s['half']
    require(half==d['lot'][1]*64+12 and s['plate']==e and s['foundation']==b
            and e<s['header']==roof['header']<b,'Unsupported header or foundation')
    require(posts==sorted({u for q in d['bays'] for u in q['posts']})
            and posts[0]-l<=14 and r-posts[-1]<=14
            and all(0<y-x<=300 for x,y in zip(posts,posts[1:])),'Unbridged support span')
    require([dx-69,dx+69] in [[x,y] for x,y in zip(posts,posts[1:])],'Door jambs missing')
    out,crest,end=s['gutter']
    require(out[:2]==[l-15,0] and end[:2]==[r+14,0] and crest==[dx,0,-2]
            and -10<=out[2]<crest[2] and -10<=end[2]<crest[2],'Backfall or blocked gutter')
    recessed='return' in s
    if recessed:
        j,depth=s['return']
        require(roof['structure']=='stepped' and j in posts and j in roof['wing']
                and roof['wing']==d['bays'][0 if j<dx else -1]['posts']
                and j not in (posts[0],posts[-1]) and abs(j-dx)>160
                and 0<depth<half/4 and 0<front_inset(s)<=18,'Unsupported wall return')
    for q in d['bays']:
        if projected:continue  # Already checked against the recessed floor.
        u,w=q['posts'];x,y=q['socket']
        base=b-front_inset(s) if recessed and q['posts']==roof['wing'] else b
        require(x==(u+w)//2 and q['upper']==([x,e+18] if d['recipe']['floors']==2 else None)
                and y==s['header'] and y+32<q['sill']==base-56 and q['foot']==[x,base]
                and u+9<x-q['radius']<x+q['radius']<w-9
                and w==posts[posts.index(u)+1] and (w<dx-62 or u>dx+62),'Unsupported opening')
    require(len(blocks)==(2 if recessed else 1)
            and blocks[0][0][0]==l-15 and blocks[-1][1][0]==r+14,'Roof coverage')
    for i,v in enumerate(blocks):
        a,z,c,g,u,w=v
        require(a[1:]==z[1:]==[0,0] and c==[z[0],2*half,0] and g==[a[0],2*half,0]
                and u[1:]==w[1:] and u[1]==half and u[2]>s['recede']>0
                and a[0]<=u[0]<w[0]<=z[0],'Invalid ridge, eaves or roof fall')
        if not recessed:
            require(0<u[0]-a[0]==z[0]-w[0] and 2*s['vanish']==a[0]+z[0]
                    and project(s,u)[0]-a[0]==z[0]-project(s,w)[0],
                    'Asymmetric hips or off-center ridge on a straight span')
        if i:
            prev=blocks[i-1]
            require(prev[1]==a and prev[2]==g and prev[5][0]==u[0]==a[0]
                    and prev[5][2]!=u[2] and a[0]==s['return'][0]
                    and (prev[5][2]<u[2])==(a[0]<dx),'Broken step wall or drainage')
        # Each nonvertical face has a high ridge/hip and a free, level outer eave.
        for face,indices in FACES.items():
            p,q,*high=[v[k] for k in indices]
            if p[0]==q[0]==high[0][0]:
                require(len(blocks)==2 and p[0]==blocks[1][0][0],'Unpaired gable end')
                continue
            require(p[2]==q[2]==0 and all(t[2]>0 for t in high),'Blocked roof outlet')
    fire=[q for q in d['bays'] if q['opening']=='fire']
    require(fire==[q for q in d['bays'] if q['canopy']=='hood']
            and len(fire)==sum(f['type']=='flue' for f in roof['fixtures'])<=1,'Missing hearth or flue')
    require(roof['structure']==d['recipe']['roof'] and (not fire or
            (roof['structure']=='vented' and d['recipe']['floors']==1)), 'Wrong exhaust zone')
    kinds=[f['type'] for f in roof['fixtures']]
    expected={'stepped':['loft']+['skylight']*(len(kinds)-1),'pavilion':['lantern'],
              'vented':(['flue'] if fire else [])+['louvers'],'garden':['glasshouse','skylight']}
    require(kinds==expected[roof['structure']],'Missing or unsupported roof fitting')
    occupied=[]
    for f in roof['fixtures']:
        require(0<=f['block']<len(blocks),'Unknown host surface')
        v=blocks[f['block']];kind=f['type'];rad=f['radius']
        require(rad>9,'Insufficient bearing width')
        require(('rim' in f)==(kind in ('skylight','louvers','flue')),'Incorrect joint type')
        if 'rim' in f:
            rim=f['rim']
            if kind=='flue':
                a,z,right,c,g,left=rim
                require(a[0]-left[0]==6 and right[0]-z[0]==10 and left[1]==right[1]==a[1]+18
                        and c[0]==right[0] and g[0]==left[0] and c[1]==g[1]
                        and a[1]==z[1] and c[1]-a[1]==46 and c[0]-g[0]==2*rad,
                        'Invalid penetration width or shoulders')
            else:
                a,z,c,g=rim
                require(a[1]==z[1]<c[1]==g[1] and a[0]==g[0]<z[0]==c[0]
                        and z[0]-a[0]==2*rad,'Invalid roof cut')
            points=rim
        else:
            left,right=f['valleys'];points=left+right
            for j,(top,mid,end) in enumerate((left,right)):
                lip=f['lip'][j];spine=f['spine']
                require(top[2]>mid[2]>end[2] and top[1]>mid[1]>end[1]
                        and lip[:2]==end[:2] and lip[2]==mid[2] and mid[0]==end[0]
                        and spine[0]==top[0] and spine[2]==top[2] and spine[1]<top[1]
                        and abs(end[0]-dx)>62,'Broken dormer bearing or valley outlet')
            lo,hi=left[-1][0],right[-1][0]
            require(hi-lo==2*rad and left[0]==right[0] and left[0][0]==lo+rad
                    and (spine[1]>left[2][1] if kind=='lantern' else spine[1]==left[2][1])
                    and left[1][1:]==right[1][1:]
                    and left[2][1:]==right[2][1:] and f['lip'][0][1:]==f['lip'][1][1:]
                    and posts[0]<=lo<hi<=posts[-1], 'Unsupported dormer span')
        for x,y,h in points:
            u,w=limits(v,y)
            require(0<y<half and u+2<x<w-2 and isclose(h,on_pitch(v,x,y)[2],abs_tol=1e-6),
                    'Mount outside pitch or crossing a hip or ridge')
        lo=min(t[0] for t in points);hi=max(t[0] for t in points)
        require(all(hi+3<a or lo>b0+3 for a,b0 in occupied),'Overlapping roof fixtures')
        occupied.append((lo,hi))
        center=(lo+hi)/2
        depth=(a[1]+c[1])/2 if 'rim' in f else left[-1][1]
        require(f['at']==project(s,on_pitch(v,center,depth)),'Detached roof socket')
        if kind=='flue':
            q=fire[0];axis=f['axis'];x=q['socket'][0];y=(a[1]+c[1])/2
            peak=max(block[4][2] for block in blocks)
            require(len(axis)==6 and all(pt[:2]==[x,y] for pt in axis)
                    and [pt[2] for pt in axis[:4]]==[e-b,e-q['sill'],e-q['socket'][1]+16,0]
                    and axis[4]==on_pitch(v,x,y) and peak+18<=axis[5][2]<=peak+45
                    and all(j[2]<k[2] for j,k in zip(axis,axis[1:])),'Discontinuous chimney axis')
            require(lo==x-rad and hi==x+rad and v[4][2]==peak
                    and .50*half<y<.83*half and a[1]>12 and c[1]<half-12
                    and 16<=rad<=q['radius']-8 and all(abs(u-x)>rad+12 for u in posts)
                    and f['at']==project(s,axis[4]),'Flue misses its bearing or penetration')
