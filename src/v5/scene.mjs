// Furnish both faces of the V4 set so the lens can travel through the working casement.
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {T, fixed, cloth, door, place, group, box, rod, panel, mould, section, top, bottom, writeScene}
  from '../v4/scene.mjs';

const plaster=12, shade=13, outside=14, grass=15, stone=16, slate=17, leaves=18, bark=19;
const front=.235, half=5.05, ground=-2.51, eave=2.66, inside=-.175;
for(const mesh of fixed.children){
  if(!mesh.isMesh || mesh.userData.kind!==0)continue;
  const p=mesh.geometry.attributes.position;
  for(let i=0;i<p.count;i++){
    p.setXY(i,Math.min(half,Math.max(-half,p.getX(i))),Math.min(eave,Math.max(ground,p.getY(i))));
  }
}
door.traverse(m=>{if(m.isMesh)m.userData.part=4;});
cloth.position.z=-.083;
function insidePanel(a,b,y0,y1){
  panel(fixed,[[b,y0,inside],[a,y0,inside],[a,y1,inside],[b,y1,inside]],0xb39a96,plaster);
}
insidePanel(-half,-1.595,-1.55,2.22);
insidePanel(1.595,half,-1.55,2.22);
insidePanel(-1.595,1.595,-1.55,bottom);
for(let i=0;i<44;i++){
  const a=-1.595+i*3.19/44, b=a+3.19/44;
  panel(fixed,[[b,top(b)-.02,inside],[a,top(a)-.02,inside],
    [a,2.22,inside],[b,2.22,inside]],0xb39a96,plaster);
}
for(const x of [-1.616,1.616])box(fixed,[x,-.012,-.163],[.080,2.31,.085],0x765b60);
mould(fixed,-1.66,1.66,x=>[top(x)+.007,-.163],section(.078,.080,.009),0x8d726c);
mould(fixed,-1.79,1.79,x=>[bottom-.035+.01*(x/1.79)**2,-.30],section(.080,.42,.011),0xb49478);
rod(fixed,[-1.99,1.463,-.424],[1.99,1.463,-.424],.019,0x9a8068,5);
for(const side of [-1,1]){
  for(let k=0;k<6;k++){
    const x=side*(1.84-.079*k);
    const ring=place(fixed,new T.TorusGeometry(.031,.0055,8,16),[x,1.451,-.424],0xa38a72,5);
    ring.rotation.y=Math.PI/2;
  }
}
box(fixed,[0,1.98,-1.57],[7.75,.085,3.14],0xae9996,plaster);
box(fixed,[0,-1.395,inside-.028],[7.70,.123,.060],0x9c8076);
// A pleated reading lamp appears when the camera turns back towards the glass.
const lamp=group(fixed,[2.32,.40,inside]);
rod(lamp,[0,0,-.01],[0,0,-.073],.088,0x917462,5);
rod(lamp,[0,-.03,-.055],[0,-.13,-.32],.019,0x977e6b,5);
rod(lamp,[0,-.13,-.32],[0,.092,-.32],.016,0xb49771,5);
const shadeGeom=new T.LatheGeometry(Array.from({length:6},(_,i)=>
  new T.Vector2([.17,.178,.166,.121,.077,.073][i],[.025,.034,.062,.19,.285,.292][i])),72);
const sp=shadeGeom.attributes.position;
for(let i=0;i<sp.count;i++){
  const x=sp.getX(i),z=sp.getZ(i),k=1+.021*Math.cos(24*Math.atan2(x,z));
  sp.setXYZ(i,x*k,sp.getY(i),z*k);
}
shadeGeom.computeVertexNormals();
place(lamp,shadeGeom,[0,-.02,-.32],0xffdfab,shade);
rod(lamp,[0,.003,-.32],[0,.013,-.32],.164,0xe5be8a,shade);
rod(lamp,[.08,.012,-.30],[.08,-.227,-.30],.0035,0xb79d7c,5);
place(lamp,new T.SphereGeometry(.013,12,8),[.08,-.238,-.30],0xb9a479,5);

// The eaves, end walls and chimney give the last pull-back a night silhouette.
for(const side of [-1,1]){
  const x=side*half;
  panel(fixed,[[x,ground,front],[x,ground,-4.89],[x,eave,-4.89],
    [x,3.56,-2.32],[x,eave,front]],0x30273b,outside);
}
panel(fixed,[[-half,ground,-4.89],[half,ground,-4.89],[half,eave,-4.89],[-half,eave,-4.89]],0x30263b,outside);
for(const [z0,y0,z1,y1] of [[.58,2.60,-2.32,3.59],[-2.32,3.59,-5.16,2.61]]){
  panel(fixed,[[-5.29,y0,z0],[5.29,y0,z0],[5.29,y1,z1],[-5.29,y1,z1]],0x45374c,slate);
  for(const x of [-5.29,5.29]){
    panel(fixed,[[x,y0,z0],[x,y1,z1],[x,y1-.135,z1],[x,y0-.135,z0]],0x46394b,outside);
  }
  for(let k=0;k<8;k++){
    const u=(k+.3)/8,z=z0+(z1-z0)*u,y=y0+(y1-y0)*u;
    box(fixed,[0,y+.006,z],[10.58,.014,.016],0x403449,outside);
  }
}
box(fixed,[0,2.57,.51],[10.60,.094,.15],0x382d3e,outside);
box(fixed,[0,3.59,-2.32],[10.62,.068,.14],0x574756,outside);
rod(fixed,[-5.3,2.582,.597],[5.3,2.582,.597],.034,0x584453,outside);
for(let i=-9;i<=9;i++)box(fixed,[i*.54,2.53,.36],[.060,.14,.35],0x443548,outside);
box(fixed,[0,ground+.215,front-.018],[10.18,.49,.16],0x594654,stone);
box(fixed,[0,ground+.472,front+.026],[10.20,.044,.124],0x594752,outside);
for(const sign of [-1,1]){
  box(fixed,[sign*(half-.015),ground+.215,-2.34],[.16,.49,5.14],0x504352,stone);
  box(fixed,[sign*(half+.015),ground+.472,-2.34],[.12,.044,5.14],0x564653,outside);
  box(fixed,[sign*(half-.055),-.02,front+.010],[.102,5.02,.056],0x443447,outside);
}
// A shutter in the unlit gable only comes into view on the final orbit.
box(fixed,[-half-.021,.19,-1.96],[.060,1.47,.88],0x403445,outside);
for(const z of [-2.398,-1.522])box(fixed,[-half-.060,.19,z],[.094,1.59,.064],0x5c4a57,outside);
for(let j=0;j<13;j++){
  const slat=box(fixed,[-half-.056,-.467+j*.111,-1.96],[.050,.077,.83],0x564652,outside);
  slat.rotation.z=-.23;
}
box(fixed,[-half-.080,-.595,-1.96],[.20,.080,1.04],0x66525d,outside);
box(fixed,[-2.87,3.42,-2.50],[.37,1.18,.43],0x443444,outside);
box(fixed,[-2.87,4.02,-2.50],[.46,.12,.52],0x503c4b,outside);
// Sparse silhouettes at actual distances create foreground parallax on the road.
let seed=89213;
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296;}
for(let i=0;i<125;i++){
  const z=2+rand()*30, side=rand()<.5?-1:1, x=side*(1.45+rand()*14);
  const base=-2.49, h=.16+rand()**2*.69, lean=(rand()-.34)*h*.70;
  for(let j=0;j<4;j++){
    const dx=(rand()-.5)*.21, dz=(rand()-.5)*.15, lift=h*(.52+.48*rand());
    const bend=lean+(rand()-.5)*.33, w=.011+.014*rand();
    const a=[x+dx,base,z+dz],b=[x+dx+bend*.31,base+lift*.57,z+dz+.04],c=[x+dx+bend,base+lift,z+dz+.13];
    panel(fixed,[[a[0]-w,a[1],a[2]],[a[0]+w,a[1],a[2]],[b[0]+w*.55,b[1],b[2]],c,
      [b[0]-w*.60,b[1],b[2]]],i%4?0x49394f:0x5e4856,grass);
  }
}
// Small wind-bent rowans stand beside the road. Leaves are folded paper-like
// quads in world space, so even their thin branches move at the proper parallax.
function rowan(x,z,height,spread){
  const tree=group(fixed,[x,ground,z]);
  tree.rotation.y=rand()*6.28;
  function branch(a,b,r0,r1){rod(tree,a,b,r0,0x4e3e4e,bark,r1);}
  branch([0,0,0],[.016*height,.49*height,.018*height],height*.012,height*.008);
  branch([.016*height,.49*height,.018*height],[-.055*height,.95*height,0],height*.008,height*.002);
  for(let k=0;k<14;k++){
    const u=k/14, phi=k*2.40+.48*rand(), y=height*(.24+.59*u);
    const reach=spread*(.44+.50*Math.sin(Math.PI*(u+.17)))*(.73+.38*rand());
    const dx=Math.cos(phi)*reach, dz=Math.sin(phi)*reach;
    const a=[-.024*height*u,y,.011*height],b=[dx*.53,y+.087*height,dz*.53];
    const tip=[dx,y+height*(.18+.043*rand()),dz];
    branch(a,b,height*.0055,height*.0033);
    branch(b,tip,height*.0033,height*.0015);
    for(let j=0;j<15;j++){
      const q=.32+.68*rand(), wobble=spread*(rand()-.5)*.44;
      const px=dx*q-Math.sin(phi)*wobble, pz=dz*q+Math.cos(phi)*wobble;
      const py=y+height*(q*.227+.079*(rand()-.5));
      const w=height*(.007+.011*rand()), h=height*(.014+.025*rand());
      panel(tree,[[px-w,py,pz],[px,py+h*.62,pz+w],[px+w,py+h,pz],
             [px+.28*w,py+.10*h,pz-w*.55]],j%5?0x49394d:0x62505e,leaves);
    }
  }
}
for(const tree of [[-6.12,3.65,4.20,1.22],[6.68,7.63,4.25,1.25],[-6.5,13.6,3.30,.88],
  [8.20,19.38,3.52,1.03],[-8.44,24.23,4.72,1.36],[4.75,30.17,3.36,1.17],
  [-4.20,35.62,2.75,.95],[9.30,42.59,4.07,1.18],[-9.30,47.69,4.11,1.08]])rowan(...tree);
if (import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) writeScene();
