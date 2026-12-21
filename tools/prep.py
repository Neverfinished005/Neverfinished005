"""One-time image prep (needs pillow, numpy, scipy, fonttools, brotli). Cuts the sky out of cave.jpg so it can move."""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
im=Image.open('tools/src/cave.jpg').convert('RGB'); a=np.asarray(im).astype(float)
lum=a[...,0]*.3+a[...,1]*.59+a[...,2]*.11
m=(lum>86)&(a[...,2]>a[...,0]+2); m[:150]=0; m[575:]=0; m[:,:250]=0; m[:,620:]=0
L,_=nd.label(nd.binary_closing(m)); k=nd.binary_fill_holes(L==L[300,470])
for x in range(250,620):                       # keep only the part above the mountains
    ys=np.where(k[:,x]&(lum[:,x]>124))[0]
    k[(ys.max()+1 if len(ys) else 0):,x]=False
k&=lum>96                                      # hanging rock stays in front
good=k&(lum>112); idx=nd.distance_transform_edt(~good,return_distances=False,return_indices=True); clean=a[idx[0],idx[1]]
X0,X1=250,630; tex=np.zeros((400,X1-X0,3),'uint8'); path=[]; prev=None
for y in range(150,550):
    xs=np.where(k[y])[0]
    if len(xs)<3:
        if y>160: tex[y-150]=tex[y-151]
        continue
    l,r=xs.min(),xs.max()
    if r-l>24: l+=7; r-=7                       # stay clear of the dark rock edge
    n=r-l+1
    for x in range(X0,X1):
        q=(x-l)%(2*n); q=q if q<n else 2*n-1-q
        tex[y-150,x-X0]=clean[y,l+q]
    edges=np.flatnonzero(np.diff(np.r_[0,k[y].astype(int),0]))
    for s,e in zip(edges[::2],edges[1::2]): path.append(f'M{s} {y}h{e-s}v1h{s-e}z')
for y in range(400):                           # rows too narrow to trust borrow the first good row
    if y<45: tex[y]=tex[45]
Image.fromarray(tex).save('tools/src/sky.jpg',quality=86)
open('tools/src/sky-path.txt','w').write(''.join(path))
