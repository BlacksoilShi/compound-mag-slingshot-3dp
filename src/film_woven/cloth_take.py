"""An alternate render treatment of the supplied animation, for screen only.

All changes live in a disposable scene. The source mesh and source animation
are never saved. The visual secondary motion is keyed, not a physics test.
"""
import sys, math, os
from pathlib import Path
from math import sin,cos,pi,exp
import bpy,bmesh
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'film'))
import studio,take
from fabric import roundrect
from take import slow,lerp

WORK=HERE.parents[1]/'.qa'/'woven_film'
studio.WORK=take.WORK=WORK
SCALE=.78

def cloth_mat(name,lo,hi,thread):
    """A matte two-colour weave. Pattern coordinates follow the animated cloth."""
    m=bpy.data.materials.new(name)
    nt=m.node_tree
    add=nt.nodes.new
    link=nt.links.new
    shader=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Metallic'].default_value=0
    shader.inputs['Sheen Weight'].default_value=.19
    shader.inputs['Sheen Roughness'].default_value=.68
    shader.inputs['Specular IOR Level'].default_value=.31
    def put(s,v):
        if isinstance(v,(int,float,tuple)):s.default_value=v
        else:link(v,s)
    def math2(op,a,b=0):
        n=add('ShaderNodeMath');n.operation=op
        put(n.inputs[0],a);put(n.inputs[1],b)
        return n.outputs[0]
    def mix(a,b,t):
        n=add('ShaderNodeMixRGB')
        put(n.inputs[0],t);put(n.inputs[1],a);put(n.inputs[2],b)
        return n.outputs[0]
    mul=lambda a,b:math2('MULTIPLY',a,b)
    plus=lambda a,b:math2('ADD',a,b)
    att=add('ShaderNodeAttribute')
    att.attribute_name='Loom'
    xy=add('ShaderNodeSeparateXYZ')
    link(att.outputs['Vector'],xy.inputs[0])
    u,v,t=xy.outputs
    fuzz=add('ShaderNodeTexNoise')
    link(att.outputs['Vector'],fuzz.inputs[0])
    fuzz.inputs['Scale'].default_value=6.0
    fuzz.inputs['Detail'].default_value=2.0
    f=fuzz.outputs[0]
    a=math2('SINE',plus(mul(u,16.7),mul(f,1.15)))
    b=math2('SINE',plus(mul(v,17.9),mul(u,2.4)))
    cross=mul(a,b)
    yarn=plus(mul(cross,.31),plus(mul(f,1.24),-.12))
    seam=mul(math2('GREATER_THAN',t,.60),math2('GREATER_THAN',math2('COSINE',mul(u,4.7)),-.30))
    link(mix(mix((*lo,1),(*hi,1),yarn),(*thread,1),seam),shader.inputs['Base Color'])
    link(plus(.65,mul(f,.22)),shader.inputs['Roughness'])
    bump=add('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.067
    bump.inputs['Strength'].default_value=.53
    link(plus(yarn,mul(seam,1.22)),bump.inputs['Height'])
    link(bump.outputs[0],shader.inputs['Normal'])
    return m

def mesh(name,coords,faces):
    dat=bpy.data.meshes.new(name)
    dat.from_pydata(coords,[],faces)
    bm=bmesh.new();bm.from_mesh(dat)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(dat);bm.free()
    for p in dat.polygons:p.use_smooth=True
    dat.update()
    return dat

def sleeve(ob):
    # Cosmetic open sleeve for the rotating highlight. It has no internal tracks.
    # Keep all axes in the original animation, change the outer silhouette only.
    r=max(math.hypot(v.co.x,v.co.z) for v in ob.data.vertices)*SCALE
    depth=max(abs(v.co.y) for v in ob.data.vertices)
    st=[(-1,.53),(-1,.935),(-.97,.988),(-.91,1),(-.84,.995),(-.77,.954),
        (-.66,.923),(-.49,.904),(-.22,.898),(0,.896),(.22,.898),(.49,.904),
        (.66,.923),(.77,.954),(.84,.995),(.91,1),(.97,.988),(1,.935),(1,.53)]
    n=88
    coords=[(r*rr*cos(2*pi*j/n),y*depth,r*rr*sin(2*pi*j/n)) for y,rr in st for j in range(n)]
    def v(i,j):return i%len(st)*n+j%n
    faces=[(v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1)) for i in range(len(st)) for j in range(n)]
    old=ob.active_material
    ob.data=mesh('Screen_'+ob.name,coords,faces)
    ob.data.materials.append(old)
    ob.data.set_sharp_from_angle(angle=math.radians(45))

def shade_recess(a,side):
    """Blend the old silhouette's excess negative space into the silver shell."""
    roller=a['clamp_'+side]
    # The rim is a background detail in the film only.
    z=-9.24
    p=[(-12.336,-12.77),(-4.85,-12.77),(-4.85,-11.87),(18.83,-11.87),
       (18.83,-20.07),(19.536,-20.07),
       (19.536,z-.51),(19.48,z-.22),(19.30,z-.06),(19.05,z),(-11.79,z),
       (-12.04,z-.07),(-12.26,z-.25),(-12.336,z-.52)]
    coords=[(x,y,t) for y in [-5.065,5.065] for x,t in p]
    n=len(p)
    faces=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n)),tuple(range(n,n*2))]
    dat=mesh('SilverInset',coords,faces)
    dat.materials.append(a['fork'].active_material)
    dat.set_sharp_from_angle(angle=math.radians(48))
    ob=bpy.data.objects.new('Film_ShadowRim_'+side,dat)
    a['col_anim'].objects.link(ob)
    ob.parent=roller.parent
    ob.location=roller.location.copy()

def section(w,h,rad):
    """Return the perimeter and a stripe mask for the interrupted edge thread."""
    result=[]
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(5):
            t=(i+j/4)*pi*.5
            result.append((sx*(w-rad)+rad*cos(t),sy*(h-rad)+rad*sin(t),0.))
        if i in (1,3):
            for frac in [-.56,0,.56]:
                result.append((w*sx,frac*(1 if i==3 else -1)*min(.50,h*.45),1. if frac==0 else 0.))
        else:
            for k in (0.95,0.86,0.77,.45,0,-.45,-.77,-.86,-.95):
                result.append((sx*(w-rad)*k,sy*h,1. if abs(k)==.86 else 0.))
    return result

def ribbon(a,key,rows,mat,trim,marks=()):
    """Build topology once and update only the deformed surface at each frame."""
    n=len(rows[0][1])
    pts=[pt for _,ring in rows for pt,mask in ring]
    mid=len(pts)
    # A triangle fan keeps the seam endpoints stable even when collinear
    # points on the flat part of the cloth change their projection.
    pts.extend([sum((v for v,_ in rows[i][1]),Vector())/n for i in (0,-1)])
    if key in a['fabric_cast']:
        dat=a['fabric_cast'][key].data
        dat.vertices.foreach_set('co',[value for v in pts for value in v])
        dat.update()
        return
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
           for j in range(len(rows)-1) for i in range(n)]
    faces.extend((mid,i,(i+1)%n) for i in range(n))
    faces.extend((mid+1,mid-n+i,mid-n+(i+1)%n) for i in range(n))
    dat=mesh('Fabric_'+key,pts,faces)
    dat.materials.append(mat);dat.materials.append(trim)
    for j in marks:
        for p in dat.polygons[j*n:(j+1)*n]:p.material_index=1
    for p in dat.polygons[-2*n:]:p.use_smooth=False
    pattern=dat.attributes.new('Loom','FLOAT_VECTOR','POINT')
    for j,(u,row) in enumerate(rows):
        length=0.
        for k,(pt,mask) in enumerate(row):
            if k:length+=(pt-row[k-1][0]).length
            pattern.data[j*n+k].vector=(u,length,mask)
    ob=bpy.data.objects.new('Film_'+key,dat)
    a['col_anim'].objects.link(ob)
    ob.parent=a['pouch_ob']
    a['fabric_cast'][key]=ob

def arm(a):
    source=a['pouch_ob']
    fold=min(1.,abs(source.rotation_euler.y)/(pi*.5))
    wobble=a.get('wobble',0)
    base=a['woven_mat'];trim=a['edge_mat']
    rows=[];tips={}
    # The rounded central pocket and folded sides are one continuous fabric surface.
    for j in range(81):
        t=(j-40)/40
        k=abs(t)
        wing=max(0,(k-.36)/.64)
        middle=1-slow(k,.16,.42)
        cuff=slow(k,.82,1)
        y=t*18.2*(1-.16*fold*wing**1.35)
        z=(.6-5.4*fold)*wing**1.45
        wrinkle=sin(pi*wing)**2*(.052*sin(28*t+.35)+.17*sin(11*t-.5)+wobble*.23)
        z+=wrinkle
        h=1.06+(a['contact']-1.06)*middle*.5-.23*cuff
        w=3.77+1.30*middle-1.6*cuff+.11*sin(t*14)*wing*(1-wing)
        bias=sin(pi*wing)*(.08*sin(13*t)+.16*fold*t)
        zc=z-(a['contact']-1.06)*middle*.5
        pts=[]
        for x,local_z,mask in section(w,h,min(.48,h*.62)):
            px=x*cos(bias)-local_z*sin(bias)
            pz=local_z*cos(bias)+x*sin(bias)+zc
            pz+=.21*middle*(x/w)**2
            pts.append((Vector((px,y,pz)),mask))
        rows.append((18.2*t,pts))
        if j in (0,80):tips[1 if t>0 else -1]=(y,z,w,h)
    ribbon(a,'WovenPouch',rows,base,trim,[0,1,2,3,4,75,76,77,78,79])
    for s,(y,z,w,h) in tips.items():
        ties=[]
        for d,t,hh in ((.015,1,h),(.16,1.03,h+.05),(.34,1,h+.025),(.49,1,h),
                       (.64,.87,h*.89),(.78,.62,h*.78),(.99,.3,.49),(1.18,.15,.36)):
            ties.append((d,[(Vector((px,y+s*d,z+pz)),mask) for px,pz,mask in section(w*t,hh,min(w*t*.65,hh*.68))]))
        ribbon(a,'Binding'+str(s),ties,trim,base,[2,4])
    return fold,tips

def loop(a,fold):
    # Soft, pinched loop: the seam stays on the same material coordinates.
    flutter=a.get('flutter',0)
    rows=[];arc=0;previous=None
    for i in range(4):
        for j in range(19 if i==3 else 18):
            t=j/18;s=1-t
            if i in (1,2):
                angle=(i-1+t)*pi*.5
                normal=Vector((-cos(angle),sin(angle)))
                p=Vector((0,15.95))+1.635*normal
            else:
                u=t if i==0 else s
                sign=1 if i==3 else -1
                p=Vector((sign*(5.92-4.285*u*u*(3-2*u)),1.17+14.78*u))
                normal=Vector((sign*14.78,4.285*6*u*(1-u))).normalized()
            if previous is not None:arc+=(p-previous).length
            previous=p
            h=p.y/17.5
            dx=(.88+1.26*fold+.65*flutter)*h*h
            lean=(-.56+.52*flutter)*h**2
            wide=2.01+.51*h+.20*sin(h*5.8)
            row=[]
            thickness=.86-.14*slow(p.y,11,16)
            for x,z,mask in section(wide,thickness,.33):
                y1,z1=p+normal*z
                y1+=lean+.08*sin(h*pi)*x
                z1-=.10*flutter*h*h
                if (i==0 and j==0) or (i==3 and j==18):z1=1.155
                row.append((Vector((x+dx,y1,z1)),mask))
            rows.append((arc,row))
    ribbon(a,'WovenLoop',rows,a['woven_mat'],a['edge_mat'],[0,1,14,57,70,71])

def setup(a):
    a['fabric_cast']={}
    a['woven_mat']=cloth_mat('Film_Heather',(.013,.016,.019),(.104,.118,.113),(.47,.415,.29))
    a['edge_mat']=cloth_mat('Film_JadeEdge',(.015,.105,.085),(.052,.375,.24),(.69,.83,.67))
    a['contact']=a['POUCH_Z']-a['CATCH_BALL_Z']-max(v.co.z for v in a['clay_balls'][0].data.vertices)-.005
    for key in ['draw_cord_l','draw_cord_r']:
        a[key].data.flip_normals();a[key].data.update()
    for ob in [a['clamp_l'],a['clamp_r']]:
        sleeve(ob)
    for side in ['l','r']:shade_recess(a,side)
    # All animated objects must exist before the visibility auditor collects its pool.
    arm(a);loop(a,0)

def follow(a):
    for k in ['mag_pouch_clip','n52_magnet','pouch_ob','power_band_l','power_band_r']:
        a['set_vis'](a[k],False)
    fold,tips=arm(a)
    loop(a,fold)
    for side,key,clamp in ((-1,'draw_cord_l','clamp_l'),(1,'draw_cord_r','clamp_r')):
        strand=a[key];sleeve_center=a[clamp].location
        n=a['TUBE_K'];verts=strand.data.vertices
        for j in range(a['TUBE_SEGS']+1):
            ring=verts[j*n:(j+1)*n]
            center=sum((v.co for v in ring),Vector())/n
            weight=1-slow(j,28,32)
            dim=(SCALE-.076)*(1-slow(j,28,30))+SCALE*slow(j,28,30)
            shift=Vector(((center.x-sleeve_center.x)*(dim-1),
                          sleeve_center.y-center.y,(center.z-sleeve_center.z)*(dim-1)))*weight
            for v in ring:
                off=v.co-center
                off.y*=1+2.4*weight
                v.co=center+shift+off
        pouch=a['pouch_ob']
        end=verts[-n:];before=verts[-2*n:-n]
        p=sum((v.co for v in end),Vector())/n
        p0=sum((v.co for v in before),Vector())/n
        rot=pouch.rotation_euler.to_matrix()
        straighten=(p-p0).normalized().rotation_difference(rot@Vector((0,-side,0)))
        y,z,_,_=tips[side]
        seam=pouch.location+rot@Vector((0,y+side*1.21,z))
        for v in end:v.co=seam+straighten@(v.co-p)
        strand.data.update()

def shots(f,vertical=False):
    src,view,name,marks=base_shots(f,vertical)
    aim,ang,el,span,tilt,lens,shift=view
    if name=='opening':
        t=slow(f,-18,95)
        aim=(0,0,129.8);ang=9-23*t;el=17-10*t;span=137-22*t;tilt=-24+12*t
    if name=='detail':
        t=slow(f,155,214)
        aim=(-2,-26+23*t,132.4+7.7*slow(f,155,192))
        ang=43-30*t;el=29-23*t;span=67+2.5*t;tilt=9-18*t;shift=.012
    if name=='single':
        h=1-slow(f,321,346)
        aim=(aim[0],aim[1],aim[2]+3.7*h)
        span+=4.2*h
    if name=='close':
        aim=(aim[0],aim[1],aim[2]+3.1)
        span+=3.
    return src,(aim,ang,el,span,tilt,lens,shift),name,marks

def stage(a,f,vertical=False):
    _,_,name,marks=shots(f,vertical)
    def pulse(start,speed,decay):
        at=f-start
        return 0 if at<=0 or at>32 else sin(at*speed)*exp(-at*decay)
    a['wobble']=pulse(marks[1],.91,.16)-pulse(marks[-1],.79,.16)
    a['flutter']=1.9*pulse(marks[1],.60,.13)+1.3*pulse(marks[2],.38,.12)-2.4*pulse(marks[-1],.58,.13)
    return base_stage(a,f,vertical)

base_shots=take.shots
base_stage=take.stage
take.shots=shots
take.stage=stage
studio.fabric.init=setup
studio.fabric.follow=follow
load_scene=studio.load_scene
shade=studio.shade
set_action=studio.set_action
if __name__=='__main__':take.main()
