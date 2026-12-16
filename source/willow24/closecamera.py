"""Local camera fitting for one heavy-lidded expression. No imagery embedded."""
import numpy as np
from math import sin,cos,radians
def geometry(v):
 az,el,roll=map(radians,v[:3]);dist,f,x,z=v[3:]
 a=np.array((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
 u=np.array((cos(az),sin(az),0))
 w=np.cross(a,u)
 i=u*cos(roll)+w*sin(roll)
 j=w*cos(roll)-u*sin(roll)
 o=np.array([0.,-245.,275.8])+dist*a+x*i+z*j
 return o,np.stack((i,j,a),axis=1),f
pose=geometry([-35.5,26.9,23.3,125.,31.55,2.2,5.25])
