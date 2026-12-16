"""Rest-shape pass for Glint 37. Run once before any ear or head pose.
Only edits coordinates on Pinna.L/R and Ear velvet.L/R. Existing follicle
UVs remain fixed. The new roots follow the reshaped pinnae, not world space.
"""
def _helix38():
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    def get(coll,k,n):
        a=np.empty((len(coll),n),'f')
        coll.foreach_get(k,a.ravel())
        return a
    def raw(ob):return get(ob.data.vertices,'co',3)
    def groom(data):return get(data.attributes['position'].data,'vector',3).reshape(-1,5,3)
    def uv(data):return get(data.attributes['surface_uv_coordinate'].data,'vector',2)
    def evaluated(ob):return ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data

    def write(ob,p):
        q=np.ascontiguousarray(p,'f')
        if ob.type=='MESH':
            ob.data.vertices.foreach_set('co',q.ravel())
            ob.data.update()
        else:
            ob.data.attributes['position'].data.foreach_set('vector',q.ravel())
            ob.data.update_tag()
        ob.update_tag()
        bpy.context.view_layer.update()

    def sample(mesh,u):
        # Resolve the same parametric attachment on each triangulation.
        # A quad's internal diagonal may change after the ear is reshaped.
        mesh.calc_loop_triangles()
        layer=get(mesh.uv_layers['Follicle attachment'].data,'uv',2)
        tri=np.array([t.loops[:] for t in mesh.loop_triangles],int)
        vert=np.array([t.vertices[:] for t in mesh.loop_triangles],int)
        uvmesh=np.column_stack([layer,np.zeros(len(layer))])
        tree=BVHTree.FromPolygons(uvmesh.tolist(),tri.tolist(),all_triangles=True)
        idx=np.array([tree.find_nearest(Vector((x,y,0)))[2] for x,y in u])
        t=layer[tri[idx]].astype('d')
        bc=np.linalg.solve((t[:,1:]-t[:,:1]).transpose(0,2,1),(u-t[:,0])[:,:,None])[:,:,0]
        bary=np.column_stack([1.-bc.sum(1),bc])
        assert np.min(bary)>-1.e-5
        return (get(mesh.vertices,'co',3)[vert[idx]]*bary[:,:,None]).sum(1)
    def fade(x):
        h=np.clip(x,0.,1.)
        return h*h*(3.-2.*h)
    def shape(p,left):
        # Keep the entire base stationary. Give the helix a shallow
        # convex arc, with a narrow change of direction at its apex.
        q=p.astype('d')*1000.
        s=1. if left else -1.
        x=s*q[...,0]
        z=q[...,2]
        # Mild reduction of height. Topmost reach differs between sides.
        top=333.63 if left else 335.04
        h=fade((z-306.)/(top-306.))
        outer=fade((x-(34. if left else 38.))/12.)
        crown=fade((z-324.)/(top-324.))
        # Fill the outer arc, then ease inwards through the last 7 mm.
        q[...,0]+=s*(h*(-.14 if left else -3.47)+outer*h*(1.-crown)*1.6-crown*outer*(.57 if left else 1.43))
        q[...,1]+=h*outer*(.26 if left else -.42)
        q[...,2]-=h*((2.45 if left else 1.2)+crown*(1.29 if left else 1.15)*outer)
        return q*.001
    def comb(side):
        ear=bpy.data.objects['Pinna.'+side]
        velvet=bpy.data.objects['Ear velvet.'+side]
        left=side=='L'
        mesh=ear.data
        cage=raw(ear)
        old=groom(velvet.data)
        coords=uv(velvet.data)
        assert velvet.data.surface==ear and velvet.data.surface_uv_map=='Follicle attachment'
        assert len(cage)==137 and old.shape==(18600,5,3) and mesh.shape_keys is None
        assert .33355<np.max(cage[:,2])<.3351, 'Use the unposed V37 study only once'
        old_pin=sample(mesh,coords)
        prev=groom(evaluated(velvet))
        gap=old[:,0]-old_pin
        assert abs(np.linalg.norm(gap,axis=1)-.000058).max()<.0000005
        backup.append((ear,cage))
        backup.append((velvet,old))
        old_surface=get(evaluated(ear).vertices,'co',3)
        new_mesh=shape(cage,left)
        write(ear,new_mesh)
        new_pin=sample(mesh,coords)
        # Preserve the original 58-micron root inset. Align the fibre
        # paths in the evaluated frame for consistency across ear folds.
        roots=new_pin+gap
        probe=np.repeat(roots[:,None],5,axis=1)
        probe[:,1:4]+=np.eye(3)[None]*.003
        write(velvet,probe)
        frame=groom(evaluated(velvet)).astype('d')
        R=(frame[:,1:4]-frame[:,:1])/.003
        assert np.min(np.linalg.det(R))>.99
        goal=shape(prev,left)
        v=goal[:,1:]-goal[:,:1]
        original=prev[:,1:]-prev[:,:1]
        seg=np.diff(np.concatenate([np.zeros_like(v[:,:1]),v],1),axis=1)
        trouble=((seg[:,1:]*seg[:,:-1]).sum(2)<1.e-12).any(1)
        v[trouble]=original[trouble]
        out=old.copy()
        out[:,0]=roots
        out[:,1:]=roots[:,None]+v@np.linalg.inv(R)
        # Keep unmodified fibres exactly as before.
        mask=(np.max(np.abs(out-old),axis=(1,2))<1.e-7)&(prev[:,:,2].max(1)<.305)
        out[mask]=old[mask]
        write(velvet,out)
        after=groom(evaluated(velvet))
        new_surface=get(evaluated(ear).vertices,'co',3)
        evpin=sample(evaluated(ear),coords)
        distance=np.linalg.norm(after[:,0]-evpin,axis=1)*1000.
        assert np.array_equal(coords,uv(velvet.data))
        assert np.max(abs(distance-.058))<.0006
        assert np.max(np.linalg.norm(after[:,1:]-after[:,:1]-v,axis=2))<.000003
        for data in (out,after):
            seg=np.diff(data,axis=1)
            assert np.min((seg[:,1:]*seg[:,:-1]).sum(2))>0
        drop=1000.*(old_surface[:,2].max()-new_surface[:,2].max())
        print('HELIX38',side,'cage vertices moved',np.any(cage!=raw(ear),axis=1).sum(),
              'tip drop mm',round(float(drop),3),'attachments mm',np.round([distance.min(),distance.max()],6),
              'changed raw groom',np.any(out!=old,axis=(1,2)).sum(),'fallback',trouble.sum(),flush=True)

    backup=[]
    try:
        for side in ['L','R']:comb(side)
    except Exception:
        for ob,value in backup:write(ob,value)
        raise
_helix38()
