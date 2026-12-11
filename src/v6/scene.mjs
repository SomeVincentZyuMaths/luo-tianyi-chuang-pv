// The reverse of the sash, gathered velvet, piping, glass beads and hand-worked brass.
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import '../v5/scene.mjs';
import {T,fixed,cloth,sash,glazing,door,group,place,box,rod,panel,mould,section,top,bottom,writeScene}
  from '../v4/scene.mjs';

const loose=[];
fixed.traverse(m=>{if(m.isMesh && [15,18,19].includes(m.userData.kind)) loose.push(m);});
for(const m of loose)m.removeFromParent();
cloth.clear(); glazing.clear();
cloth.position.z=0;

function field(parent,cols,rows,point,coord,color,kind,part,flip=false){
  const pos=[],uv=[],ids=[];
  for(let j=0;j<=rows;j++) for(let i=0;i<=cols;i++){
    const u=i/cols,v=j/rows;
    pos.push(...point(u,v));uv.push(...coord(u,v));
    if(i<cols && j<rows){
      const a=j*(cols+1)+i,b=a+1,d=a+cols+1,c=d+1;
      ids.push(...(flip?[a,d,b,b,d,c]:[a,b,d,b,c,d]));
    }
  }
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  g.setAttribute('paintUV',new T.Float32BufferAttribute(uv,2));
  g.setIndex(ids);g.computeVertexNormals();
  return place(parent,g,[0,0,0],color,kind,0,part);
}
for(const side of [-1,1]){
  const part=side<0?2:3;
  function fall(u,v){
    const cinch=Math.exp(-(((v-.53)/.205)**2));
    const spread=(side<0?.70:.64)*(1-.43*cinch+.19*v*v);
    const phase=2*Math.PI*(4.35*u+.10*Math.sin(u*6.6+.48*side)+.16*Math.sin(3.7*v+2.5*u)
                  +.10*v*v*Math.sin(7.*u+side));
    const fold=Math.cos(phase)+.18*Math.cos(2*phase+.44);
    const x=side*(1.785-u*spread+.026*Math.sin(5.2*v+side)+.040*Math.sin(v*3.8)*cinch);
    const y=1.412-2.574*v-.048*Math.sin(Math.PI*u)**2*(1-v)**4
        +v**4*(.027*Math.cos(phase-.20)+.037*Math.sin(3.24*u+side))-.018*u;
    const z=-.48+(.079+.049*v-.025*cinch)*fold+.080*u+.050*v*v-.035*Math.sin(3.6*v+.6*u);
    return [x,y,z];
  }
  field(cloth,112,64,fall,(u,v)=>[u,v],side<0?0x40344f:0x39324f,3,part,side<0);
  // The lining returns around the free edge. Its slender profile stays visible against the sky.
  const edge=(u,v)=>{
    const p=fall(1.-u*.026,v);
    p[0]-=side*.005*Math.sin(Math.PI*u);p[2]-=.005+.006*Math.sin(Math.PI*u);
    return p;
  };
  field(cloth,5,64,edge,(u,v)=>[u,v],0x5e5261,20,part);
  const hem=(u,v)=>{const p=fall(u,.982+.018*v);p[2]-=.005;p[1]-=.002;return p;};
  field(cloth,112,3,hem,(u,v)=>[u,v],0x605161,20,part);
  // Two thin woven cords lie across the cinched, camera-facing cloth, then fall to a soft tassel.
  for(const dz of [-.004,.008]){
    const path=[];
    for(let i=0;i<=12;i++){
      const u=i/12;const p=fall(u,.525+.017*Math.sin(Math.PI*u));
      p[2]=-.626+.107*u+dz;p[1]+=.022*Math.cos(u*3.);
      path.push(new T.Vector3(...p));
    }
    const curve=new T.CatmullRomCurve3(path);
    place(fixed,new T.TubeGeometry(curve,32,.0065,8,false),[0,0,0],0x847168,21);
  }
  const end=fall(.04,.527),x=end[0],y=end[1],z=-.617;
  const tassel=new T.CatmullRomCurve3([new T.Vector3(x,y,z),new T.Vector3(x+side*.048,y-.107,z-.024),
    new T.Vector3(x+side*.028,y-.249,z+.013)]);
  place(fixed,new T.TubeGeometry(tassel,22,.006,8,false),[0,0,0],0x837267,21);
  const tip=tassel.getPoint(1);
  place(fixed,new T.LatheGeometry([[.006,.014],[.016,.005],[.013,-.012],[.020,-.032],[.024,-.090],
       [.016,-.095]].map(([a,b])=>new T.Vector2(a,b)),16),tip.toArray(),0x8c796b,21);
}
const divide=.018;
for(const [left,right,part] of [[-1.57,divide-.03,0],[divide+.021,1.521,1]]){
  function sheet(u,v){
    const x=left+(right-left)*u,y=bottom+.068+(top(x)-.063-bottom-.068)*v;
    const bow=.0038*Math.sin(Math.PI*u)*Math.sin(Math.PI*v);
    const wave=.0015*Math.sin(7*x+2*y)*Math.sin(3.3*y-x);
    return [x,y,.002+bow+wave];
  }
  field(glazing,48,32,sheet,(u,v)=>sheet(u,v).slice(0,2),0xffffff,10,part);
  const owner=part?sash:fixed;
  for(const z of [-.054,.054]){
    mould(owner,left,right,x=>[top(x)-.061,z],section(.019,.024,.004),0x6a585e,2);
    mould(owner,left,right,()=>[bottom+.063,z],section(.021,.023,.004),0x756160,2);
  }
}
// Rounded catch plate and slotted brass screws on the reverse of the moving stile.
const plate=place(sash,new T.CapsuleGeometry(.017,.119,6,12),[.023,-.145,-.052],0x907d61,5);
plate.scale.z=.33;
const hook=new T.CatmullRomCurve3([[.023,-.134,-.056],[.024,-.130,-.083],[.047,-.135,-.112],
  [.105,-.149,-.119],[.12,-.146,-.106]].map(p=>new T.Vector3(...p)));
place(sash,new T.TubeGeometry(hook,28,.0105,12,false),[0,0,0],0xa58c6a,5);
for(const y of [-.212,-.078]){
  const head=place(sash,new T.SphereGeometry(.007,12,8),[.023,y,-.061],0xbaa07c,5);
  head.scale.z=.44;
  const slot=box(sash,[.023,y,-.0643],[.009,.0014,.001],0x534449,2);
  slot.rotation.z=.48;
}
// The fixed leaf has a rebated stop and receives the lever in a separate, lightly bevelled keeper.
for(const [x,z] of [[-.020,-.064],[-.022,.045]]){
  box(fixed,[x,.035,z],[.010,2.32,.009],0x795f62,2);
}
const keeper=place(fixed,new T.CapsuleGeometry(.012,.053,5,12),[-.024,-.140,-.066],0x8c7765,5);
keeper.scale.z=.36;
for(const y of [-.164,-.116]){
  const pin=place(fixed,new T.SphereGeometry(.0039,10,6),[-.024,y,-.071],0xb79d75,5);
  pin.scale.z=.36;
}
// Welt around the bench cushion catches the narrow strip of warm light reflected off the floor.
const seam=new T.CatmullRomCurve3([[-2.16,-1.068,-2.086],[-2.12,-1.044,-2.051],
  [-1.88,-1.036,-2.042],[-1.42,-1.038,-2.053],[-.82,-1.036,-2.074],
  [-.59,-1.045,-2.088],[-.55,-1.071,-2.123]].map(p=>new T.Vector3(...p)));
place(fixed,new T.TubeGeometry(seam,52,.0075,8,false),[0,0,0],0xb89979,4);

// The old joinery comes into close focus on the return through the open window.
const doorWood=22, upholstery=23;
for(const m of [...door.children]){
  if(!m.isMesh || m.userData.kind!==2)continue;
  if(m.geometry.parameters.width===.68){m.removeFromParent();continue;}
  m.userData.kind=doorWood;
  // Leave a working clearance along the jamb and lintel after the door swings shut.
  m.scale.set(.982/.93,2.188/2.13,1);
  m.position.set(-.491,1.094,0);
}
function doorPanel(y,w,h){
  const x=-.491;
  const ring=(inset,z)=>[[x-w/2+inset,y-h/2+inset,z],[x+w/2-inset,y-h/2+inset,z],
                         [x+w/2-inset,y+h/2-inset,z],[x-w/2+inset,y+h/2-inset,z]];
  // Each section turns the corner in a mitre. The thin fillet casts a shadow into the recess.
  const steps=[[0,.036,0x947660],[.006,.044,0xb99776],[.013,.049,0xcfb394],[.021,.047,0xc6a989],
               [.030,.039,0xa68b74],[.037,.038,0xa58b75],[.052,.044,0xc5a98a]];
  for(let i=0;i<steps.length-1;i++){
    const [d,z,c]=steps[i],[next,nextZ]=steps[i+1];
    const a=ring(d,z),b=ring(next,nextZ);
    for(let j=0;j<4;j++){
      const k=(j+1)%4,axis=j%2;
      const poly=[a[j],a[k],b[k],b[j]];
      panel(door,poly,c,doorWood,poly.map(p=>[p[axis],p[1-axis]]));
    }
  }
  const inset=ring(.052,.044);
  panel(door,inset,0xcab091,doorWood,inset.map(p=>[p[1],p[0]+.46]));
}
doorPanel(1.56,.70,.83);
doorPanel(.55,.70,.72);
const escutcheon=place(door,new T.CapsuleGeometry(.018,.077,5,14),[-.825,.940,.040],0x987f69,5);
escutcheon.scale.z=.38;
place(door,new T.CircleGeometry(.005,16),[-.825,.907,.048],0x534754,7);
door.traverse(m=>{if(m.isMesh)m.userData.part=4;});

const cushion=group(fixed,[-1.89,-.828,-2.27]);
cushion.rotation.set(-.26,.05,.118);
function pillow(u,v,side){
  const a=2*u-1,b=2*v-1;
  const air=Math.sqrt(Math.max(0,(1-a*a)*(1-b*b)));
  const creases=.009*Math.exp(-(((a+.73)/.26)**2))*(.5+.5*Math.cos(b*19+a*9))*air
               +.007*Math.exp(-(((b-.71)/.32)**2))*(.5+.5*Math.sin(a*22-b*5))*air;
  return [.204*a*(1-.083*b**4)+.009*b,.183*b*(1-.074*a**4),side*(air*.087-creases)];
}
for(const side of [-1,1]){
  field(cushion,42,36,(u,v)=>pillow(u,v,side),(u,v)=>[u,v],0x9e8391,upholstery,0,side<0);
}
const edging=[];
for(let side=0;side<4;side++){
  for(let j=0;j<18;j++){
    const q=j/18,[u,v]=[[q,0],[1,q],[1-q,1],[0,1-q]][side];
    edging.push(new T.Vector3(...pillow(u,v,0)));
  }
}
const welt=new T.CatmullRomCurve3(edging,true);
place(cushion,new T.TubeGeometry(welt,100,.0034,7,true),[0,0,0],0x84727e,upholstery);
export {field};
if (import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) writeScene();
