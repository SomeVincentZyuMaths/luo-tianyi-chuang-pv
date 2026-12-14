// Independent tabletop and broken-pane sets. Coordinates are in metres.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {T} from '../v4/scene.mjs';

const work=path.resolve(process.argv[2]);
const {RoundedBoxGeometry}=await import(pathToFileURL(path.join(work,'deps/node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js')));
export {RoundedBoxGeometry};
const tau=2*Math.PI;
const wood=0, chart=1, paper=2, brass=3, dial=4, ink=5, garnet=6, canvas=7, leather=8,
      thread=9, shadow=10, plaster=11, pencil=12, lens=13;
const pane=40, bevel=41, fracture=42;
const v3=coords=>new T.Vector3(...coords);

function mesh(owner,geometry,at,kind,color) {
  const m=new T.Mesh(geometry);
  m.position.set(...at); m.userData={kind,color};owner.add(m);
  return m;
}
function group(owner,position) {
  const g=new T.Group();g.position.set(...position);owner.add(g);return g;
}
function block(owner,at,size,r,kind,color) {
  return mesh(owner,new RoundedBoxGeometry(...size,3,r),at,kind,color);
}
function lathe(owner,at,profile,kind,color,segments=96) {
  return mesh(owner,new T.LatheGeometry(profile.map(([r,y])=>new T.Vector2(r,y)),segments),at,kind,color);
}
function cord(owner,points,r,kind,color,closed=false) {
  const line=new T.CatmullRomCurve3(points.map(v3),closed);
  return mesh(owner,new T.TubeGeometry(line,Math.max(12,points.length*5),r,7,closed),[0,0,0],kind,color);
}
function cylinder(owner,a,b,r0,r1,kind,color,segments=16) {
  const delta=v3(b).sub(v3(a));
  const m=mesh(owner,new T.CylinderGeometry(r1,r0,delta.length(),segments),
    v3(a).lerp(v3(b),.5).toArray(),kind,color);
  m.quaternion.setFromUnitVectors(v3([0,1,0]),delta.normalize());return m;
}
function patch(owner,nx,ny,fn,kind,color) {
  const xyz=[],tex=[],idx=[];
  for(let j=0;j<=ny;j++) for(let i=0;i<=nx;i++){
    const u=i/nx,v=j/ny;xyz.push(...fn(u,v));tex.push(u,v);
    if(i<nx && j<ny){const a=j*(nx+1)+i;idx.push(a,a+nx+1,a+1,a+1,a+nx+1,a+nx+2);}
  }
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
  g.setAttribute('uv',new T.Float32BufferAttribute(tex,2));g.setIndex(idx);g.computeVertexNormals();
  return mesh(owner,g,[0,0,0],kind,color);
}

function travelBag(desk) {
  const bag=group(desk,[-.68,.009,-.47]);bag.rotation.y=.19;bag.rotation.z=-.025;
  const body=block(bag,[0,.191,0],[.647,.380,.232],.068,canvas,0x485650);
  const shell=body.geometry.attributes.position;
  for(let i=0;i<shell.count;i++){
    const x=shell.getX(i),y=shell.getY(i),z=shell.getZ(i);
    const puff=Math.cos(y*7.1)*Math.cos(x*4.4);
    const wrinkle=Math.sin(24*x+11*y)*Math.exp(-(((y+.125)/.079)**2));
    shell.setXYZ(i,x*(1+.023*Math.cos(y*10.5)),y-.015*Math.cos(x*6.1)*(y+.190),
      z*(.96+.13*puff+.061*wrinkle));
  }
  body.geometry.computeVertexNormals();
  block(bag,[0,.165,.092],[.603,.244,.104],.044,canvas,0x48594f);
  const flap=(u,v)=>{
    const a=2*u-1, drop=.236*v;
    return [.311*a*(1-.085*v**5),.399-drop-.019*a*a-.026*(1-a*a)*v**5+.007*Math.sin(5*u-.4),
      -.026+.185*Math.sin(Math.min(1,v/.49)*Math.PI/2)-.011*a*a+.009*Math.sin(6*u+3*v)
      +.006*Math.sin(15*u+4*v)*Math.exp(-(((v-.83)/.24)**2))];
  };
  patch(bag,40,24,flap,canvas,0x536554);
  const piping=[];
  for(let i=0;i<=18;i++)piping.push(flap(0,i/18));
  for(let i=1;i<=64;i++)piping.push(flap(i/64,1));
  for(let i=17;i>=0;i--)piping.push(flap(1,i/18));
  cord(bag,piping,.0037,leather,0x4c4339);
  for(const x of [-.19,.19]){
    const strap=block(bag,[x,.187,.165],[.042,.189,.014],.006,leather,0x614632);
    strap.rotation.x=-.055;
    const y=.175,z=.179;
    cord(bag,[[x-.026,y+.021,z],[x+.026,y+.021,z],[x+.028,y+.014,z],
      [x+.028,y-.018,z],[x+.021,y-.022,z],[x-.023,y-.022,z],[x-.028,y-.016,z],
      [x-.028,y+.016,z]],.0037,brass,0xb79a65,true);
    cylinder(bag,[x,y-.020,z+.004],[x+.003,y+.015,z+.007],.0028,.0022,brass,0xc1a06b);
    for(const side of [-1,1]){
      for(let i=0;i<10;i++){
        const py=.114+i*.015;
        cylinder(bag,[x+.015*side,py,.174],[x+.015*side,py+.007,.174],.0008,.0008,thread,0xa9987b,5);
      }
    }
  }
  cord(bag,[[-.113,.377,-.014],[-.097,.423,-.009],[-.042,.439,.004],
       [.062,.438,.005],[.099,.424,-.010],[.114,.377,-.017]],.014,leather,0x5c453b);
  for(const s of [-1,1]){
    const seam=[[.308,.084,.080],[.324,.123,.036],[.328,.258,.042],[.309,.319,.044],
      [.295,.348,.016],[.276,.342,-.050],[.305,.146,-.091],[.289,.063,-.065]].map(([x,y,z])=>[s*x,y,z]);
    cord(bag,seam,.0041,leather,0x584a3d,true);
    const eye=mesh(bag,new T.TorusGeometry(.022,.004,8,28),[s*.322,.294,.005],brass,0xa48b61);
    eye.rotation.y=Math.PI/2;
  }
  // The shoulder strap has two stitched edges and rests on the desk under its own weight.
  const path=new T.CatmullRomCurve3([[.322,.30,.003],[.392,.18,-.005],[.434,.038,.046],
      [.446,.005,.156],[.453,.006,.245],[.423,.006,.292],[.352,.007,.260],
      [.288,.023,.210],[.244,.077,.137]].map(v3));
  function ribbon(u,v){
    const point=path.getPointAt(v), tangent=path.getTangentAt(v);
    const side=new T.Vector3(-tangent.z,0,tangent.x).normalize();
    const twist=Math.min(1,point.y*4.);
    point.addScaledVector(side,(u-.5)*.037*(1-.47*twist));
    point.y+=(u-.5)*.027*twist+.002*Math.sin(u*Math.PI);
    return point.toArray();
  }
  patch(bag,4,74,ribbon,leather,0x735840);
  for(const u of [.09,.91])cord(bag,Array.from({length:37},(_,j)=>ribbon(u,j/36)),.0012,thread,0xa18b67);
}

function mapHeight(u,v) {
  const panels=[0,.009,.002,.037,.003,.010,.001], x=Math.min(5.999999,u*6),i=Math.floor(x),f=x-i;
  const folds=panels[i]*(1-f)+panels[i+1]*f;
  const cross=.012*Math.abs(2*v-1);
  return .012+folds*(.62+.38*Math.cos(2.7*v-.40))+cross
      +.004*(1+Math.sin(4.8*u+2.3*v))+.009*(1+.72*Math.sin(1.9+u*4))*Math.pow(2*v-1,6);
}
function survey(desk) {
  const leaf=group(desk,[.028,0,.096]);leaf.rotation.y=-.102;
  for(let i=0;i<3;i++){
    const loose=block(leaf,[.020*i,.003+i*.002,-.010*i],[1.40-i*.022,.0025,.738-i*.012],.0012,paper,0xcab895);
    loose.rotation.y=.016*(i-1);
  }
  const page=(u,v)=>{
    const x=(u-.5)*1.47+.008*Math.sin(v*3.5)*Math.pow(2*u-1,6);
    const z=(v-.5)*.795+.004*Math.sin(9*u)*Math.pow(2*v-1,6);
    const wx=.028+Math.cos(-.102)*x+Math.sin(-.102)*z, wz=.096-Math.sin(-.102)*x+Math.cos(-.102)*z;
    const s=Math.min(1,Math.max(0,(Math.hypot(wx-.415,wz+.118)-.152)/.082));
    const pressure=s*s*(3-2*s);
    return [x,.021+(mapHeight(u,v)-.021)*pressure,z];
  };
  // Shared UVs continue across physically folded panels.
  patch(leaf,96,42,page,chart,0xf0ddb2);
}

function compass(desk,lenses) {
  const center=[.415,.0214,-.118], scale=1.08;
  const housing=group(desk,center);housing.scale.setScalar(scale);housing.rotation.y=-.21;
  lathe(housing,[0,0,0],[[0,0],[.112,0],[.127,.006],[.134,.013],[.135,.024],
      [.134,.046],[.127,.050],[.123,.053],[.116,.048],[.114,.042],[0,.042]],brass,0xad8a59);
  lathe(housing,[0,0,0],[[.132,.017],[.137,.0185],[.137,.0235],[.132,.025]],brass,0x97774e);
  lathe(housing,[0,0,0],[[.116,.046],[.118,.047],[.118,.051],[.115,.052],[.113,.048]],brass,0xe2bf79);
  for(let i=0;i<72;i++){
    const a=tau*i/72,x=Math.cos(a),z=Math.sin(a);
    cylinder(housing,[.134*x,.025,.134*z],[.135*x,.036,.135*z],.0010,.00065,brass,0xc0a16d,5);
  }
  const face=mesh(housing,new T.CircleGeometry(.116,120),[0,.044,0],dial,0xddd6b8);face.rotation.x=-Math.PI/2;
  const needle=(north,kind,color)=>{
    const tip=north?-.095:.085,w=.018;
    const pts=[[-w,.052,0],[0,.065,-.001],[0,.055,tip],[w,.052,0],[0,.065,-.001],[0,.055,tip]];
    const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pts.flat(),3));
    geo.computeVertexNormals();const m=mesh(housing,geo,[0,0,0],kind,color);m.rotation.y=-.48;
  };
  needle(true,ink,0x345557);needle(false,garnet,0xa26751);
  lathe(housing,[0,.061,0],[[0,0],[.007,0],[.008,.003],[.006,.006],[0,.007]],brass,0xd4bb85,32);
  cylinder(housing,[0,.027,-.132],[0,.027,-.162],.014,.010,brass,0xb39866);
  const ring=mesh(housing,new T.TorusGeometry(.032,.0052,9,56),[0,.029,-.185],brass,0xc4aa76);
  ring.rotation.x=Math.PI*.46;
  if (!lenses) return;
  const glass=group(lenses,center);glass.scale.setScalar(scale);
  lathe(glass,[0,0,0],[[0,.071],[.035,.0704],[.070,.0688],[.101,.065],[.115,.060]],
        lens,0x8aada4);
}

function deskSet(desk,lenses) {
  for(let i=0;i<5;i++){
    const plank=block(desk,[0,-.045,-.80+i*.355],[6.22,.094,.355],.0038,wood,
      [0x806146,0x795740,0x846149,0x775941,0x84634b][i]);
    plank.userData.grain=i;
  }
  block(desk,[0,-.125,.77],[6.24,.133,.060],.010,wood,0x624835);
  block(desk,[0,.88,-1.04],[8.40,2.36,.10],.010,plaster,0xa79a8b);
  block(desk,[0,.245,-.968],[8.40,.53,.05],.010,wood,0x685249);
  block(desk,[0,.51,-.933],[8.44,.029,.052],.007,wood,0x937557);
  for(let i=-11;i<=11;i++) block(desk,[i*.36,.248,-.937],[.018,.494,.019],.005,wood,0x7c6453);
  block(desk,[0,-.86,0],[10,.08,8],.010,wood,0x54453f);
  travelBag(desk);survey(desk);compass(desk,lenses);
  const a=[.452,.011,.571],b=[.871,.011,.530],c=[.908,.011,.526],d=[.917,.011,.525];
  cylinder(desk,a,b,.009,.009,pencil,0x385c58,6);
  cylinder(desk,b,c,.009,.0019,wood,0xd6b989,6);
  cylinder(desk,c,d,.0019,.0001,ink,0x454044,6);
}

function randomStream(seed) {
  return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
}

// Concentric fractures share corners and a common impact site. Individual leaves retain
// a polished skin, a rounded bevel and a rough fracture wall on both sides of the sheet.
function brokenPane(far,near) {
  const random=randomStream(4776281), count=16;
  const angles=Array.from({length:count},(_,i)=>tau*(i+.38*(random()-.5))/count);
  const rings=[.34,.82,1.53,2.69].map((radius,ring)=>angles.map(a=>{
    const theta=a+.105*(random()-.5)+(ring===1?.092:ring===2?-.042:0);
    const r=radius*(.88+.26*random());
    return [Math.cos(theta)*r*1.38+.10,Math.sin(theta)*r-.035];
  }));
  function shard(points,row,sector){
    const mx=points.reduce((s,p)=>s+p[0],0)/points.length, my=points.reduce((s,p)=>s+p[1],0)/points.length;
    const gap=(row===0?.17:.075)+random()*.12;
    const corners=points.map(([x,y])=>[(x-mx)*(1-gap),(y-my)*(1-gap)]);
    const poly=[];
    for(let i=0;i<corners.length;i++){
      const a=corners[i],b=corners[(i+1)%corners.length];
      const dx=b[0]-a[0],dy=b[1]-a[1];
      const curvature=(random()-.47)*.087, kink=(random()-.5)*.020;
      for(const q of [0,.23,.52,.79]){
        const curve=Math.sin(Math.PI*q)*(curvature+kink*Math.sin(6*q));
        poly.push([a[0]+q*dx-dy*curve,a[1]+q*dy+dx*curve]);
      }
    }
    const distal=(sector+row*2)%4===0;
    const z=distal?1.08+random()*.84:-.38+random()*.87;
    const owner=distal?far:near;
    const object=group(owner,[mx*(1.07+.12*random()),my*(1.06+.13*random())+.22,z]);
    object.rotation.set((random()-.49)*1.18,(random()-.50)*1.55,(random()-.5)*.27);
    const t=.009+.008*random(), center=[0,0], seed=random();
    const skins=[[],[],[]], coords=[[],[],[]], distances=[[],[],[]];
    const inset=poly.map(p=>p.map(x=>x*.979));
    function tri(type,a,b,c,depths,edges) {
      const tab=[a,b,c];
      for(let k=0;k<3;k++){
        skins[type].push(...tab[k],depths[k]);coords[type].push(...tab[k]);distances[type].push(edges[k]);
      }
    }
    for(let i=0;i<poly.length;i++){
      const j=(i+1)%poly.length,a=poly[i],b=poly[j],ai=inset[i],bi=inset[j];
      const width=Math.abs(ai[0]*bi[1]-ai[1]*bi[0])/Math.max(.001,Math.hypot(ai[0]-bi[0],ai[1]-bi[1]));
      for(const sign of [-1,1]){
        tri(0,center,ai,bi,[sign*t,sign*t,sign*t],[width,0,0]);
        tri(1,ai,a,b,[sign*t,sign*t*.66,sign*t*.66],[0,0,0]);
        tri(1,ai,b,bi,[sign*t,sign*t*.66,sign*t],[0,0,0]);
      }
      tri(2,a,b,a,[-t*.66,-t*.66,t*.66],[0,0,0]);
      tri(2,b,b,a,[-t*.66,t*.66,t*.66],[0,0,0]);
    }
    for(let k=0;k<3;k++){
      const geo=new T.BufferGeometry();
      geo.setAttribute('position',new T.Float32BufferAttribute(skins[k],3));
      geo.setAttribute('uv',new T.Float32BufferAttribute(coords[k],2));
      geo.setAttribute('edge',new T.Float32BufferAttribute(distances[k],1));geo.computeVertexNormals();
      const m=mesh(object,geo,[0,0,0],[pane,bevel,fracture][k],0xadc5d0);
      m.userData.seed=seed;
    }
  }
  for(let j=0;j<3;j++) for(let i=0;i<count;i++){
    if((j===0 && [0,3,6,7,12,15].includes(i)) || (j===1 && i===10))continue;
    const k=(i+1)%count, p=[rings[j][i],rings[j+1][i],rings[j+1][k],rings[j][k]];
    if((i+2*j)%4===1){shard([p[0],p[1],p[2]],j,i);shard([p[0],p[2],p[3]],j,i);}
    else shard(p,j,i);
  }
}

export function buildInserts() {
  const desk=new T.Group(), lenses=new T.Group(), far=new T.Group(), near=new T.Group();
  deskSet(desk,lenses);brokenPane(far,near);
  writeSets('inserts',{desk,lenses,far,near});
}

export {mesh,group,block,lathe,cord,cylinder,patch,survey,compass};
export function writeSets(filename,groups) {
  const ranges={},buffers=[];let count=0;
  for(const [name,root] of Object.entries(groups)){
    const first=count,data=[];root.updateMatrixWorld(true);
    root.traverse(m=>{
      if(!m.isMesh)return;
      const g=m.geometry,{position,normal,uv,edge}=g.attributes,ix=g.index;
      const {color,kind,seed=0}=m.userData;
      const rgb=[color>>16&255,color>>8&255,color&255].map(v=>v/255);
      const norm=new T.Matrix3().getNormalMatrix(m.matrixWorld), pivot=new T.Vector3();
      m.getWorldPosition(pivot);
      const p=new T.Vector3(),n=new T.Vector3();
      for(let i=0;i<(ix?ix.count:position.count);i++){
        const j=ix?ix.getX(i):i;
        p.fromBufferAttribute(position,j).applyMatrix4(m.matrixWorld);
        n.fromBufferAttribute(normal,j).applyMatrix3(norm).normalize();
        data.push(p.x,p.y,p.z,n.x,n.y,n.z,...rgb,uv?uv.getX(j):0,uv?uv.getY(j):0,
          kind,pivot.x,pivot.y,pivot.z,seed,edge?edge.getX(j):0);
        count++;
      }
    });
    ranges[name]=[first,count-first];buffers.push(Buffer.from(new Float32Array(data).buffer));
  }
  fs.writeFileSync(path.join(work,filename+'.bin'),Buffer.concat(buffers));
  fs.writeFileSync(path.join(work,filename+'.json'),JSON.stringify(ranges));
}
