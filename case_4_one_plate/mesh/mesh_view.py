"""Render real quadrilateral faces at the plate bottom, channel entrance and port."""
from audit import base, coords, blocks, h5py
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import sys

plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False})
def render(case,base=base):
    folder=base/case
    fig,axes=plt.subplots(1,3,figsize=(14,5),layout='constrained',width_ratios=[1.6,1,1])
    views=[(1,0,(0,2),(-1,12),(-34,-24),'入口集流区与微通道底面'),
           (0,5.5,(2,1),(-32,-28),(0,1.6),'微通道入口截面'),
           (1,20,(0,2),(-7.86,1),(-33.23,-24.37),'入口接管截面')]
    faces=[[] for _ in axes]
    with h5py.File(folder/(case+'.msh.h5')) as f:
        mesh=f['meshes/1']
        points=coords(mesh)*1000
        for nodes,a,b in blocks(mesh):
            left=points[nodes[:,0]]
            for bucket,(axis,value,dims,xlim,ylim,title) in zip(faces,views):
                mask=(abs(left[:,axis]-value)<1e-6)&(left[:,dims[0]]>xlim[0]-2)&(left[:,dims[0]]<xlim[1]+2)
                quads=points[nodes[mask]]
                bucket.extend(quads[np.all(abs(quads[:,:,axis]-value)<1e-6,axis=1)][:,:,dims])
        for ax,bucket,(_,_,dims,xlim,ylim,title) in zip(axes,faces,views):
            assert len(bucket)>0
            ax.add_collection(PolyCollection(bucket,edgecolor='#234968',facecolor='#dcebf3',linewidth=.62))
            ax.set(xlim=xlim,ylim=ylim,aspect='equal',xlabel='XYZ'[dims[0]]+' (mm)',ylabel='XYZ'[dims[1]]+' (mm)')
            ax.set_title(title,pad=12,fontsize=13)
    fig.suptitle(case+'   |   '+str([1.2,1.0,0.8,0.6,0.3][int(case[1])-1])+' mm    ·    Fluent 网格截面',fontsize=16)
    fig.savefig(folder/(case+'_mesh.png'),dpi=150,bbox_inches='tight',pad_inches=0.2)
    plt.close(fig)
if __name__=='__main__':
    for case in sys.argv[1:]: render(case)
