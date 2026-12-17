"""Station Seven. Procedural geometry, a planar reflection and real-time materials."""
import math
from math import pi, sin, cos
from pathlib import Path
import numpy as np
import pygame
import moderngl as gl

HERE=Path(__file__).parent
# World coordinates use X along the map, Y up, Z down the rows.
S=5.0
H=4.05
wall=(.32,.40,.43)
edge=(.19,.25,.29)
ink=(.042,.065,.087)
lightmetal=(.54,.59,.56)
brass=(.95,.265,.025)
copper=(.32,.145,.045)
white=(.87,.91,.89)
blue=(.32,1.8,2.65)
warm=(5.4,1.45,.18)
lamp=(5.4,6.6,6.7)

def unit(v):
    v=np.asarray(v,dtype='f')
    return v/np.linalg.norm(v)

def noise_texture(ctx):
    """Build a tileable material lookup with both coarse and fine surface detail."""
    rng=np.random.default_rng(411)
    n=1024
    def layer(size):
        a=rng.standard_normal((size,size),dtype='f')
        if size==n:return a
        t=np.arange(n,dtype='f')*(size/n)
        k=t.astype('i')
        u=(k+1)%size
        t=t-k.astype('f')
        t=t*t*(3-2*t)
        b=a[:,k]*(1-t)+a[:,u]*t
        return b[k]*(1-t[:,None])+b[u]*t[:,None]
    a=[layer(2**i) for i in range(2,11)]
    c0=sum(t*w for t,w in zip(a,(.6,.6,.54,.42,.3,.22,.21,.23,.22)))
    c1=a[-1]*.54+a[-2]*.75+a[-3]*.27+a[-5]*.3
    c2=sum(layer(j)*v for j,v in [(8,.8),(16,.53),(32,.43),(64,.34),(128,.26),(256,.17),(512,.14),(1024,.08)])
    tex=np.clip(np.stack([c0,c1,c2],axis=2)*46+128,0,255).astype('u1')
    im=ctx.texture((n,n),3,tex.tobytes());im.build_mipmaps()
    im.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    return im

def signage(ctx):
    pygame.font.init()
    atlas=pygame.Surface((2048,2048),pygame.SRCALPHA)
    for i,mark in enumerate(['07','EAST  /  07','TRANSIT','01','EXIT','03','02','05','MAINTENANCE','NORTH','04','06','LEVEL','B  12','SECTOR','KEEP CLEAR']):
        f=pygame.font.Font(None,385)
        txt=f.render(mark,True,'white')
        rect=txt.get_bounding_rect()
        atlas.blit(pygame.transform.smoothscale(txt.subsurface(rect),(990,225)),((i%2)*1024+15,(i//2)*256+15))
    im=ctx.texture(atlas.get_size(),4,pygame.image.tobytes(atlas,'RGBA'))
    im.build_mipmaps()
    return im

class Geometry:
    def __init__(self):self.mesh=[]
    def quad(self,a,b,c,d,normal,color,kind=0,uv=None):
        if uv is None:uv=((0,0),(1,0),(1,1),(0,1))
        verts=[(*v,*normal,*color,kind,*st) for v,st in zip((a,b,c,d),uv)]
        self.mesh.extend([verts[0],verts[1],verts[2],verts[0],verts[2],verts[3]])
    def box(self,pos,size,mat,kind=0):
        x,y,z=pos
        a,b,c=(v*.5 for v in size)
        p=x-a;q=x+a;r=y-b;s=y+b;t=z-c;u=z+c
        self.quad((p,r,t),(q,r,t),(q,s,t),(p,s,t),(0,0,-1),mat,kind)
        self.quad((q,r,u),(p,r,u),(p,s,u),(q,s,u),(0,0,1),mat,kind)
        self.quad((p,r,u),(p,r,t),(p,s,t),(p,s,u),(-1,0,0),mat,kind)
        self.quad((q,r,t),(q,r,u),(q,s,u),(q,s,t),(1,0,0),mat,kind)
        self.quad((p,s,t),(q,s,t),(q,s,u),(p,s,u),(0,1,0),mat,kind)
        if r>.001:self.quad((p,r,u),(q,r,u),(q,r,t),(p,r,t),(0,-1,0),mat,kind)
    def tube(self,a,b,r,color,sides=8):
        a,b=np.array(a),np.array(b)
        along=unit(b-a)
        u=unit(np.cross(along,[0,1,0] if abs(along[1])<.9 else [0,0,1]))
        v=np.cross(along,u)
        ring=[(u*cos(2*pi*i/sides)+v*sin(2*pi*i/sides)) for i in range(sides)]
        for j in range(sides):
            n1,n2=ring[j-1],ring[j]
            self.quad(a+n1*r,b+n1*r,b+n2*r,a+n2*r,unit(n1+n2),color,2)
    def build(self,grid):
        rng=np.random.default_rng(842)
        for j,line in enumerate(grid):
            for i,ch in enumerate(line):
                if ch=='#':
                    # The outside of the structure is only drawn in the cutaway view.
                    self.box(((i+.5)*S,1.,(j+.5)*S),(4.97,2.50,4.97),edge,6)
                    continue
                x,z=(i+.5)*S,(j+.5)*S
                self.quad((x-2.5,0,z-2.5),(x+2.5,0,z-2.5),(x+2.5,0,z+2.5),(x-2.5,0,z+2.5),(0,1,0),(.165,.23,.255),1)
                self.box((x,H+.05,z),(5,.1,5),ink)
                # The roof follows the long axis of a passage.
                flip=grid[j][i-1]=='#' and grid[j][i+1]=='#'
                def top(u,v,y,w,h,d,m,k=0):
                    if flip:self.box((x+v,y,z+u),(d,h,w),m,k)
                    else:self.box((x+u,y,z+v),(w,h,d),m,k)
                for side in (-1,1):
                    top(0,side*1.77,3.98,5,.22,1.3,edge)
                    top(0,side*.54,3.87,5,.32,.12,ink)
                    top(0,side*.84,3.97,5,.13,.31,wall)
                    top(0,side*1.33,3.79,4.99,.18,.16,lightmetal)
                    for k in range(3):
                        v=side*(1.60+.255*k)
                        h=3.63-.052*k
                        def loc(t):return (x+v,h,z+t) if flip else (x+t,h,z+v)
                        self.tube(loc(-2.5),loc(2.5),.09+.018*k,(edge,copper,lightmetal)[k],8)
                    for u in [-2.30,0,2.30]:
                        top(u,side*1.83,3.43,.10,.08,1.31,ink)
                        top(u,side*1.24,3.698,.10,.57,.10,ink)
                for u in np.linspace(-2.42,2.42,16):top(u,0,3.935,.075,.09,1.08,edge)
                top(0,0,3.77,2.12,.21,.96,ink)
                top(0,0,3.641,1.86,.075,.63,lightmetal)
                for v in (-.17,.17):
                    top(0,v,3.594,1.76,.033,.115,lamp if (i+j)%3!=0 else (3.,4.7,6.),3)
                for dx,dz in ((1,0),(0,1),(-1,0),(0,-1)):
                    cx,cz=x+dx*2.5,z+dz*2.5
                    hit=grid[j+dz][i+dx]=='#'
                    # u runs left to right when looking at the wall. v points toward the viewer.
                    def xyz(u,y,v):return cx-dz*u-dx*v,y,cz+dx*u-dz*v
                    def B(u,y,v,w,h,d,c,k=0):
                        self.box(xyz(u,y,v),(d,h,w) if dx else (w,h,d),c,k)
                    def decal(num,u,y,v,w,h,color=white):
                        self.quad(xyz(u-w/2,y+h/2,v),xyz(u+w/2,y+h/2,v),xyz(u+w/2,y-h/2,v),xyz(u-w/2,y-h/2,v),(-dx,0,-dz),color,10+num)
                    if hit:
                        B(0,2,-.12,5,4.1,.24,ink)
                        num=(i*3+j+dz+dx)%7
                        for q in range(5):
                            u=q-2
                            lum=rng.uniform(.88,1.08)
                            B(u,1.91,.013,.992,3.44,.034,tuple(v*lum for v in wall),4)
                            B(u,.72,.034,.993,.17,.009,brass,5)
                            B(u,.585,.035,.998,.024,.01,white,5)
                        B(0,.255,.086,5,.49,.18,ink)
                        B(0,.33,.182,5,.095,.025,edge,2)
                        B(0,.055,.17,5,.10,.22,lightmetal,2)
                        B(0,3.45,.17,5,.37,.45,ink)
                        B(0,3.32,.24,5,.06,.36,edge)
                        for side in (-1,1):
                            u=side*1.93
                            B(u,1.9,.13,.27,3.11,.25,edge)
                            B(u,1.9,.26,.139,2.96,.04,ink)
                            B(u,1.85,.29,.049,1.36,.018,warm if i%2 else blue,3)
                            for y in (.63,3.06):
                                B(u,y,.225,.31,.16,.15,brass,5)
                            B(side*1.41,1.78,.075,.46,1.77,.079,edge)
                            B(side*1.41,1.78,.12,.366,1.66,.018,ink)
                            for v in range(11):
                                B(side*1.41,1.1+v*.132,.144,.35,.052,.045,wall,2)
                        end=dx==1 and j==1 and i in (2,5)
                        victory=ch=='E' and dz==1
                        is_hatch=end or victory or (i+j*3+dx*2+dz)%4==0
                        B(0,1.93,.071,2.18,2.73,.14,ink)
                        if is_hatch:
                            B(0,1.92,.154,2.035,2.55,.064,edge)
                            accent=brass if end else (.022,.142,.123) if victory else (.085,.165,.196)
                            B(0,1.92,.197,1.84,2.36,.052,accent,5)
                            B(0,1.065,.228,1.846,.056,.008,ink)
                            B(0,1.011,.228,1.847,.015,.008,ink)
                            B(0,2.872,.23,1.85,.032,.011,ink)
                            if victory:
                                decal(4,0,2.05,.239,1.41,.45,(.49,2.95,1.81))
                                for u in [-.91,.91]: B(u,1.92,.242,.036,2.32,.018,(.2,3.2,1.77),3)
                            elif end:
                                decal(14,0,2.584,.238,.91,.139)
                                decal(11 if i==2 else 0,0,1.974,.24,1.057,.836)
                                decal(15,0,1.31,.24,.84,.088)
                                if i==2:
                                    for yy in (1.147,2.718):
                                        for jx in range(10):
                                            u=-.846+.178*jx
                                            self.quad(xyz(u-.054,yy-.051,.24),xyz(u+.044,yy-.051,.24),xyz(u+.098,yy+.051,.24),xyz(u,yy+.051,.24),(-dx,0,-dz),ink,5)
                            else:
                                B(0,1.92,.227,.028,2.32,.018,ink)
                                decal(8,0,2.54,.244,1.36,.16)
                                for s in (-1,1):
                                    B(.21*s,1.525,.257,.068,.47,.09,lightmetal,2)
                                    B(.21*s,1.52,.302,.038,.29,.031,ink)
                                    B(.21*s,1.917,.275,.051,.041,.037,warm,3)
                            for u in (-.805,.805):
                                for y in (.855,1.2,2.73,2.984):B(u,y,.243,.047,.048,.045,lightmetal,2)
                        elif (num+dx)%2==0:
                            for q in range(7):
                                u=(q-3)*.286
                                r=.091 if q%3 else .129
                                self.tube(xyz(u,.66,.274),xyz(u,3.22,.274),r,[edge,copper,lightmetal,brass,ink,lightmetal,edge][q],12)
                                for y in [.79,1.96,2.84]:
                                    self.tube(xyz(u,y,.274),xyz(u,y+.076,.274),r+.024,ink,12)
                            for y in [1.01,2.65]:
                                B(0,y,.45,2.18,.088,.08,edge,2)
                        else:
                            for u in [-.68,0,.68]:
                                B(u,1.87,.15,.652,2.29,.155,edge)
                                B(u,1.929,.24,.594,1.916,.065,ink)
                                for v in range(13):
                                    B(u,1.15+v*.132,.292,.59,.047,.077,edge,2)
                                for q in range(3):
                                    B(u-.16+q*.08,.912,.24,.047,.023,.04,(warm if q==1 else ink),3)
                            B(0,.71,.24,2.08,.063,.20,brass,5)
                        B(0,3.13,.296,1.64,.13,.22,ink)
                        B(0,3.08,.41,1.54,.041,.046,(5.1,3.38,1.46) if end else blue,3)
                        B(0,.191,.317,1.45,.049,.015,warm if end else blue,3)
                        for u in [-2.18,2.18]:
                            self.tube(xyz(u,.35,.15),xyz(u,3.37,.15),.067,copper)
                    elif dx>0 or dz>0:
                        # Chamfered steel doorway between two walkable tiles.
                        B(0,3.51,0,4.96,.33,.40,edge)
                        B(0,3.337,0,4.31,.075,.26,ink)
                        B(0,.01,0,5,.019,.17,edge,2)
                        for side in (-1,1):
                            u=2.245*side
                            B(u,1.67,0,.395,3.4,.384,edge)
                            B(u,1.65,0,.205,3.29,.49,ink)
                            B(u,.45,0,.47,.9,.51,ink)
                            B(u,.935,0,.435,.109,.51,brass,5)
                            for v in (-1,1):
                                B(u,1.918,v*.254,.075,1.52,.04,blue if (i+j)%3 else (.055,.088,.11),3)
                                B(side*1.54,3.475,v*.222,.51,.055,.02,warm,3)
                                self.tube(xyz(2.158*side,2.671,v*.16),xyz(1.43*side,3.435,v*.16),.15,edge,6)
                        for u in [-1.47,1.47]:B(u,.021,0,.36,.025,.077,warm,3)
        self.box((27.5,-.4,17.5),(55.6,.64,35.6),ink,7)
        self.box((27.5,-.96,17.5),(280,.29,280),ink,8)
        return np.array(self.mesh,dtype='f')

class Station:
    def __init__(self,ctx,width,height,grid):
        self.ctx=ctx
        self.size=width,height
        self.mesh=ctx.program(vertex_shader=(HERE/'surface.vert').read_text(),fragment_shader=(HERE/'surface.frag').read_text())
        self.post=ctx.program(vertex_shader="""#version 330
        out vec2 uv;
        void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0.,1.);}""",fragment_shader=(HERE/'post.frag').read_text())
        self.plane=ctx.vertex_array(self.post,[])
        self.noise=noise_texture(ctx)
        self.atlas=signage(ctx)
        self.color=ctx.texture((width,height),4,dtype='f2')
        self.surface=ctx.framebuffer([self.color],ctx.depth_renderbuffer(self.size))
        half=(width//2,height//2)
        self.refl=ctx.texture(half,4,dtype='f2')
        self.mirror=ctx.framebuffer([self.refl],ctx.depth_renderbuffer(half))
        for tex in (self.color,self.refl):
            tex.repeat_x=tex.repeat_y=False
            tex.build_mipmaps()
            tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        self.matrices={}
        self.load(grid)
    def load(self,grid):
        self.grid=grid
        key=tuple(grid)
        if key not in self.matrices:
            data=Geometry().build(grid)
            buf=self.ctx.buffer(data)
            self.matrices[key]=self.ctx.vertex_array(self.mesh,[(buf,'3f 3f 3f 1f 2f','vertex','normal','material','kind','coord')])
        self.model=self.matrices[key]
    def render(self,target,x,z,yaw,height=1.67,pitch=0.,roll=0.,fov=71.,time=0.,aim_at=(-20.,-20.),glow=1.,power=0.):
        ctx=self.ctx
        w,h=self.size
        s=1./math.tan(math.radians(fov/2.0))
        proj=np.array([[s,0,0,0],[0,s*w/h,0,0],[0,0,-1.0016,-.120096],[0,0,-1,0]],'f')
        ctx.enable(gl.DEPTH_TEST)
        self.mesh['point']=tuple(aim_at)
        self.mesh['glow']=float(glow)
        self.mesh['blemish']=0
        self.mesh['atlas']=1
        self.mesh['reflection']=2
        self.mesh['viewport']=(w,h)
        self.noise.use(0);self.atlas.use(1)
        for mirrored in [True,False]:
            side=-1 if mirrored else 1
            base=np.array([x*S,height*side,z*S],'f')
            self.mesh['eye']=tuple(base)
            self.mesh['mirror']=mirrored
            aim=unit([cos(yaw)*cos(pitch),sin(pitch)*side,sin(yaw)*cos(pitch)])
            right=unit(np.cross(aim,[0,1,0]))
            up=np.cross(right,aim)
            axes=np.array([right*cos(roll)-side*up*sin(roll),up*cos(roll)+side*right*sin(roll),-aim])
            view=np.eye(4,dtype='f'); view[:3,:3]=axes;view[:3,3]=-axes@base
            self.mesh['vp'].write(np.array((proj@view).T,dtype='f').tobytes())
            dest=self.mirror if mirrored else self.surface
            dest.use();dest.clear(.014,.04,.055,1)
            (self.noise if mirrored else self.refl).use(2)
            self.model.render()
            (self.refl if mirrored else self.color).build_mipmaps()
        ctx.disable(gl.DEPTH_TEST)
        target.use()
        self.color.use(0)
        self.post['source']=0
        self.post['time']=time
        self.post['power']=float(power)
        self.plane.render(vertices=3)
