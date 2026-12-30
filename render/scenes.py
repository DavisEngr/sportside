import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from phone import *
a=sys.argv[sys.argv.index('--')+1:];q=float(a[0])
def hero():
    reset(int(1700*q),int(1700*q),int(80*q)+16)
    a=phone('home2-dark','black');rot(a,-14,26,9,(-1.55,-.5,1.8))
    b=phone('home2-light','silver');rot(b,-14,26,9,(2.35,.9,-1.9))
    rig();cam((.35,.1,34),(.35,.1,0),lens=88);go('hero')
def game():
    reset(int(900*q),int(1800*q),int(80*q)+16)
    a=phone('game','black');rot(a,-6,-13,0);rig();cam((0,0,34),(0,0,0),lens=108);go('game')
def lock():
    reset(int(1800*q),int(1350*q),int(80*q)+16)
    a=phone('lock-screen','silver');rot(a,0,0,38)
    b=phone('game-chart','black');rot(b,0,0,38,(4.35,3.4,0))
    rig(.7);area((-6,8,14),(0,0,0),5,900)
    me=bpy.data.meshes.new('g');z=-.27;me.from_pydata([(-60,-60,z),(60,-60,z),(60,60,z),(-60,60,z)],[],[(0,1,2,3)]);o=bpy.data.objects.new('g',me);bpy.context.collection.objects.link(o);o.is_shadow_catcher=True
    cam((-1.0,-17,17),(2.1,1.0,0),lens=50);go('lock')
def flat():
    for n,f in [('scores','silver'),('game-night','silver'),('replay','silver'),('on-tv','silver'),('standings','silver')]:
        reset(int(720*q),int(1480*q),int(48*q)+16);phone(n,f);rig();cam((0,0,30),(0,0,0),ortho=10.05);go('flat-'+n)
def light():
    reset(int(1100*q),int(1700*q),int(80*q)+16)
    a=phone('home2-light','silver');rot(a,-9,-24,-6);rig();cam((0,0,34),(0,0,0),lens=98);go('light')
for n in a[1:]:globals()[n]()
