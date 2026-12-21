"""Bounded data-only architecture and display recipes. No external assets."""
import re
from PIL import Image, ImageDraw, ImageChops

from .colors import RAMPS


def check_world(spec):
    from .design import COVERINGS, FORMS
    if isinstance(spec,dict) and 'form' in spec:
        spec=dict(spec)
        if spec.pop('form') not in FORMS:raise ValueError('Unknown form')
    if isinstance(spec,dict) and 'covering' in spec:
        spec=dict(spec)
        if spec.pop('covering') not in COVERINGS:raise ValueError('Invalid covering')
    options={'roof':('vault','spire','swept','terrace','module'),
             'wall':('posts','earth','panels'),'door':('lattice','arch','lock'),
             'windows':('lattice','arch','glass'),'ornament':('pearls','leaves','fins','none')}
    colors=('cover','body','base','trim')
    if (not isinstance(spec,dict) or set(spec)!=set(options)|set(colors)|{'name','height'}
            or not isinstance(spec['name'],str) or not re.fullmatch('[a-z][a-z0-9-]{0,39}',spec['name'])
            or type(spec['height'])!=int or not 100<=spec['height']<=300
            or any(spec[k] not in values for k,values in options.items())
            or any(not isinstance(spec[k],str) or spec[k] not in RAMPS for k in colors)):
        raise ValueError('Invalid architectural world, height, finish or option')


def display(bay,p=None):
    """Pixel primitives sit on the sill or street. Every part touches prior support."""
    if ((p is None and set(bay)!={'opening','canopy','front','art'}) or
            bay['front']!='clear' or bay['canopy'] not in ('lintel','shade')):
        raise ValueError('Display needs a lintel or shade, clear front and art')
    art=bay['art']
    if not isinstance(art,dict) or not art or not set(art)<={'sill','street'}:
        raise ValueError('Choose sill or street display anchors')
    if p is not None:
        x,h=bay['socket'];r=bay['radius'];s=bay['sill']
        a=x-r+5;z=x+r-5;t=h+43
        p.block(a,t,z,s-1,'tile',48,2)
        for u in range(a+3,z-2):
            light=round(98-56*((u-x)/r)**2)
            p.line([(u,t+4),(u,s-5)],'tile',light)
        for u in (a+5,z-5):
            p.block(u-3,t,u+3,s,'brass',132,1)
            for v in range(t+12,s-6,17):p.oval(u,v,2,2,'honey',197)
        p.block(a,t-3,z,t+3,'brass',116,1)
        p.block(x-23,t+3,x+23,t+6,'honey',218,1)
        p.patch([(a,s),(a+9,s-9),(z-9,s-9),(z,s)],'oak',128,2)
        p.oval(x,s-2,30,2,'oak',43)
    for anchor,parts in art.items():
        if not isinstance(parts,list) or not 1<=len(parts)<=48:
            raise ValueError('Use 1 to 48 shapes per anchor')
        height=80 if anchor=='sill' else 48
        mask=Image.new('L',(65,height+1))
        for index,part in enumerate(parts):
            if not isinstance(part,list) or len(part)!=6:raise ValueError('Expected shape,x,y,width,height,color')
            kind,x,y,w,h,k=part
            if (kind not in ('box','oval','peak','diamond') or not isinstance(k,str) or k not in RAMPS
                    or any(type(i)!=int for i in (x,y,w,h)) or not (-32<=x<x+w<=32 and 0<=y<y+h<=height)
                    or w<2 or h<2):
                raise ValueError('Shape outside display or invalid material')
            a=x+32;z=a+w;t=height-y-h;b=height-y
            shape=Image.new('L',mask.size)
            g=ImageDraw.Draw(shape)
            pts=[(a,b),((a+z)//2,t),(z,b)] if kind=='peak' else [
                (a,(t+b)//2),((a+z)//2,t),(z,(t+b)//2),((a+z)//2,b)]
            if kind=='box':g.rectangle((a,t,z,b),255)
            elif kind=='oval':g.ellipse((a,t,z,b),255)
            else:g.polygon(pts,255)
            if y and not ImageChops.multiply(shape,mask).getbbox():
                raise ValueError('Floating display shape')
            if part in parts[:index]:raise ValueError('Repeated display shape')
            mask=ImageChops.lighter(mask,shape)
            if p is not None:
                u=bay['socket'][0]-32
                v=(bay['sill'] if anchor=='sill' else bay['foot'][1])-height
                if kind=='box':p.patch([(u+a,v+t),(u+z,v+t),(u+z,v+b),(u+a,v+b)],k,160,1,34)
                elif kind=='oval':
                    p.oval(u+(a+z)/2,v+(t+b)/2,w/2,h/2,k,108)
                    if min(w,h)>=6:p.oval(u+(a+z)/2-1,v+(t+b)/2-1,w/2-2,h/2-2,k,178)
                else:p.patch([(u+i,v+j) for i,j in pts],k,157,1,34)


def crown(p,d):
    """Ribbed dome or overlapping radial leaf courses on a continuous bearing."""
    import math
    spec=d['world'];roof=d['roof'];l,e,r,_=d['facade']
    a,z=roof['eaves'];t=roof['top'];k=spec['cover'];trim=spec['trim']
    mid=(a+z)/2;radius=(z-a)/2
    spire=spec['roof']=='spire'
    rows=max(4,(e-t)//21)
    count=round((z-a)/28)
    def point(i,j):
        f=i/count*2-1;g=j/rows
        width=g**1.45 if spire else math.sqrt(g*(2-g))
        return (round(mid+f*radius*width),round(t+g*(e-t)-(1-f*f)*g*(1-g)*35))
    edge=[point(0,j/4) for j in range(rows*4+1)]
    # A deep lower curb carries the end bays and the exhaust cut.
    p.block(a,e-34,z,e,k,100,2)
    for x in range(a+6,z-4,12):
        p.line([(x,e-32),(x,e-4)],k,150,3)
    p.poly(edge+[(round(2*mid-x),y) for x,y in edge[::-1]],k,58)
    for j in range(rows-1,-1,-1):
        for i in range(count):
            x,y=point(i+.5,j+1)
            tip=(x,min(e+4,y+(10 if spire else 4)))
            corners=[point(i,j),point(i+1,j),point(i+1,j+1),tip,point(i,j+1)]
            v=round(170-53*i/count-28*j/rows)+p.r.randint(-11,11)
            p.poly(corners,k,v)
            p.line(corners[2:],k,v-63,3)
            p.line([(u,vv-2) for u,vv in corners[2:]],k,v+37,1)
            p.line([point(i,j),point(i,j+1)],k,v-43,2)
            if spire:p.line([point(i+.5,j),tip],k,v+31,2)
    for j in range(9):
        pts=[point(count*j/8,i/4) for i in range(rows*4+1)]
        p.line(pts,k,64,7)
        p.line([(x-1,y) for x,y in pts],trim,164,3)
    p.block(a-2,e-5,z+2,e+8,trim,138,2,65)
    p.oval(mid,t,11,12,trim,141)
    p.oval(mid-3,t-4,5,5,'lime',219)


def ornament(p,d):
    spec=d['world'];k=spec['trim'];e=d['shell']['plate']
    for x in d['shell']['posts']:
        if 'form' in d and spec['ornament']=='pearls':
            p.line([(x,e),(x,e+29)],k,127,3)
        if spec['ornament']=='pearls':
            for j in range(3):
                y=e+9+j*10
                p.oval(x,y,8-j,7-j,k,135)
                p.oval(x-2,y-2,3,3,'lime',229)
        elif spec['ornament']=='leaves':
            from .relief import leaf
            for s in (-1,1):leaf(p,x+8*s,e+11,13,s*.6,160)
        elif spec['ornament']=='fins':
            for i in range(3):p.block(x-10+i*2,e+6+i*7,x+10-i*2,e+12+i*7,k,157-i*19,1)
