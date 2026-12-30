"""Zet de Peperbus en de Sint-Gertrudiskerk uit het eigen model (~/Programming/peperbus) vereenvoudigd in de grijze omgeving, in plaats van het blok uit 3DBAG. Draaien na buurt.py:
~/.cache/klussen-render/bin/python scripts/kerk_grijs.py [aantal driehoeken]
Torenas uit de hoogste punten van 3DBAG (RD 78664,5 / 390067), 4 graden gedraaid ten opzichte van het kerkmodel; z = 0 van de kerk = NAP +9,2 m."""
import bpy,bmesh,numpy as np,json,re,os,sys
R=os.path.dirname(os.path.abspath(__file__)); DOEL=int(sys.argv[1]) if len(sys.argv)>1 else 36000; P=json.load(open(R+'/lokaal/plek.json')); PAND='0748100000009084'; AS=(78664.5,390067.)
d=np.load(os.path.expanduser('~/Programming/peperbus/renders/scene_kerk.npz')); meta=json.loads(str(d['meta']))
weg=re.compile(r'steen \d|Stenen|- lei \d|stenen \d|- bak \d|Leien koepel|naad|hoekkeper|klok|glas|Baluster|hogel|colonnet|baldakijn|Maaiveld|Ladderhaken|haken|Traptreden|tracering|Maaswerk',re.I)
def deel(toren,doel):
    V=[];F=[];n=0
    for i,q in enumerate(meta):
        v,f,M=d['v%d'%i],d['f%d'%i],d['m%d'%i]
        if not len(f) or weg.search(q[0]) or max(np.ptp(v,0))<700: continue
        for A in M:
            w=(np.c_[v,np.ones(len(v))]@np.asarray(A).T)[:,:3]/1000
            if (np.hypot(*w[:,:2].T).max()<11.2)!=toren: continue
            V.append(w); F.append(f+n); n+=len(v)
    V=np.concatenate(V);F=np.concatenate(F); me=bpy.data.meshes.new('k'); me.from_pydata(V.tolist(),[],F.tolist()); o=bpy.data.objects.new('k',me); bpy.context.collection.objects.link(o)
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.02); bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=.01); b.to_mesh(me); b.free(); n0=len(me.polygons)
    m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,doel/n0); m.use_collapse_triangulate=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v=np.array([p.co for p in e.vertices],np.float32); f=np.array([t.vertices for t in e.loop_triangles],np.int32); print('toren' if toren else 'kerk',n0,'->',len(f),v.min(0).round(1),v.max(0).round(1)); return v[f]
T=np.concatenate([deel(True,DOEL*.5),deel(False,DOEL*.5)]); w=np.radians(-4); t=np.stack([T[...,0]*np.cos(w)-T[...,1]*np.sin(w)+AS[0]-P['O'][0],T[...,0]*np.sin(w)+T[...,1]*np.cos(w)+AS[1]-P['O'][1],T[...,2]+9.2-P['N']],-1)
n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n=np.abs(n[:,2])/np.maximum(np.linalg.norm(n,axis=1),1e-9); k=np.where((n>.25)&(n<.97)&(T[...,2].mean(1)>7),1,0)
B=json.load(open(R+'/lokaal/buurt_3dbag.json')); Z=np.load(R+'/lokaal/buurt.npz'); i=Z['i'].astype(int); uit=[j for j,o in enumerate(B) if PAND in o['id']]; blijf=~np.isin(i,uit)&(i<len(B)); oud=Z['t'][np.isin(i,uit)]
if len(oud): print('blok 3DBAG',oud.reshape(-1,3).min(0).round(1),oud.reshape(-1,3).max(0).round(1),'model',t.reshape(-1,3).min(0).round(1),t.reshape(-1,3).max(0).round(1))
j=len(B)+1-len(B)%2       # oneven, zelfde grijs voor toren en kerk
np.savez_compressed(R+'/lokaal/buurt.npz',t=np.concatenate([Z['t'][blijf],t.astype(np.float32)]),k=np.concatenate([Z['k'][blijf],k.astype(np.uint8)]),i=np.concatenate([i[blijf],np.full(len(t),j)]).astype(np.uint16)); print(blijf.sum(),'+',len(t),'driehoeken')
