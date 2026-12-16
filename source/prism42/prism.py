"""Rebuild the two packed iris maps in the open Lumen 41 scene. All data is procedural."""
import bpy, numpy as np, tempfile, struct, zlib, hashlib
from pathlib import Path
def ramp(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)
def png(rgb):
    h,w,c=rgb.shape
    assert c==3 and rgb.dtype==np.uint8
    def block(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    return bytes.fromhex('89504e470d0a1a0a')+block(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))+block(b'IDAT',zlib.compress(b''.join(bytes(1)+row.tobytes() for row in rgb[::-1]),8))+block(b'IEND',b'')
def pigment(im,sign):
    # Blender pixel coordinates run up from the bottom of the eye.
    w,h=im.size[:]
    assert w==h==768 and im.colorspace_settings.name=='sRGB'
    buf=np.empty(w*h*4,np.float32)
    im.pixels.foreach_get(buf)
    assert not im.is_float
    rgb=np.rint(buf.reshape(h,w,4)[:,:,:3].astype(float)*255)
    assert np.all(np.isfinite(rgb)) and rgb.min()>=0 and rgb.max()<=255
    y,x=(np.indices((h,w))+.5)/w-.5
    r=np.hypot(x,y)
    outer=x*sign/r
    up=y/r
    a=np.arctan2(y,x*sign)
    # The lighter tissue is exposed more on the temporal side. The
    # pupillary border stays centered as the texture dilates.
    limbal=ramp(.24,.304,r)*ramp(.443,.388,r)
    lower=ramp(.38,-.72,up-.12*outer)
    p=.93 if sign>0 else -1.04
    slope=np.sin(3*a+p)*.0026+np.cos(8*a+1.75*p)*.0021+np.sin(15*a+6*p)*.0012
    boundary=.300+.008*lower-.005*outer+.002*sign+slope
    sample=r-(boundary-.296)*ramp(.21,.295,r)*ramp(.425,.302,r)
    # The limbus stays attached. Interpolate the old fine striations in the new annulus.
    ix=np.clip(x*(sample/r)*w+w/2-.5,0,w-1.0001)
    iy=np.clip(y*(sample/r)*w+w/2-.5,0,h-1.0001)
    u=ix.astype(int); v=iy.astype(int)
    du=(ix-u)[...,None];dv=(iy-v)[...,None]
    src=(rgb[v,u]*(1-du)+rgb[v,u+1]*du)*(1-dv)+(rgb[v+1,u]*(1-du)+rgb[v+1,u+1]*du)*dv
    # Narrow, branching fibres with different lengths. The two seeds are independent.
    rng=np.random.default_rng(9017+sign)
    def cluster(n):
        values=rng.normal(0,1,n)
        return np.interp((a+2*(r-.35)*np.sin(9*a+p)+.009*np.sin(44*r+12*a))*(n/(2*np.pi))%n,np.arange(n+1),np.r_[values,values[:1]])
    sparks=np.clip(.042*cluster(37)+.056*cluster(113)+.04*cluster(233),-.19,.18)
    field=(.078*np.sin(4*a+p*1.52)+.046*np.cos(7*a+3*p)+.033*np.cos(10*a+14*r+p))
    side=ramp(-.74,.68,outer-.19*up)
    # The upper and lower fans are lit independently of the two flanks.
    axial=ramp(.32,.88,np.abs(up))
    nasal=(1-side)*(1-axial)
    direction=(1-axial)*(.963+(.292 if sign>0 else .133)*side)+axial*1.026 + nasal*(.38 if sign<0 else -.045)
    direction += (-.025 if sign<0 else .052) * lower * axial + -.04 * (1-lower)*axial

    caustic=np.exp(-np.square((r-.374-slope*1.5)/.021))
    # Interrupted, milky outer arc and a fine, uneven ring at the pupil margin.
    gains=direction+field+sparks+.08*caustic-.085*ramp(.37,.307,r)
    gains=np.clip(gains,.54,1.42)
    lum=(.21*src[:,:,0]+.72*src[:,:,1]+.07*src[:,:,2])[...,None]
    out=src+(lum-src)*(.21*limbal[...,None])
    out*=1+limbal[...,None]*(gains[...,None]-1)
    rim=(ramp(.288,.326,r)*ramp(.417,.383,r)*(.37+.63*side)*(.94+field+sparks)*(.52+.48*ramp(-.37,.14,up)))
    out+=rim[...,None]*np.array([11.,14.,18.])
    # Broaden the return next to the pupil, without baking any window or lamp into it.
    tissue=ramp(.138,.283,r)*ramp(.338,.298,r)*(1.06+field)
    out+=tissue[...,None]*np.array([4.,5.5,8.])
    return np.rint(np.clip(out,0,255)).astype(np.uint8)
def apply():
    for sign,key in [(1,'L'),(-1,'R')]:
        im=bpy.data.images['eye-'+key+'.png']
        data=png(pigment(im,sign))
        with tempfile.TemporaryDirectory() as temp:
            f=Path(temp)/im.name
            f.write_bytes(data)
            obj=bpy.data.images.load(str(f),check_existing=False)
            obj.pack()
            obj.filepath='//'+im.name
            obj.packed_files[0].filepath=obj.filepath
            name=im.name
            im.user_remap(obj)
            bpy.data.images.remove(im)
            obj.name=name
            assert obj.packed_file.data==data and not obj.is_dirty
            print(name,len(data),hashlib.sha256(data).hexdigest(),obj.users)
    bpy.context.view_layer.update()
apply()
# Scatter some of the window's light across the upper iris. The strip
# lights in the separate raised scene come from the opposite direction.
for key in 'LR':
    n=bpy.data.objects['Eye.'+key].data.materials[0].node_tree.nodes
    if 'Pose study | look up' not in bpy.data.objects:
        n['Glint | Open sky'].inputs[4].default_value=.235 if key=='R' else .103
        n['Glint | Lid angle'].inputs[1].default_value=-.088
    else:
        n['Pool | Side light'].inputs[3].default_value=.957 if key=="L" else 1.13
        n['Pool | Side light'].inputs[4].default_value=1.15 if key=='L' else .9
        n['Window | Arc'].inputs[1].default_value=.006 if key=="L" else .205
bpy.context.view_layer.update()
