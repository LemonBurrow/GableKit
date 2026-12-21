"""Native material and light buffers. Shape coverage stays binary at export."""
from functools import lru_cache
import math
from PIL import Image, ImageChops, ImageDraw, ImageFilter


from .colors import RAMPS


def bounds(points):
    x,y = zip(*points)
    return min(x),min(y),max(x),max(y)


def xy(points):
    return [(round(x),round(y)) for x,y in points]


@lru_cache(maxsize=128)
def shingle(width, rise):
    """A convex lip hanging over a recessed head. Lower corners lift away."""
    tile = Image.new('L',(width,rise+9))
    for x in range(width):
        u = (2*x+1)/width-1
        end = rise+7-round(5*abs(u)**5+abs(u)**2)
        crown = 16*(1-u*u)-13*u-43*abs(u)**8
        for y in range(end+1):
            v = end-y
            value = 137+crown-76*math.exp(-max(0,y-5)/5) + .45*y
            if v < 7:
                value += (-93,-54,-25,33,24,13,7)[v]
            tile.putpixel((x,y),max(10,round(value)))
    return tile


class Relief:
    """Split pigment from local illumination so occlusion cannot change a material."""
    def __init__(self,size,random,weathered=False):
        self.weathered = weathered
        self.covering = None
        self.mat = Image.new('L',size)
        self.light = Image.new('L',size)
        self.m = ImageDraw.Draw(self.mat)
        self.d = ImageDraw.Draw(self.light)
        self.ids = {}
        self.r = random

    def ink(self,key):
        return self.ids.setdefault(key,len(self.ids)+1)

    def line(self,pts,key,value,width=1):
        path = xy(pts)
        self.m.line(path,self.ink(key),width)
        self.d.line(path,value,width)

    def oval(self,x,y,rx,ry,key,value):
        b = tuple(map(round,(x-rx,y-ry,x+rx,y+ry)))
        self.m.ellipse(b,self.ink(key))
        self.d.ellipse(b,value)

    def poly(self,pts,key,value):
        pts = xy(pts)
        self.m.polygon(pts,self.ink(key))
        self.d.polygon(pts,value)

    def shadow(self,pts,amount=70,soft=3,dx=3,dy=5):
        """Cast onto existing surfaces only, in local pixel coordinates."""
        pts = xy(pts)
        l,t,r,b = bounds(pts)
        p = soft*3+1
        mask = Image.new('L',(r-l+1+2*p,b-t+1+2*p))
        ImageDraw.Draw(mask).polygon([(x-l+p,y-t+p) for x,y in pts],amount)
        self.dim(mask.filter(ImageFilter.GaussianBlur(soft)),l-p+dx,t-p+dy)

    def dim(self,mask,x,y):
        crop = self.light.crop((x,y,x+mask.width,y+mask.height))
        self.light.paste(ImageChops.subtract(crop,mask),(x,y))

    def patch(self,pts,key,light,bevel=2,shadow=0):
        """Bevel an arbitrary outline with opposing slopes under upper-left light."""
        pts = xy(pts)
        if shadow:
            self.shadow(pts,shadow,bevel,bevel,bevel+1)
        l,t,r,b = bounds(pts)
        p = bevel*2+1
        mask = Image.new('L',(r-l+1+2*p,b-t+1+2*p))
        ImageDraw.Draw(mask).polygon([(x-l+p,y-t+p) for x,y in pts],255)
        face = Image.new('L',mask.size,light)
        if bevel:
            h = mask.filter(ImageFilter.GaussianBlur(bevel*.68))
            a = ImageChops.offset(h,-bevel,-bevel)
            z = ImageChops.offset(h,bevel,bevel)
            slope = ImageChops.subtract(a,z,3.0,128)
            face = ImageChops.add(face,slope,1,-128)
            face = ImageChops.subtract(face,ImageChops.invert(h),1)
        self.mat.paste(self.ink(key),(l-p,t-p),mask)
        self.light.paste(face,(l-p,t-p),mask)

    def block(self,l,t,r,b,key,v,bevel=2,shadow=0):
        c = min(3,bevel,(r-l)//3,(b-t)//3)
        self.patch([(l+c,t),(r-c,t),(r,t+c),(r,b-c),(r-c,b),(l+c,b),(l,b-c),(l,t+c)],
                   key,v,bevel,shadow)

    def beam(self,a,b,width,v=125,key='oak',shadow=55):
        x,y = a
        dx,dy = b[0]-x,b[1]-y
        length = math.hypot(dx,dy)
        if not length:
            return
        nx,ny = -dy/length,dx/length
        def at(u,k):
            return x+dx*u+nx*k,y+dy*u+ny*k
        h = width/2
        self.patch([at(0,-h),at(1,-h),at(1,h),at(0,h)],key,v,min(3,width//3),shadow)
        if width>=7:
            for k in range(int(2-width/2),int(width/2)-1,2):
                phase = self.r.uniform(0,6)
                run = max(3,int(length/9))
                self.line([at(i/run,k+.65*math.sin(i*.8+phase)) for i in range(1,run)],
                          key,v+self.r.randint(-25,21))
            k = (h-2)*(-1 if nx+ny>0 else 1)
            self.line([at(.03,k),at(.96,k)],key,v+49)

    def tiles(self,pts,key,origin,across,down,w=26,h=23,tone=0,*,recede=False):
        """Project courses in the face basis, optionally foreshortened at the ridge."""
        pts = xy(pts)
        l,t,r,b = bounds(pts)
        ax,ay = across
        bx,by = down
        det = ax*by-ay*bx
        def uv(x,y):
            x,y = x-origin[0],y-origin[1]
            return (by*x-bx*y)/det,(ax*y-ay*x)/det
        coords = [uv(x,y) for x in (l,r) for y in (t,b)]
        if recede:
            # Project in local roof space. The ridge courses are shorter and
            # narrower. Use the same homography to bound the source texture.
            left,near,right,far = bounds(coords)
            mid = (left+right)/2
            slope = .29/max(1,far-near)
            def project(a,c):
                depth = .81+slope*(c-near)
                return (a-mid)/depth,(c-near)/depth
            coords = [project(a,c) for a,c in coords]
        u,v,end,base = bounds(coords)
        u = math.floor(u/w)*w-w
        v = math.floor(v/h)*h-h
        art = Image.new('L',(math.ceil(end-u)+w+1,math.ceil(base-v)+h+1),35)
        if self.covering and self.covering!='tiles':
            from .coverings import texture
            texture(art,self.r,self.covering,w,tone)
        else:
            for j in reversed(range(0,art.height,h)):
                i = -w + self.r.randint(-3,3)
                if self.weathered:
                    i -= (j//h%2)*(w//2)
                while i<art.width:
                    span = w+self.r.randint(-3,3)
                    tile = shingle(span,h+self.r.choice((-1,0,0,0,1)))
                    value = self.r.randint(-13,12)+tone+round(7*math.sin((i+2*j)/87))
                    if self.weathered:
                        value += round(13*math.sin(i/47+j/71)+9*math.sin(j/92)) + self.r.randint(-12,10)
                        tile = tile.copy()
                        brush = ImageDraw.Draw(tile)
                        for _ in range(self.r.randint(1,4)):
                            x,y = self.r.randint(4,span-6),self.r.randint(6,h-3)
                            brush.line((x,y,x+1,y+2),min(245,tile.getpixel((x,y))+self.r.randint(8,28)))
                    # Contact darkening on the lower course follows the rounded edge.
                    cut = tile.point(_NONZERO)
                    art.paste(32,(i+1,j+3),cut)
                    art.paste(ImageChops.add(tile,Image.new('L',tile.size,32),1,value-32),(i,j),cut)
                    i += span
        size = r-l+1,b-t+1
        a,c = uv(l,t)
        if recede:
            denom = .81+slope*(c-near)
            gx,gy = -ay*slope/det,ax*slope/det
            # Divide both texture coordinates by the same depth term.
            matrix = ((by/det-u*gx)/denom,(-bx/det-u*gy)/denom,(a-mid)/denom-u,
                      (-ay/det-v*gx)/denom,(ax/det-v*gy)/denom,(c-near)/denom-v,
                      gx/denom,gy/denom)
            texture = art.transform(size,Image.Transform.PERSPECTIVE,matrix)
        else:
            texture = art.transform(size,Image.Transform.AFFINE,(by/det,-bx/det,a-u,-ay/det,ax/det,c-v))
        mask = Image.new('L',size)
        ImageDraw.Draw(mask).polygon([(x-l,y-t) for x,y in pts],255)
        self.mat.paste(self.ink(key),(l,t),mask)
        self.light.paste(texture,(l,t),mask)
        if recede and across==(1,0) and down==(0,1):
            # Invert this face's texture projection at the nominal rounded
            # shingle lips. A roof penetration steps with the actual courses.
            if self.covering and self.covering!='tiles':return []
            return [t+round(.81*y/(1-slope*y)) for y in range(6,math.ceil(base),h)]

    def ridge(self,a,b,key,width=16):
        """Segmented rounded cap, oriented along the rake or ridge."""
        if self.covering and self.covering!='tiles':
            if a!=b:self.beam(a,b,width,132,key)
            return
        dx,dy = b[0]-a[0],b[1]-a[1]
        length = math.hypot(dx,dy)
        n = max(1,round(length/(width*1.45)))
        nx,ny = -dy/length,dx/length
        if nx+ny<0:
            nx,ny = -nx,-ny
        def at(i,k):
            return a[0]+i*dx/n+k*nx,a[1]+i*dy/n+k*ny
        h = width//2
        self.shadow([at(0,-h),at(n,-h),at(n,h),at(0,h)],94,3,2,5)
        if self.weathered:
            # Continuous bedding beneath the rounded sections, including
            # diagonal one-pixel steps between neighboring cap segments.
            self.poly([at(0,-h-1),at(n,-h-1),at(n,h+1),at(0,h+1)],key,65)
        self.line([a,b],key,52,width)
        for i in range(n):
            shift = self.r.randint(-9,9)
            for k in range(-h,h+1):
                u = k/h
                edge = .12*abs(u)**4
                v = 185-67*u-81*u*u+48*math.exp(-((u+.4)*6)**2)+shift
                if self.weathered:
                    v = 152-45*u-74*u*u+16*math.exp(-((u+.35)*6)**2)+shift
                    if k==-h//3:
                        self.line([at(i+.13,k-1),at(i+.35,k-1)],key,217)
                self.line([at(i+edge,k),at(i+1-edge,k)],key,round(v),2)
                if self.weathered:
                    v = 152-45*u-74*u*u+16*math.exp(-((u+.35)*6)**2)+shift
                    if k==-h//3:
                        self.line([at(i+.13,k-1),at(i+.35,k-1)],key,217)
                self.line([at(i+edge,k),at(i+edge+.05,k)],key,round(v*.66),2)
                self.line([at(i+edge+.08,k),at(i+edge+.11,k)],key,round(v+23))
        for rad,v in ((h+1,54),(h,127),(h-2,190)):
            self.oval(*b,rad,rad,key,v)
        self.oval(b[0]-2,b[1]-3,h//2,2,key,215 if self.weathered else 244)

    def finish(self):
        w,h = self.mat.size
        light = self.light
        # Stable small pigment clusters. No filtering of outlines, alpha or final RGB.
        for sx,sy,scale in ((6,5,13),(2,2,16),(1,1,24)):
            size = (w//sx+1,h//sy+1)
            pigment = Image.frombytes('L',size,self.r.getrandbits(8*math.prod(size)).to_bytes(math.prod(size),'little'))
            light = ImageChops.add(light,pigment.resize((w,h),Image.Resampling.BILINEAR).point(
                [round(128+(i-128)/scale) for i in range(256)]),1,-128)
        out = Image.new('RGBA',(w,h))
        for key,index in self.ids.items():
            mask = self.mat.point([255 if j==index else 0 for j in range(256)])
            box = mask.getbbox()
            if box:
                level = light.crop(box)
                colors = [bytes.fromhex(RAMPS[key][j*47//255][1:]) for j in range(256)]
                out.paste(Image.merge('RGB',[level.point(list(ch)) for ch in zip(*colors)]),box,mask.crop(box))
        return out


_NONZERO = [0]+[255]*255


def leaf(p,x,y,r,a,v):
    """Fold two planes around the midrib, then catch light on the upper edge."""
    c,s = math.cos(a),math.sin(a)
    def point(u,k):
        return (x+r*(u*c-k*s),y+r*(u*s+k*c))
    for side in (-1,1):
        shade = v+(19 if (c-s)*side<0 else -22)
        pts = [point(-.95,0),point(-.73,.35*side),point(-.2,.57*side),
               point(.27,.5*side),point(.56,.34*side),point(1,.04),point(.1,-.1)]
        p.poly(pts,'foliage',shade)
        p.poly([point(-.6,0),point(-.29,.32*side),point(.14,.41*side),
                point(.65,.16*side),point(.06,0)],'foliage',shade+18)
    p.line([point(-.9,0),point(-.1,-.06),point(.65,0)],'foliage',v+37)


def arch(x,y,r,b):
    return [(x-r,b)]+[(x-round(r*math.cos(i*math.pi/24)),y+r-round(r*math.sin(i*math.pi/24)))
                      for i in range(25)]+[(x+r,b)]


def surround(p,x,y,r,b,width):
    """Separate voussoirs and keystone with a recessed inner return."""
    count = 9 if r>28 else 7
    p.patch(arch(x,y-width,r+width,b),'ashlar',74,2,46)
    for i in range(count):
        def polar(k,u):
            a = (i+k)*math.pi/count
            return (x-u*math.cos(a),y+r-u*math.sin(a))
        outer = r+width+(3 if i==count//2 else 0)
        p.patch([polar(0,r),polar(.03,outer),polar(.5,outer+1),
                 polar(.98,outer),polar(1,r),polar(.5,r-1)],
                'ashlar',p.r.randint(175,208)-i*3,min(2,width//4))
    for s in (-1,1):
        xx = x+s*(r+width//2)
        for t in range(y+r,b,27):
            p.block(xx-width//2,t,xx+width//2,min(t+26,b),'ashlar',p.r.randint(160,183)-s*12,2)
    p.patch(arch(x,y,r,b),'oak',39,2)


def reveal(p,x,t,r,b):
    """Short shadow under the lintel and a narrow, lit right-hand return."""
    p.line(arch(x,t+1,r-1,b),'oak',47,3)
    p.line([(x+r-3,t+r),(x+r-3,b-3)],'oak',162,2)
    p.line([(x-r+3,t+r),(x-r+3,b-3)],'oak',63,3)
    for i in range(4):
        u=r-3-i
        p.line(arch(x,t+3+i,u,t+r)[1:-1],'oak',57+14*i)


def glazing(p,x,t,r,b,trim=7,shop=False):
    if trim:
        surround(p,x,t,r,b,trim)
    p.patch(arch(x,t,r,b),'oak',101,2,25)
    p.patch(arch(x,t+4,r-4,b-4),'oak',35,1)
    # Nested arch gradients stop inside the frame, including the deep top reveal.
    for i in range(5,min(r-1,20)):
        u = (i-5)/(min(r-1,20)-5)
        p.poly(arch(x,t+i+1,r-i,b-i),'honey',int(80+(63 if shop else 127)*u**.55))
    if shop:
        return
    mid = t+round((b-t)*.51)
    for s in (-1,1):
        xx = x+s*(r-6)
        if r>=28:
            for j in range(6):
                u = xx-s*j*2
                p.line([(u,t+21-j*2),(xx-s*j,b-24),(u,b-8)],'lime',176+j%2*29,2)
            p.line([(xx,b-24),(xx-s*8,b-23)],'brass',154,3)
        u = x+s*r*.39
        for i in range(3):
            yy = mid+(i-1)*12+p.r.randint(-4,3)
            p.line([(u+1,yy-3),(u-2,yy+2)],'honey',p.r.randint(213,252),p.r.randint(2,5))
        if r>=28:
            p.poly([(u-6,b-17),(u-3,b-27),(u+3,b-27),(u+6,b-17)],'honey',152)
            p.line([(u,b-25),(u,b-18)],'honey',207,3)
    p.beam((x,t+4),(x,b-2),max(3,r//5),134,shadow=37)
    p.beam((x-r+4,mid),(x+r-4,mid),max(3,r//6),137,shadow=46)
    if b-t>59:
        p.beam((x-r+4,b-17),(x+r-4,b-17),4,129,shadow=25)
    if p.weathered:
        reveal(p,x,t,r,b)
        p.block(x-r-trim-1,b+1,x+r+trim+3,b+8,'ashlar',106,2,36)
    p.block(x-r-trim-2,b-2,x+r+trim+2,b+6,'ashlar',195,2,65)


def entrance(p,x,b,double):
    y = b-171
    r = 46 if double else 40
    surround(p,x,y,r,b-5,16)
    p.patch(arch(x,y+5,r-5,b-8),'oak',53,2)
    for k in range(-r+8,r-7):
        top = r-round(math.sqrt((r-7)**2-k*k))
        v = (86 if k%12==0 else 151 if k%12==1 else 122)+p.r.randrange(-7,8)
        p.line([(x+k,y+top+2),(x+k,b-10)],'oak',v)
        for j in range(3):
            yy = p.r.randint(y+top+4,b-30)
            p.line([(x+k,yy),(x+k+1,yy+12)],'oak',v+p.r.randint(-22,14))
    p.shadow(arch(x,y+3,r-5,b-11),15,4,0,0)
    for k in range(6):
        p.line(arch(x,y+6+k,r-6-k,b-11),'oak',42+10*k,2)
    if double:
        p.beam((x-r+6,y+51),(x+r-6,y+51),6,124)
        p.line([(x,y+9),(x,b-9)],'oak',27,3)
        for s in (-1,1):
            xx = x+s*11
            p.oval(xx,y+71,6,7,'brass',53)
            p.oval(xx,y+70,4,5,'brass',206)
            for j in range(32):
                a = math.tau*j/32
                p.line([(xx+8*math.cos(a),y+81+11*math.sin(a)),
                        (xx+8*math.cos(a+.22),y+81+11*math.sin(a+.22))],
                       'brass',round(157-65*math.sin(a*2)),4)
    else:
        glazing(p,x,y+10,r-10,y+83,0)
        p.oval(x+20,b-79,7,7,'brass',53)
        p.oval(x+20,b-80,5,5,'brass',168)
        p.oval(x+18,b-82,2,2,'brass',245)
    if p.weathered:
        reveal(p,x,y,r,b-9)
        p.line([(x-r+5,b-10),(x+r-5,b-10)],'oak',53,5)
    p.beam((x-r+6,b-18),(x+r-6,b-18),9,130)
    if p.weathered:
        p.poly([(x-48,b-7),(x+48,b-7),(x+59,b+17),(x-59,b+17)],'ashlar',79)
    for j in range(3):
        t = b-8+j*9
        for i in range(4):
            span = 27+j*3
            p.block(x+(i-2)*span,t,x+(i-1)*span,t+9,'ashlar',p.r.randint(162,191),2,56)


def lamp(p,x,y):
    p.shadow([(x-12,y),(x+12,y),(x+10,y+40),(x-10,y+40)],80,4,5,6)
    p.oval(x,y-6,6,7,'brass',58)
    p.oval(x-1,y-8,3,3,'brass',178)
    p.patch([(x,y-4),(x+16,y+9),(x+10,y+37),(x,y+44),(x-10,y+37),(x-16,y+9)],'brass',134,3)
    p.block(x-11,y+9,x+11,y+34,'honey',170,2)
    p.block(x-6,y+12,x+6,y+30,'honey',237,1)
    for k in (-8,8):
        p.line([(x+k,y+9),(x+k,y+33)],'brass',91,2)
    p.beam((x-13,y+9),(x+13,y+9),4,163,'brass',28)
    p.oval(x,y+42,4,5,'brass',72)


def roof_plane(p,l,r,t,e,key,tone):
    """Hipped roof with raking courses on its two foreshortened ends."""
    a,b = l+min(68,(r-l)//4),r-min(74,(r-l)//4)
    p.beam((l+5,e+4),(r-5,e+4),13,97,shadow=87)
    p.tiles([(l,t+53),(a,t),(l,e)],key,(a,t),(.04,.89),(-.66,.53),24,20,tone-22)
    p.tiles([(b,t),(r,t+53),(r,e)],key,(b,t),(0,.85),(.71,.53),25,21,tone-61)
    p.tiles([(a,t),(b,t),(r,e),(l,e)],key,(a,e-5),(1,0),(0,1),27,26,tone)
    for x,z in ((a,l+2),(b,r-2)):
        p.ridge((x,t),(z,e-4),key,14)
    p.ridge((a,t),(b,t),key,20)
