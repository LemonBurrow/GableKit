"""Continuous coverings for pitched, curved and flat roof faces."""
import math
from PIL import ImageDraw


def texture(art,rng,kind,span,tone):
    """Draw in the local plane before clipping and perspective projection."""
    g=ImageDraw.Draw(art);w,h=art.size
    x=0
    while x<w:
        width=rng.randint(span-4,span+6)
        if kind in ('leaves','shell'):width*=3
        v=128+tone+rng.randint(-17,17)
        g.rectangle((x,0,x+width,h),v)
        if kind=='planks':
            for j in range(3,width-1,3):
                phase=rng.random()*6
                g.line([(x+j+round(math.sin(y/35+phase)),y) for y in range(-4,h+10,8)],
                       v+rng.randint(-21,17))
            for y in range(rng.randint(18,99),h,137):
                u=x+width//2
                g.ellipse((u-4,y-9,u+4,y+9),outline=v-30)
                g.ellipse((u-2,y-6,u+2,y+6),v-46)
            for y in range(19,h,87):
                g.ellipse((x+4,y,x+7,y+3),45)
                g.point((x+5,y),207)
        elif kind=='thatch':
            for j in range(1,width,2):
                g.line((x+j,0,x+j+rng.randint(-2,2),h),v+rng.randint(-38,37))
        else:
            for j in range(width):
                g.line((x+j,0,x+j,h),v+round(37*math.sin(j*math.pi/width)))
            if kind=='leaves':
                u=x+width//2
                for y in range(0,h+20,17):
                    for z in (x,x+width):g.line((u,y-20,z,y),v-25,2)
                g.line((u,0,u,h),v+63,3)
        g.line((x,0,x,h),max(20,v-72),3)
        g.line((x+2,0,x+2,h),v+52)
        x+=width
    if kind=='thatch':
        for y in range(24,h,70):
            g.line((0,y,w,y),52,9)
            g.line((0,y-2,w,y-2),159,5)
            for x in range(0,w,7):g.line((x,y-4,x+4,y+1),95,2)


def curved(p,d):
    """A swept reed roof, a fluted shell or a canopy of large folded leaves."""
    roof=d['roof'];kind=roof['covering'];key=roof['material']
    a,z=roof['eaves'];t=roof['top'];e=d['shell']['plate']
    swept='ridge' in roof
    if swept:u,v=roof['ridge']
    else:u=v=(a+z)//2
    spire=not swept and d['world']['roof']=='spire'
    mid=(a+z)/2
    def at(f,g):
        # Longitudinal ribs share the edge curve, even at the raised corners.
        if swept:
            x=(u+(v-u)*f)*(1-g)+(a+(z-a)*f)*g
            y=t+(e-t)*(1.46*g-.46*g*g)-abs(f*2-1)**5*(14+g*(roof['lift']-14))
        else:
            extent=g**1.32 if spire else math.sqrt(g*(2-g))
            x=mid+(f-.5)*(z-a)*extent
            y=t+(e-t-28)*g
        return round(x),round(y)
    def rib(f,start=0,end=1):
        return [at(f,start+(end-start)*j/30) for j in range(31)]
    def course(g):
        return [at(i/100,g) for i in range(101)]
    edge=course(1)
    if swept:
        p.poly(edge+[(z-35,e+11),(a+35,e+11)],'oak',45)
        for i in range(1,40):
            x,y=at(i/40,1)
            p.line([(x,y),(max(a+39,min(z-39,x)),e+7)],'lacquer',83,6)
    else:
        # A continuous rolled curb leaves a seat for the exhaust at either end.
        p.block(a,e-35,z,e,key,98,3)
        for x in range(a+6,z-4,11):p.line([(x,e-32),(x,e-4)],key,151,2)
    p.shadow(edge+[(x,y+20) for x,y in edge[::-1]],72,3)
    p.poly(course(0)+rib(1)+edge[::-1]+rib(0)[::-1],key,67)
    count=max(7,round((z-a)/{'shell':68,'leaves':84,'thatch':34,'planks':25}[kind]))
    if kind=='thatch':
        # Pack the ends together under the lashings before laying individual reeds.
        hem=[at(j/500,1) for j in range(501)]
        p.poly(hem+[(x,y+15) for x,y in hem[::-1]],key,72)
    for i in range(count):
        f=i/count;w=1/count;center=f+w/2
        val=round(148-44*f)+p.r.randint(-10,10)
        left=rib(f);right=rib(f+w)
        if kind=='leaves':
            # Each blade has a central fold, branching veins and its own pointed drip tip.
            x,y=at(center,1);tip=(x,y+p.r.randint(12,23))
            spine=rib(center)+[tip]
            p.patch(left+[tip]+spine[::-1],key,val+18,2)
            p.patch(spine+right[::-1],key,val-12,2)
            for j in range(4,30,3):
                for side in (left,right):
                    p.line([spine[j-3],side[j]],key,val-43,3)
                    p.line([spine[j-3],side[j]],key,val+25,1)
            p.line(spine,key,val+49,3)
            p.line(left+[tip]+[right[-1]],key,59,2)
        elif kind=='shell':
            for j in range(48):
                k=j/48
                light=round(val+44*math.sin(math.pi*k)-23*k)
                p.line(rib(f+w*k),key,light,4)
            p.line(left,key,54,9)
            p.line(left,key,172,6)
            p.line([(x-1,y) for x,y in left],'lime',219,2)
            x,y=at(center,1)
            p.oval(x,y,round((z-a)/count/2),10,key,val)
            p.line([left[-1],(x,y+9),right[-1]],key,184,3)
            for x,y in left[4::4]:
                p.oval(x,y,4,4,'lime',153)
                p.oval(x-1,y-1,2,2,'lime',235)
        else:
            p.poly(left+right[::-1],key,val)
            step=2 if kind=='thatch' else 4
            for j in range(1,round(w*(z-a)),step):
                g=f+j/(z-a)
                path=rib(g)
                if kind=='thatch':
                    x,y=path[-1];path.append((x,y+p.r.randint(7,14)))
                p.line(path,key,val+p.r.randint(-36,33),step if kind=='thatch' else 1)
            p.line(left,key,58,3)
            p.line([(x+2,y) for x,y in left],key,188)
    if kind=='thatch':
        # A continuous reed mat bears the loose straw ends and the edge lashings.
        p.poly(edge+[(x,y+5) for x,y in edge[::-1]],key,103)
        for g in (.18,.54,.88):
            path=course(g)
            p.line(path,'oak',52,10)
            p.line([(x,y-2) for x,y in path],'brass',149,6)
            for x,y in path[::2]:p.line([(x-2,y-5),(x+2,y+2)],'oak',90,2)
            for j in range(count):
                x,y=at(j/count,g)
                p.block(x-3,y-7,x+3,y+5,'oak',141,1)
    if swept:
        for f,side in ((0,-1),(1,1)):
            path=rib(f)
            p.poly([(x+side*8,y) for x,y in path]+[(x-side*9,y) for x,y in path[::-1]],key,65)
            for x,y in path:p.oval(x,y,8,6,key,65)
        path=course(0)
        p.line(path,key,58,22)
        p.line([(x,y-5) for x,y in path],key,152,13)
        for x,y in path[::4]:p.line([(x-3,y-10),(x+2,y+7)],'oak',79,4)
        for f in (0,1):
            p.line(rib(f),key,69,10)
            p.line(rib(f),key,167,4)
    else:
        trim=d['world']['trim']
        p.block(a-2,e-6,z+2,e+8,trim,138,2,65)
        p.oval(mid,t,11,12,trim,141)
        p.oval(mid-3,t-4,5,5,'lime',219)
