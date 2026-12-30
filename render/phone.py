import bpy,math,sys
from mathutils import Vector
MM=460/3/25.4; U=.01
W,H,D=78.0*MM,163.4*MM,8.75*MM
S='shots/'   # folder with the app captures
OUT='renders/'
def loop(w,h,r,n=14):
    k,c=r*1.371,r*.324
    pts=[]
    def bez(p):
        for i in range(n+1):
            t=i/n;a=(1-t)**3;b=3*t*(1-t)**2;d=3*t*t*(1-t);e=t**3
            pts.append(tuple(a*p[0][j]+b*p[1][j]+d*p[2][j]+e*p[3][j] for j in(0,1)))
    X,Y=w/2,h/2
    bez([(X-k,Y),(X-c,Y),(X,Y-c),(X,Y-k)]);bez([(X,-Y+k),(X,-Y+c),(X-c,-Y),(X-k,-Y)])
    bez([(-X+k,-Y),(-X+c,-Y),(-X,-Y+c),(-X,-Y+k)]);bez([(-X,Y-k),(-X,Y-c),(-X+c,Y),(-X+k,Y)])
    return pts
def loft(name,rings,mat,cap0=True,cap1=True,uv=None):
    v,f=[],[];n=len(rings[0][0])
    for pts,z in rings: v+=[(x*U,y*U,z*U) for x,y in pts]
    for r in range(len(rings)-1):
        for i in range(n): j=(i+1)%n; f.append((r*n+i,(r+1)*n+i,(r+1)*n+j,r*n+j))
    if cap0:f.append(tuple(range(n)))
    if cap1:f.append(tuple(reversed(range((len(rings)-1)*n,len(rings)*n))))
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.validate()
    if uv:
        l=m.uv_layers.new()
        for lp in m.loops:
            c=m.vertices[lp.vertex_index].co;l.data[lp.index].uv=(c.x/U/uv[0]+.5,c.y/U/uv[1]+.5)
    o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);m.materials.append(mat)
    import bmesh
    b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(m);b.free()
    for p in m.polygons:p.use_smooth=len(p.vertices)==4
    return o
def prin(name,**k):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    for a,x in k.items():b.inputs[a.replace('_',' ')].default_value=x
    return m,b
def metal(col,rough):
    m,b=prin('metal',Base_Color=(*col,1),Metallic=1.,Roughness=rough)
    t=m.node_tree;L=t.links;N=t.nodes
    # fine bead-blast grain
    no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=900;bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.03;bu.inputs['Distance'].default_value=.002
    L.new(no.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],b.inputs['Normal'])
    return m
def phone(shot,finish='black',island=True):
    col,ro={'black':((.028,.029,.032),.34),'silver':((.80,.81,.83),.27)}[finish]
    me=metal(col,ro);objs=[]
    rad=62+(W-440)/2
    f=lambda i:loop(W-2*i,H-2*i,rad-i)
    rings=[];B=15
    for a in range(0,9):t=a/8*math.pi/2;rings.append((f(B*(1-math.sin(t))),-D/2+B*(1-math.cos(t))))
    for a in range(0,9):t=a/8*math.pi/2;rings.append((f(4.8*(1-math.cos(t))),D/2-10+8.6*math.sin(t)))
    objs.append(loft('body',rings,me))
    gl,_=prin('glass',Base_Color=(.002,.002,.0025,1),Roughness=.06,IOR=1.5)
    objs.append(loft('glass',[(f(5.1),D/2-4),(f(5.1),D/2-.9),(f(5.6),D/2-.2),(f(6.6),D/2)],gl))
    sm,b=prin('screen',Base_Color=(0,0,0,1),Roughness=.07,IOR=1.45,Specular_IOR_Level=.14,Emission_Strength=1.)
    im=sm.node_tree.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(__import__('os').path.abspath(S+shot+'.png'));im.interpolation='Cubic'
    sm.node_tree.links.new(im.outputs[0],b.inputs['Emission Color'])
    p=loop(440,956,62);objs.append(loft('screen',[(p,D/2+.02),(p,D/2+.12)],sm,uv=(440,956)))
    bl,_=prin('isl',Base_Color=(0,0,0,1),Roughness=.08)
    def pill(w,h,x,y,z0,z1,mat,ax='z',n=18):
        r=min(w,h)/2;pts=[]
        for s in range(4):
            cx=(w/2-r)*(1 if s in(0,1) else -1);cy=(h/2-r)*(1 if s in(0,3) else -1);a0=math.pi/2-s*math.pi/2
            pts+=[(x+cx+r*math.cos(a0-i/n*math.pi/2),y+cy+r*math.sin(a0-i/n*math.pi/2)) for i in range(n+1)]
        return loft('pill',[(pts,z0),(pts,z1)],mat)
    iy=478-14-36.7/2
    objs.append(pill(94.7,36.7,0,iy,D/2+.1,D/2+.2,bl))
    ln,_=prin('lens',Base_Color=(.012,.02,.07,1),Roughness=.05);objs.append(pill(12,12,29,iy,D/2+.15,D/2+.26,ln))
    # side buttons: (side, centre y, length, thickness, proud)
    cm,_=prin('camctl',Base_Color=(.01,.01,.012,1),Roughness=.12)
    for sd,y0,ln_,th,pr,mt in[(-1,184,34,17,2.6,me),(-1,248,64,17,2.6,me),(-1,328,64,17,2.6,me),(1,282,102,17,2.6,me),(1,566,66,17,.5,cm)]:
        o=pill(ln_,th,0,0,0,pr+3,mt)
        for v in o.data.vertices:
            x,y,z=v.co;v.co=(sd*((W/2-3)*U+z),(H/2-y0-ln_/2)*U+x,y-1*U)
        bv=o.modifiers.new('b','BEVEL');bv.width=.9*U;bv.segments=3;bv.limit_method='ANGLE';objs.append(o)
    # antenna breaks: thin inlays that sit flush on the band
    an,_=prin('ant',Base_Color=((.05,.05,.055,1) if finish=='black' else (.52,.53,.55,1)),Roughness=.5)
    for sd in(-1,1):
        for y in(H/2-124,-H/2+124):
            o=loft('ant',[([(-3.2/2,-1),(3.2/2,-1),(3.2/2,1),(-3.2/2,1)],0),([(-3.2/2,-1),(3.2/2,-1),(3.2/2,1),(-3.2/2,1)],.1)],an)
            for v in o.data.vertices:x,yy,z=v.co;v.co=(sd*((W/2)*U+.0003+z*.3),y*U+x,-1.2*U+yy/U*(D/2-12)*U)
            objs.append(o)
    e=bpy.data.objects.new('phone',None);bpy.context.collection.objects.link(e)
    for o in objs:o.parent=e
    return e
def reset(w,h,samples=96):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.device='CPU'
    s.render.resolution_x,s.render.resolution_y=w,h;s.render.film_transparent=True
    s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.35,.37,.4,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.25
    return s
def area(loc,to,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.color=col;l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def cam(loc,to,lens=85,ortho=None):
    c=bpy.data.cameras.new('c');c.lens=lens
    if ortho:c.type='ORTHO';c.ortho_scale=ortho
    o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(0,0,0) if loc[0]==to[0] and loc[1]==to[1] else (Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o;return o
R=math.radians
def rot(e,x,y,z,loc=(0,0,0)):e.rotation_euler=(R(x),R(y),R(z));e.location=loc
def go(name):
    bpy.context.scene.render.filepath=__import__('os').path.abspath(OUT+name)+'.png';bpy.ops.render.render(write_still=True)
def rig(k=1):
    area((-9,2,1.5),(0,0,0),2.5,520*k,sy=14);area((9,1,.8),(0,0,0),2.5,520*k,sy=14)
    area((0,12,-1),(0,0,0),12,420*k,sy=3);area((0,-12,-1),(0,0,0),12,160*k,sy=3)
