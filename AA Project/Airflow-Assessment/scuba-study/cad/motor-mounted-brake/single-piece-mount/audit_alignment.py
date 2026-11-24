"""Audit the current estimated brake pose. Does not infer real hardware dimensions."""
from pathlib import Path
import json,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
P=Path(__file__).resolve().parent
parts={x['id']:x for x in json.loads((P/'assembly.json').read_text())}
pad=np.array(parts['pads']['vertices']);rotor=np.array(parts['rotor']['vertices'])
lo,hi=pad.min(0),pad.max(0);rz=rotor[:,2];R=np.hypot(rotor[:,0],rotor[:,1]).max()
rmax=np.hypot(pad[:,0],pad[:,1]).max()
padz=np.unique(pad[:,2]);lowerface=padz[1];upperface=padz[2]
gaps=[float(rz.min()-lowerface),float(upperface-rz.max())]
result={'date':'2026-11-24','selected_adapter':'Clarks A2 / CB-F160IS, front 160 mm (user confirmed)', 'basis':'OPEN-02 saved mesh; all caliper/pad/adapter offsets are estimates', 'rotor_radius_mm':float(R),'rotor_plane_mm':float(rz.mean()),'rotor_faces_mm':[float(rz.min()),float(rz.max())],'pad_xy_bounds_mm':[lo[:2].tolist(),hi[:2].tolist()],'pad_outer_corner_radius_mm':float(rmax),'pad_outer_overhang_mm':float(rmax-R),'nominal_pad_to_rotor_gaps_mm':gaps,'pad_faces_parallel_to_rotor':True,'pad_slot_midplane_matches_rotor':bool(abs((lowerface+upperface)/2-(rz.min()+rz.max())/2)<1e-6),'radial_outer_fit_pass':bool(rmax<=R),'actual_pad_swept_track_fit_verified':False,'actual_A2_adapter_transform_verified':False,'overall_alignment_verified':False,'note':'Earlier non-interference checks only tested mount clearance. Equal displayed gaps are not a specified CMD23 setup clearance. Pad shape and rotor thickness are not measured.'}
(P/'alignment-audit.json').write_text(json.dumps(result,indent=2)+'\n')
fig,axs=plt.subplots(1,2,figsize=(12,6),layout='constrained');fig.patch.set_facecolor('#f5f6f5')
for ax in axs:ax.set_facecolor('#f5f6f5');ax.grid(alpha=.17);ax.spines[['top','right']].set_visible(False)
a=axs[0];yy=np.linspace(-42,42,500);xx=np.sqrt(R*R-yy*yy)
a.fill_betweenx(yy,60,xx,color='#cad6d9',label='Rotor projection');a.plot(xx,yy,color='#536871')
a.add_patch(Rectangle((lo[0],lo[1]),hi[0]-lo[0],hi[1]-lo[1],facecolor='#db9c58',alpha=.85,label='Estimated pad'))
a.scatter([101,101],[-25.5,25.5],s=70,facecolors='none',edgecolors='#647077')
a.plot([101,101],[-25.5,25.5],'--',color='#647077');a.text(102,0,'51 mm\nIS pitch',fontsize=10,va='center')
a.annotate(f'Corner overhang: {rmax-R:.2f} mm',xy=(80,11),xytext=(63,33),arrowprops={'arrowstyle':'->','color':'#b34232'},color='#b34232',fontsize=11)
a.text(63,-33,'A2 hole position relative to rotor\nis still unverified.',fontsize=10)
a.set(xlim=(60,116),ylim=(-42,42),xlabel='Radial x (mm)',ylabel='Tangential y (mm)',title='Front view · current CAD');a.set_aspect('equal')
b=axs[1]
for z0,z1 in [(padz[0],padz[1]),(padz[2],padz[3])]:b.add_patch(Rectangle((z0,lo[0]),z1-z0,hi[0]-lo[0],facecolor='#db9c58'))
b.add_patch(Rectangle((rz.min(),62),rz.max()-rz.min(),R-62,facecolor='#9db7bf'))
b.axvline((rz.min()+rz.max())/2,ls='--',color='#466773',lw=1)
for z0,z1,g in [(lowerface,rz.min(),gaps[0]),(rz.max(),upperface,gaps[1])]:
 b.annotate('',xy=(z0,83),xytext=(z1,83),arrowprops={'arrowstyle':'<->'});b.text((z0+z1)/2,84,f'{g:.1f}',ha='center',fontsize=10)
b.text(28,64,'Rotor\n1.8 mm*',ha='center',fontsize=10)
b.text(25,74,'Pad',rotation=90,ha='center');b.text(31,74,'Pad',rotation=90,ha='center')
b.set(xlim=(23,33),ylim=(61,88),xlabel='Shaft-axis z (mm)',ylabel='Radial x (mm)',title='Axial section · nominal gaps (mm)')
fig.suptitle('Brake alignment audit · front 160 mm / A2 selected',fontsize=16)
fig.supxlabel('* Estimated CAD thickness and pad shape. Neither real fit nor setup clearances are verified.',fontsize=10)
fig.savefig(P/'alignment-audit.png',dpi=150);fig.savefig(P/'alignment-audit.svg');print(json.dumps(result))
