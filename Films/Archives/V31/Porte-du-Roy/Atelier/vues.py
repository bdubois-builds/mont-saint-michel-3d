from maillage import *
from filmer import filmer
from mathutils import Quaternion
import json
A=np.array([[q[k] for k in ('x','y','z','tx','ty')]for q in json.load(open(J/'Axe.json'))])
def ici(a,h,d=0):
    k=max(0,int(a));x,y,z,u,v=A[k]+(a-k)*(A[k+1]-A[k])
    return tuple([x-v*d,y+u*d,z+h])
def vise(a,b,d=0,y=0,f=20,e=.88,h=1.73,z=2.35):
    return aim(ici(a,h,d),ici(b,z,y),f,e)
def aim(p,q,f,ex=.72):return (p,tuple((V(q)-V(p)).to_track_quat('-Z','Y')),f,ex,0.)
def angles(s):
    return [vise(141,135,.54,-1.25,18,1.05,1.98,2.99),vise(111.1,106.8,.48,-.92,17,1.07,1.83,2.14),vise(102,106.8,.32,-1,18,1.06,1.79,2.00),vise(76.1,71,.55,-1.85,19,1.0,1.82,2.54),
       vise(65,60,.54,-1.72,19,1.,1.77,2.38),vise(55,60.4,-.71,1.89,18,.98,1.79,2.35),vise(50,54.75,.50,-2,17,1.01,1.78,2.08),vise(57,62,-.11,0,22,1.03,2.23,3.14),
       vise(48,40,0,0,z=2.95),vise(33,39,0,0,19,1.14,z=2.72),vise(36,31,-.40,1.51,18,1.23,1.77,2.27),vise(21,26,-.55,1.9,19,1.06,1.9,2.16),
       vise(18,11,-.35,1.78,20,1.01,1.78,2.22),vise(9,0,0,0,21,1.46,1.81,2.21),vise(6.75,13,-.15,.8,20,1.25),vise(51,57,1.15,-2.05,17,1.1,1.65,2.05),vise(70,73,.46,-2,17,.87,1.8,2.76),vise(108,105.7,.57,-1.29,15,.99,1.91,2.06)]
def reg(s):
    s.timeline_markers.clear();s.animation_data_clear()
    s.render.engine='CYCLES';s.render.resolution_percentage=100
    s.render.use_motion_blur=False;s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
    s.cycles.use_animated_seed=False;s.cycles.seed=4
    s.world.cycles.sample_map_resolution=256
def cam(s,n):
    d=bpy.data.cameras.new(n);c=bpy.data.objects.new(n,d);s.collection.objects.link(c);c.rotation_mode='QUATERNION'
    d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.clip_start=.035;d.clip_end=40000
    return c
def poser(s,c,b,i=None):
    c.location,c.rotation_quaternion,c.data.lens,s.view_settings.exposure,c.data.shift_y=b
    if i:
        for x,k in [(c,'location'),(c,'rotation_quaternion'),(c.data,'lens'),(c.data,'shift_y'),(s,'view_settings.exposure')]:x.keyframe_insert(data_path=k,frame=i)
if __name__=='__main__':
    mode=sys.argv[1];avant='avant' in mode
    s=ouvrir(E/'Rue.blend')
    if not avant:
        from production import appliquer
        appliquer(s)
    reg(s);os.environ['EPREUVE']='1'
    indices=[int(u) for u in sys.argv[2:]]
    os.environ['RATIO']='.5625'
    c=cam(s,'Études de la rue');s.camera=c
    for i,b in enumerate(angles(s),1):poser(s,c,b,i)
    t=indices or range(1,len(angles(s))+1)
    if 'test'in mode:filmer('Calcul/'+mode,t,512,2,3)
    elif 'fin'in mode:filmer('Rendus/Details',t,1344,12,6)
    else:filmer('Rendus/'+('Avant' if avant else 'Apres'),t,864,5,5)
