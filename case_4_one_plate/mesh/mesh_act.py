import sys, math
folder='@WORK@'
def log(s):
    f=open(folder+'/meshlog.txt','a')
    f.write(repr(s)+'\n')
    f.close()

def selection(ids):
    loc=ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    loc.Ids=list(ids)
    return loc

def scoped(item,ids,name):
    item.Location=selection(ids)
    item.Name=name
    return item

def xyz(vertex):
    return [round(c*1000,5) for c in [vertex.X,vertex.Y,vertex.Z]]

def subdivisions(edge):
    length=round(edge.Length*1000,5)
    if length==671: return nx
    if length==1.6: return ny
    if length==0.9: return nz
    if length==0.4: return nr
    if length==62: return count
    if length in z_counts: return z_counts[length]
    return int(math.ceil(length/h-1e-8))

try:
    import ast
    case,h,nx,nz,ny=ast.literal_eval(open(folder+'/grid.txt').read())
    log(case)
    model=ExtAPI.DataModel.Project.Model
    m=model.Mesh
    bodies=[b for p in ExtAPI.DataModel.GeoData.Assemblies[0].Parts for b in p.Bodies]
    faces={f.Id:f for b in bodies for f in b.Faces}
    edges={e.Id:e for b in bodies for e in b.Edges}
    assert (len(bodies),len(faces)) in [(62,450),(64,460)]
    nr=2 if case=='G5' else 1
    count=48*nz+47*nr
    top=int(round(count*24.37/62))
    mid=int(round(count*8.86/62))
    z_counts={24.37:top,8.86:mid,28.77:count-top-mid}
    groups={}
    for e in edges.values():
        groups.setdefault(subdivisions(e),[]).append(e.Id)
    log([(k,len(v)) for k,v in groups.items()])
    assert not list(m.Children)
    for group in model.Connections.Children:
        group.Suppressed=True
    with Transaction():
        for body in model.Geometry.Children[0].Children:
            body.FluidSolidPhase=PhaseType.LiquidGas
        m.ElementSize=Quantity(str(h)+' [mm]')
        m.CaptureCurvature=False
        m.CaptureProximity=False
        m.AutomaticMeshBasedDefeaturing=False
        if not ExtAPI.DataModel.GetObjectsByName('inlet'):
            # Common topology supplies the internal faces. Only exterior faces are boundaries.
            zones={'inlet':[],'outlet':[],'wall':[]}
            for f in faces.values():
                if len(f.Bodies)!=1: continue
                x,y,z=f.Centroid
                key='wall'
                if abs(y-0.020)<1e-7: key='inlet' if x<0.3 else 'outlet'
                zones[key].append(f.Id)
            log([(k,len(v)) for k,v in zones.items()])
            assert len(zones['inlet'])==len(zones['outlet'])==2
            for name,ids in zones.items():
                scoped(model.AddNamedSelection(),ids,name)
            for tag in ['channel','in_header','out_header','in_port','out_port']:
                ids=[b.Id for b in bodies if b.Name.startswith(tag)]
                scoped(model.AddNamedSelection(),ids,'fluid_'+tag)
        for n,ids in groups.items():
            s=scoped(m.AddSizing(),ids,'grid_%d_div'%n)
            s.Type=SizingType.NumberOfDivisions
            s.NumberOfDivisions=n
            s.Behavior=SizingBehavior.Hard
        for tag in ['channel','header','port']:
            region=[b for b in bodies if tag in b.Name]
            axis=0 if tag=='channel' else 1
            src=[]
            for b in region:
                lo=min(xyz(v)[axis] for v in b.Vertices)
                src.extend(f.Id for f in b.Faces if all(xyz(v)[axis]==lo for v in f.Vertices))
            log((tag,len(region),len(src)))
            assert len(region)==len(src)
            scoped(m.AddFaceMeshing(),src,'grid_map_'+tag)
            sweep=scoped(m.AddAutomaticMethod(),[b.Id for b in region],'grid_sweep_'+tag)
            sweep.Method=MethodType.Sweep
            sweep.SourceTargetSelection=1
            sweep.SourceLocation=selection(src)
    log('generating')
    m.GenerateMesh()
    log(('generated',m.Nodes,m.Elements))
    log([(msg.Severity,msg.DisplayString) for msg in ExtAPI.Application.Messages][-5:])
except:
    log((sys.exc_info()[2].tb_lineno,sys.exc_info()[1]))
