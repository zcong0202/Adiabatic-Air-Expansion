"""Photographic metrology. Pixel coordinates refer to the EXIF-oriented originals."""
from pathlib import Path
import sys, json
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage as nd
from scipy.optimize import least_squares, minimize
from scipy.spatial.distance import pdist
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

out = Path(__file__).resolve().parent
source = Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Downloads'
def read(num):
    return np.asarray(ImageOps.exif_transpose(Image.open(source/f'IMG_{num}.jpg')).convert('L'),float)

def aperture(image, seed, half, threshold):
    x,y=seed
    roi=image[y-half:y+half+1,x-half:x+half+1]
    labels,n=nd.label(roi>threshold)
    ids=np.arange(1,n+1)
    masses=nd.sum(np.ones_like(roi),labels,ids)
    candidates=ids[masses>70]
    def score(i):
        yy,xx=np.where(labels==i)
        return np.hypot(xx.mean()-half,yy.mean()-half)
    lab=min(candidates,key=score)
    mask=nd.binary_fill_holes(labels==lab)
    yy,xx=np.where(mask)
    return np.array([xx.mean()+x-half,yy.mean()+y-half]),np.c_[xx+x-half,yy+y-half]

img=read(5278)
seeds=[(1438,1900),(1316,2139),(1046,2149),(910,1927),(1032,1690),(1297,1677)]
theta=np.arange(6)*np.pi/3
unit=np.c_[np.cos(theta),np.sin(theta)]
def project(h,xy):
    xy=np.atleast_2d(xy)
    return (xy@h[:4].reshape(2,2).T+h[4:6])/(1+xy@h[6:])[:,None]
def inverse(h,xy):
    mat=np.vstack([np.c_[h[:4].reshape(2,2),h[4:6]],np.r_[h[6:],1]])
    pts=np.c_[xy,np.ones(len(xy))]@np.linalg.inv(mat).T
    return pts[:,:2]/pts[:,2,None]
def fit(threshold):
    features=[]
    angles_ring=np.linspace(0,2*np.pi,144,endpoint=False)
    circle=np.c_[np.cos(angles_ring),np.sin(angles_ring)]
    for sx,sy in seeds:
        # Fit the physical face rim, including the dark wall. Bright table alone
        # underestimates this hole. Exclude glare using clipped gradient scores.
        crop=img[sy-55:sy+56,sx-55:sx+56]
        grad=nd.gaussian_gradient_magnitude(crop,threshold/85)
        def score(parameters):
            x,y,rx,ry=parameters
            pts=circle*[rx,ry]+[55+x,55+y]
            strengths=nd.map_coordinates(grad,pts[:,::-1].T,order=1)
            return -np.mean(np.minimum(strengths,28))
        starts=[[x,y,r,r] for x in [-3,0,3] for y in [-5,0,4] for r in [30,33]]
        best=min((minimize(score,v,method='Nelder-Mead',bounds=[(-9,9),(-10,8),(28,35),(28,35)],options={'maxiter':110}) for v in starts),key=lambda o:o.fun)
        dx,dy,rx,ry=best.x
        centre=np.array([sx+dx,sy+dy])
        features.append((centre,centre+circle*[rx,ry]))
    centres=np.array([f[0] for f in features])
    h=least_squares(lambda h:(project(h,unit)-centres).ravel(),[265,0,0,265,*centres.mean(0),0,0]).x
    # Trace the outside transition from dark rim to light table on unobstructed sectors.
    angles=np.deg2rad(np.arange(-160,135,.25))
    r=np.linspace(3.42,3.85,210)
    xy=np.stack([np.cos(angles),np.sin(angles)],1)[:,None,:]*r[None,:,None]
    pix=project(h,xy.reshape(-1,2))
    profiles=nd.map_coordinates(img,[pix[:,1],pix[:,0]],order=1).reshape(len(angles),-1)
    sm=nd.gaussian_filter1d(profiles,1.4,axis=1)
    delta=np.gradient(sm,axis=1)
    edge=delta.argmax(1)
    valid=(delta.max(1)>8)&(sm[:,-8:].mean(1)>100)&(edge>3)&(edge<len(r)-4)
    # Scalloped rotor: use peak radii within small angular bins. High percentile of all
    # accepted radii gives the outside diameter; sweep percentile in sensitivity check.
    rv=r[edge[valid]]
    # Refine the projective terms using the outer rim. Tiny centre errors in the
    # inner hexagon alone amplify when extrapolated to the 160 mm circumference.
    edgepoints=pix.reshape(len(angles),len(r),2)[valid,edge[valid]]
    groups=(np.rad2deg(angles[valid])+160)//10
    tipmask=np.zeros(len(rv),bool)
    for group in np.unique(groups):
        within=groups==group
        tipmask |= within & (rv>=np.percentile(rv[within],80)) & (rv<=np.percentile(rv[within],95))
    tips=edgepoints[tipmask]
    def errors(params):
        mapped=inverse(params[:8],tips)
        return np.r_[(project(params[:8],unit)-centres).ravel(),(np.linalg.norm(mapped,axis=1)-params[8])*65]
    joint=least_squares(errors,np.r_[h,np.percentile(rv,95)],loss='soft_l1').x
    h=joint[:8]
    scale=80/joint[8]
    rv=np.linalg.norm(inverse(h,edgepoints),axis=1)
    diam=[]
    for _,points in features:
        flat=inverse(h,points)*scale
        widths=np.ptp(flat,axis=0)
        diam.append(widths.tolist())
    return h,centres,scale,np.array(diam),rv,pix.reshape(len(angles),len(r),2)[valid,edge[valid]],features
h,c,scale,d,rv,edges,features=fit(110)
print('scale',scale,'pcd',2*scale,'diameters xy',d,'edge quantiles',np.percentile(rv,[10,50,90,95,99]),'rms px',np.sqrt(np.mean((project(h,unit)-c)**2)))
# Aperture major width from second moment in pixel space. A deep oblique through-hole
# reveals only the common opening. Report as a projected aperture, never a thread OD.
brackets={5280:[(644,1780),(1819,2255)],5281:[(795,1445),(1533,2330)]}
br_results={}
fig,axes=plt.subplots(2,2,figsize=(11,10))
ax=axes[0,0];ax.imshow(img[850:3030:3,::3],cmap='gray',extent=(0,2268,3030,850))
ax.plot(edges[::6,0],edges[::6,1],'.',ms=2,color='lime');ax.scatter(c[:,0],c[:,1],facecolors='none',edgecolors='cyan',s=65)
ax.set_title('5278   Rotor holes and accepted rim edges')
for ax,(num,pair) in zip([axes[0,1],axes[1,0]],brackets.items()):
    im=read(num);fs=[aperture(im,s,85,80) for s in pair]
    ctr=np.array([v[0] for v in fs]);length=pdist(ctr)[0];u=(ctr[1]-ctr[0])/length
    # Separate part from table near the bracket. Project outline onto hole-centre axis.
    y0=950 if num==5281 else 1270;y1=2750
    dark=im[y0:y1]<45
    lab,n=nd.label(dark);id=np.argmax(np.bincount(lab.ravel())[1:])+1
    if not id:id=np.argmax(np.bincount(lab.ravel())[1:])+1
    yy,xx=np.where(lab==id);outline=np.c_[xx,yy+y0]
    longitudinal=(outline-ctr[0])@u
    br_results[str(num)]={'pitch_px':length,'longitudinal_span_mm_at_51mm_scale':np.ptp(longitudinal)*51/length,
      'extensions_past_centres_mm':[-longitudinal.min()*51/length,(longitudinal.max()-length)*51/length],
      'visible_aperture_longitudinal_mm':[np.ptp(points@u)*51/length for _,points in fs]}
    ax.imshow(im[y0:y1:3,::3],cmap='gray',extent=(0,2268,y1,y0));ax.plot(*ctr.T,'o-',ms=4,color='cyan');ax.set_title(f'{num}   IS hole centres / 51 mm reference')
im=read(5282);ax=axes[1,1];ax.imshow(im[450:1450:2,790:2580:2],cmap='gray',extent=(790,2580,1450,450));ax.set_title('5282   Caliper ears and pad edges')
# Hand-labelled lateral limits on the oblique image. Use local pitch only along the ear line.
ears=np.array([[1048,891],[2359,1010]]);u=(ears[1]-ears[0])/pdist(ears)[0]
pad_ends=np.array([[1610,1164],[2050,1190]])
ax.plot(*ears.T,'o--',color='cyan',ms=4);ax.plot(*pad_ends.T,'o-',color='orange',ms=4)
width=(pad_ends[1]-pad_ends[0])@u*74.17/pdist(ears)[0]
for ax in axes.ravel(): ax.set_axis_off()
fig.tight_layout();fig.savefig(out/'photometry.jpg',dpi=145)
# For each inward-facing mounting lug, sample the bright centre void to metal
# transition. Select its nearest supported edge in a narrow fan about the bolt.
lugs=[]
for a in theta:
    ang=a+np.deg2rad(np.linspace(-8,8,33))
    radius=np.linspace(14,19,100)
    points=np.stack([np.cos(ang),np.sin(ang)],axis=1)[:,None,:]*radius[None,:,None]/scale
    pix=project(h,points.reshape(-1,2))
    intens=nd.map_coordinates(img,pix[:,::-1].T,order=1).reshape(len(ang),-1)
    grad=np.abs(np.gradient(nd.gaussian_filter1d(intens,1.2,axis=1),axis=1))
    loc=grad.argmax(1);good=(grad.max(1)>3)&(loc>2)&(loc<len(radius)-4)
    lugs.append(float(np.percentile(radius[loc[good]],15)) if good.any() else None)
print('lug inner radii',lugs)
runs=[fit(t) for t in [85,110,135]]
sens=[160/np.percentile(f[4],q) for f in runs for q in [90,95,99]]
hole_sizes=[v for f in runs for v in f[3].ravel()]
result={'inner_lug_radius_estimates_mm':lugs,'pcd_fit_variants_mm':[2*f[2] for f in runs],'rotor_PCD_mm':2*scale,'OD_reference_mm':160,'PCD_threshold_percentile_sensitivity_mm':[min(sens),max(sens)],'visible_hole_widths_mm':d.tolist(),'all_visible_widths_threshold_range_mm':[min(hole_sizes),max(hole_sizes)],'inner_centres_px':c.tolist(),'bracket':br_results,'caliper_visible_pad_length_projection_mm':width}
(out/'measurements.json').write_text(json.dumps(result,indent=2))
print(result)
