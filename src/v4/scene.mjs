// A street-facing casement and the lamplit room behind it. All surfaces are built here.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const work = path.resolve(process.argv[2]);
const T = await import(pathToFileURL(path.join(work, 'deps/node_modules/three/build/three.module.js')));
const vec = a => new T.Vector3(...a);
const fixed = new T.Group(), cloth = new T.Group(), sash = new T.Group(), glazing = new T.Group();
const hinge = [1.558, 0, 0.015];
const [WALL, PLASTER, WOOD, LINEN, FABRIC, METAL, CHART, PAPER, SILL, HALL, GLASS, SPRUCE] =
  Array.from({length: 12}, (_, i) => i);
const top = x => 1.27 - 0.164 * (x / 1.65) ** 2;
const bottom = -1.155;

function place(parent, geo, at, color, kind, grain = 1, part = 0) {
  const m = new T.Mesh(geo);
  m.position.set(...at);
  m.userData = {color, kind, grain, part};
  parent.add(m);
  return m;
}
function group(parent, at) {
  const g = new T.Group();
  g.position.set(...at);
  parent.add(g);
  return g;
}
function box(parent, at, size, color, kind = WOOD, grain = size.indexOf(Math.max(...size))) {
  return place(parent, new T.BoxGeometry(...size), at, color, kind, grain);
}
function rod(parent, a, b, r, color, kind = WOOD, r2 = r) {
  const start = vec(a), end = vec(b), dir = end.clone().sub(start);
  const m = place(parent, new T.CylinderGeometry(r2, r, dir.length(), 12),
    start.lerp(end, 0.5).toArray(), color, kind);
  m.quaternion.setFromUnitVectors(vec([0, 1, 0]), dir.normalize());
  return m;
}
function panel(parent, points, color, kind, uv = null, part = 0) {
  const p = [], st = [];
  for (let j = 1; j < points.length - 1; j++) for (const k of [0, j, j + 1]) {
    p.push(...points[k]);
    if (uv) st.push(...uv[k]);
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(p, 3));
  if (uv) g.setAttribute('paintUV', new T.Float32BufferAttribute(st, 2));
  g.computeVertexNormals();
  return place(parent, g, [0, 0, 0], color, kind, 0, part);
}
// Each cross-section is (height, depth). Coordinates along the timber follow the arch.
function mould(parent, left, right, center, profile, color, kind = WOOD, steps = 32) {
  const p = [], st = [];
  const ring = x => {
    const [y, z] = center(x);
    return profile.map(([dy, dz]) => [x, y + dy, z + dz]);
  };
  let a = ring(left);
  let arc = 0;
  for (let i = 1; i <= steps; i++) {
    const x = left + (right - left) * i / steps, b = ring(x);
    const length = vec(b[0]).distanceTo(vec(a[0]));
    let across = 0;
    for (let j = 0; j < a.length; j++) {
      const k = (j + 1) % a.length, width = vec(a[j]).distanceTo(vec(a[k]));
      const corners = [a[j], b[j], b[k], a[k]];
      const uvs = [[arc,across],[arc+length,across],[arc+length,across+width],[arc,across+width]];
      for (const n of [0,1,2,0,2,3]) {p.push(...corners[n]); st.push(...uvs[n]);}
      across += width;
    }
    arc += length;
    a = b;
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(p,3));
  g.setAttribute('paintUV', new T.Float32BufferAttribute(st,2));
  g.computeVertexNormals();
  place(parent,g,[0,0,0],color,kind,0);
  panel(parent,ring(left),color,kind);
  panel(parent,ring(right).reverse(),color,kind);
}
function section(h, d, bevel) {
  return [[-h/2,-d/2],[-h/2,d/2-bevel],[-h/2+bevel,d/2],[h/2-bevel,d/2],
    [h/2,d/2-bevel],[h/2,-d/2]];
}
function wallPanel(x0,x1,y0,y1,z,color,kind) {
  panel(fixed,[[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]],color,kind);
}
function extrude(parent, shape, at, depth, bevel, color, kind) {
  const geo = new T.ExtrudeGeometry(shape,{depth,bevelEnabled:bevel>0,bevelSize:bevel,
    bevelThickness:bevel,bevelSegments:3,curveSegments:18});
  return place(parent,geo,at,color,kind);
}
function rounded(x,y,w,h,r) {
  const s = new T.Shape();
  s.moveTo(x+r,y); s.lineTo(x+w-r,y); s.quadraticCurveTo(x+w,y,x+w,y+r);
  s.lineTo(x+w,y+h-r); s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);
  s.lineTo(x+r,y+h); s.quadraticCurveTo(x,y+h,x,y+h-r);
  s.lineTo(x,y+r); s.quadraticCurveTo(x,y,x+r,y); return s;
}

// The entire night field is one plaster wall around a real aperture, recessed by 36 cm.
const edge = 1.65, front = 0.235;
wallPanel(-20,-edge,-12,12,front,0x31273e,WALL);
wallPanel(edge,20,-12,12,front,0x31273e,WALL);
wallPanel(-edge,edge,-12,bottom-.045,front,0x31273e,WALL);
for (let i=0;i<44;i++) {
  const a=-edge+2*edge*i/44, b=-edge+2*edge*(i+1)/44;
  panel(fixed,[[a,top(a)+.055,front],[b,top(b)+.055,front],[b,12,front],[a,12,front]],0x31273e,WALL);
  panel(fixed,[[a,top(a)+.055,front],[a,top(a)-.023,-.15],
    [b,top(b)-.023,-.15],[b,top(b)+.055,front]],0x79616a,PLASTER);
}
for (const side of [-1,1]) {
  const x=side*edge;
  const p=[[x,bottom-.045,front],[x,top(x)+.055,front],
    [x-side*.058,top(x)-.03,-.15],[x-side*.058,bottom,-.15]];
  panel(fixed,side<0?p:p.reverse(),0x68505e,PLASTER);
  box(fixed,[x+side*.030,-.01,front+.011],[.054,2.30,.037],0x493848);
  box(fixed,[side*1.601,-.015,-.028],[.074,2.30,.105],0x664d50);
}
mould(fixed,-1.739,1.739,x=>[top(x)+.081,front+.006],section(.093,.083,.012),0x483748);
mould(fixed,-1.625,1.625,x=>[top(x)-.018,-.022],section(.062,.125,.009),0x735858);
mould(fixed,-1.63,1.63,()=>[bottom-.005,-.015],section(.079,.129,.007),0x6f5357);
// A deep, thin sill. Its two eased ends recede against the wall.
const sillCenter=x=>[bottom-.058+.019*(x/1.83)**2, -.113*Math.pow(Math.abs(x)/1.83,8)];
mould(fixed,-1.84,1.84,sillCenter,[[-.059,-.21],[-.059,.41],[-.042,.50],[-.014,.529],
  [.006,.521],[.041,.38],[.055,-.21]],0x967564,SILL,56);
mould(fixed,-1.73,1.73,x=>[bottom-.145+.016*(x/1.73)**2,.259],section(.064,.114,.007),0x503d47);

// Left light is fixed. The central dark stile, right glass and latch share the right-hand hinge.
const divide=.018;
box(fixed,[divide-.036,.035,-.039],[.018,2.40,.047],0x68545c);
box(sash,[divide,.044,0],[.044,2.415,.083],0x473b49);
box(sash,[1.546,-.018,0],[.045,2.25,.082],0x5e4950);
mould(sash,divide-.022,1.563,x=>[top(x)-.045,.005],section(.047,.086,.006),0x5d4a51);
mould(sash,divide-.022,1.566,()=>[bottom+.046,.005],section(.055,.093,.008),0x645055);
for (const y of [-.79,.70]) {
  box(fixed,[1.581,y,.049],[.047,.110,.019],0x766463,METAL);
  rod(fixed,[hinge[0],y-.075,.055],[hinge[0],y+.075,.055],.014,0x96806b,METAL);
}
box(sash,[divide+.007,-.133,.049],[.034,.122,.013],0x8a7360,METAL);
rod(sash,[divide+.005,-.111,.055],[divide+.006,-.111,.084],.012,0xc0a17a,METAL);
rod(sash,[divide+.007,-.111,.084],[divide+.107,-.129,.085],.014,0xb29773,METAL,.009);
for (const [a,b,part] of [[-1.57,divide-.03,0],[divide+.021,1.521,1]]) {
  for (let i=0;i<24;i++) {
    const l=a+(b-a)*i/24, r=a+(b-a)*(i+1)/24, y=bottom+.068, z=.002;
    const p=[[l,y,z],[r,y,z],[r,top(r)-.063,z],[l,top(l)-.063,z]];
    panel(glazing,p,0xffffff,GLASS,p.map(([x,height])=>[x,height]),part);
  }
}

// Unequal linen falls hang inside the opening. The vertex shader moves their hems only.
for (const side of [-1,1]) {
  const cols=60, rows=41, part=side<0?2:3;
  function fold(u,v) {
    const gathered=Math.exp(-(((v-.55)/.24)**2));
    const span=(side<0?.73:.57)*(1-.27*gathered+.05*v);
    const phase=2*Math.PI*(3.65*u+.19*Math.sin(u*4+side)+.085*v+.066*Math.sin(4*v+u)+.050*v*v*Math.sin(7*u));
    const x=side*(1.855-span*u+.045*Math.sin(4.45*v+side*.65));
    const y=1.44-v*(2.585+.015*Math.cos(phase+.4)+.013*Math.sin(8*u+side))-.025*u;
    const z=-.335+(.082+.045*v-.025*gathered)*Math.cos(phase)+.073*u+.048*v*v;
    return [x,y,z];
  }
  const p=[],uv=[],indices=[];
  for(let j=0;j<=rows;j++) for(let i=0;i<=cols;i++) {
    const u=i/cols,v=j/rows;
    p.push(...fold(u,v));uv.push(u,v);
    if(i<cols&&j<rows) {
      const a=j*(cols+1)+i,b=a+1,d=a+cols+1,c=d+1;
      indices.push(...(side<0?[a,d,b,b,d,c]:[a,b,d,b,c,d]));
    }
  }
  const g=new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(p,3));
  g.setAttribute('paintUV', new T.Float32BufferAttribute(uv,2));
  g.setIndex(indices);g.computeVertexNormals();
  place(cloth,g,[0,0,0],side<0?0x50394f:0x45364e,LINEN,1,part);
}

// Back room: an open door is cut out of the wall, so a third, cooler space is visible.
const back=-2.77, floor=-1.47, dl=.70, dr=1.71, dh=.73;
wallPanel(-5,dl,floor,2.55,back,0xe9d3ae,PLASTER);
wallPanel(dr,5,floor,2.55,back,0xe9d3ae,PLASTER);
wallPanel(dl,dr,dh,2.55,back,0xe9d3ae,PLASTER);
box(fixed,[0,floor-.058,-2.47],[10,.106,4.68],0xb59782,WOOD,0);
box(fixed,[-3.72,.37,-1.99],[.12,4.25,3.65],0xc1a797,PLASTER);
box(fixed,[3.85,.37,-1.99],[.12,4.25,3.65],0xc1a797,PLASTER);
for(const [a,b] of [[-3.7,dl],[dr,3.85]]) {
  box(fixed,[(a+b)/2,floor+.050,back+.027],[b-a,.095,.051],0xb29686);
}
mould(fixed,-3.8,3.8,x=>[1.18+.035*Math.cos(x*.85),back+.07],
  [[-.043,-.07],[-.043,.029],[-.025,.090],[.032,.118],[.070,-.07]],0xcfba9b,PLASTER);
for(const x of [dl-.038,dr+.038]) {
  box(fixed,[x,(dh+floor)/2,back+.01],[.069,dh-floor+.05,.12],0xdcc4a0);
  box(fixed,[x+(x<dl?.038:-.038),(dh+floor)/2,back-.13],[.035,dh-floor,.23],0xad8c77);
}
box(fixed,[(dl+dr)/2,dh+.040,back+.012],[dr-dl+.14,.085,.12],0xe6cdaa);
wallPanel(.05,2.65,floor,1.22,-4.10,0x998891,HALL);
box(fixed,[1.89,-.42,-3.49],[.10,2.2,1.25],0xad9799,HALL);
box(fixed,[1.58,-1.405,-3.55],[2.2,.10,1.24],0xbc9b8e,HALL);
const door=group(fixed,[dr-.016,floor,back-.095]);
door.rotation.y=-.98;
box(door,[-.465,1.065,0],[.93,2.13,.070],0xceaf92);
box(door,[-.465,1.57,.036],[.68,.82,.019],0xd3b59a);
box(door,[-.465,.54,.036],[.68,.71,.019],0xc4a58d);
rod(door,[-.824,.96,.044],[-.824,.96,.083],.023,0x917761,METAL);
rod(door,[-.826,.96,.083],[-.734,.96,.083],.015,0xa88b6a,METAL);

// A softly upholstered reading bench and a woven throw. Their silhouettes overlap the print.
const bench=group(fixed,[-1.36,floor,-2.31]);
bench.rotation.y=.035;
box(bench,[0,.156,0],[1.56,.22,.54],0x9b7967);
extrude(bench,rounded(-.85,.246,1.70,.20,.088),[0,0,-.26],.51,.040,0xd9b993,FABRIC);
const cushion=extrude(bench,rounded(-.81,.354,1.62,.34,.13),[0,0,-.26],.18,.048,0xe0c7a1,FABRIC);
cushion.rotation.x=-.085;
for(let i=0;i<20;i++) {
  const a=i/20,b=(i+1)/20;
  const edgePoint=(x,u)=>[x+.016*Math.sin(u*4.6+x*3),
    .498-.254*Math.max(0,(u-.53)/.47)**1.2+.006*Math.cos(35*x+u*3),
    .04+.290*Math.sin(Math.min(1,u/.77)*Math.PI*.5)+.009*Math.cos(24*x+u*2)];
  for(let k=0;k<12;k++){
    const l=.18+k*.032,r=l+.032;
    const p=[edgePoint(l,a),edgePoint(r,a),edgePoint(r,b),edgePoint(l,b)];
    panel(bench,p.reverse(),i===16||i===18?0xc9c0a6:0x9baba1,FABRIC);
  }
}
// A forgotten folio sits half open on the cushion, under the chart.
const folio=group(bench,[-.16,.498,.069]);folio.rotation.y=-.24;
box(folio,[0,.002,0],[.34,.012,.216],0x926e68);
box(folio,[0,.011,-.002],[.326,.015,.204],0xdac6aa,PAPER);
for (const side of [-1,1]){
  const page=[[0,.035,-.103],[side*.158,.024,-.10],[side*.172,.021,.103],[0,.029,.105]];
  panel(folio,side<0?page:page.reverse(),0xe8d7b7,PAPER);
}

// Ink on ivory rag paper. The shader draws the original sea chart in its local coordinates.
const print=group(fixed,[-.97,.398,back+.031]);print.rotation.z=-.030;
const pw=.91,ph=.83;
box(print,[0,.005,-.009],[pw+.018,ph+.016,.015],0xbda88d,PAPER);
panel(print,[[-pw/2,-ph/2,.002],[pw/2,-ph/2,.002],[pw/2,ph/2,.002],[-pw/2,ph/2,.002]],
  0xeee0c1,CHART,[[0,0],[1,0],[1,1],[0,1]]);
for(const x of [-.391,.387]) {
  const pin=place(print,new T.SphereGeometry(.012,10,8),[x,.357,.006],0x9e8d76,METAL);
  pin.scale.z=.38;
}

// Six-string parlour guitar, from headstock and frets to the waist of the carved soundboard.
const guitar=group(fixed,[.105,floor+.026,-2.15]);
guitar.rotation.set(-.105,-.145,-.116);
const body=new T.Shape();
body.moveTo(0,0);
body.bezierCurveTo(-.189,-.006,-.261,.121,-.242,.258);
body.bezierCurveTo(-.232,.367,-.137,.401,-.150,.495);
body.bezierCurveTo(-.163,.585,-.212,.641,-.152,.718);
body.bezierCurveTo(-.104,.781,-.048,.777,0,.773);
body.bezierCurveTo(.093,.785,.151,.757,.177,.686);
body.bezierCurveTo(.209,.599,.134,.551,.147,.473);
body.bezierCurveTo(.155,.389,.242,.339,.249,.238);
body.bezierCurveTo(.261,.093,.162,-.006,0,0);
extrude(guitar,body,[0,0,-.052],.084,.010,0x785446,WOOD);
extrude(guitar,body,[0,0,.031],.018,.004,0xdcb385,SPRUCE);
function disc(parent,x,y,z,r,color) {
  return place(parent,new T.CircleGeometry(r,64),[x,y,z],color,PAPER);
}
for(const [z,r,c] of [[.054,.085,0x806448],[.055,.081,0xe2bf85],[.056,.077,0x765c45],
  [.057,.071,0xe8c99b],[.058,.066,0x423840]]) {
  disc(guitar,0,.498,z,r,c);
}
const guard=new T.Shape();
guard.moveTo(.064,.493);guard.bezierCurveTo(.109,.511,.140,.478,.131,.440);
guard.bezierCurveTo(.132,.403,.096,.365,.073,.361);
guard.bezierCurveTo(.050,.365,.046,.395,.047,.422);
guard.bezierCurveTo(.044,.447,.052,.472,.064,.493);
extrude(guitar,guard,[0,0,.053],.002,.0009,0x9d7052,WOOD);
box(guitar,[0,.214,.057],[.179,.041,.018],0x715148);
box(guitar,[0,.224,.069],[.115,.010,.006],0xd5c0a1);
box(guitar,[0,.935,.041],[.067,.664,.039],0x74574e);
box(guitar,[0,.933,.063],[.059,.666,.010],0x58494b);
const crown=new T.Shape();
crown.moveTo(-.035,1.25);crown.lineTo(-.058,1.417);crown.quadraticCurveTo(-.061,1.461,-.041,1.461);
crown.quadraticCurveTo(0,1.451,.019,1.468);crown.quadraticCurveTo(.049,1.484,.056,1.448);
crown.lineTo(.037,1.25);crown.closePath();
const head=extrude(guitar,crown,[0,0,.026],.044,.005,0x936c56,WOOD);
head.rotation.z=.006;
for(let i=0;i<15;i++) {
  const y=1.248-.677*(1-Math.pow(2,-i/12));
  box(guitar,[0,y,.073],[.059,.0037,.0015],0xc2ac84,METAL);
  if([3,5,7,12].includes(i)) disc(guitar,0,y+.012,.074,.0055,0xdbcda9);
}
for(let i=0;i<6;i++) {
  const x=(i-2.5)*.009;
  rod(guitar,[x*1.47,.224,.074],[x,1.269,.076],.0012,0xc9b697,METAL);
  const sign=i%2?1:-1, y=1.296+Math.floor(i/2)*.055;
  rod(guitar,[sign*.042,y,.059],[sign*.078,y,.059],.005,0x7e685c,METAL);
  box(guitar,[sign*.081,y,.059],[.020,.024,.014],0x977f64);
}

// Bake model-space fibre coordinates and shaded normals before any hinge/cloth animation.
export {T, fixed, cloth, sash, glazing, door, place, group, box, rod, panel, mould, section, top, bottom};
export function writeScene() {
const ranges={}, buffers=[];
let count=0;
for(const [name,parent] of Object.entries({fixed,cloth,sash,glazing})) {
  parent.updateMatrixWorld(true);
  const data=[], start=count;
  parent.traverse(m=>{
    if(!m.isMesh) return;
    const {position,normal,paintUV}=m.geometry.attributes, ix=m.geometry.index;
    const nm=new T.Matrix3().getNormalMatrix(m.matrixWorld);
    const {color,kind,grain,part}=m.userData;
    const rgb=[(color>>16&255)/255,(color>>8&255)/255,(color&255)/255];
    const p=new T.Vector3(), n=new T.Vector3(), local=new T.Vector3();
    for(let i=0;i<(ix?ix.count:position.count);i++) {
      const j=ix?ix.getX(i):i;
      local.fromBufferAttribute(position,j);
      const u=paintUV?paintUV.getX(j):local.getComponent(grain);
      const v=paintUV?paintUV.getY(j):local.getComponent((grain+1)%3)+.83*local.getComponent((grain+2)%3);
      p.copy(local).applyMatrix4(m.matrixWorld);
      n.fromBufferAttribute(normal,j).applyMatrix3(nm).normalize();
      data.push(...p.toArray(),...n.toArray(),...rgb,u,v,kind,name==='sash'?1:part);
      count++;
    }
  });
  ranges[name]=[start,count-start];
  buffers.push(Buffer.from(new Float32Array(data).buffer));
}
const camera=new T.PerspectiveCamera(30.0,16/9,.15,46);
camera.position.set(.74,.52,8.62);
camera.lookAt(0,-.005,0);
camera.updateMatrixWorld(true);
const vp=camera.projectionMatrix.clone().multiply(camera.matrixWorldInverse);
fs.writeFileSync(path.join(work,'room.bin'),Buffer.concat(buffers));
fs.writeFileSync(path.join(work,'room.json'),JSON.stringify({ranges,hinge,eye:camera.position.toArray(),vp:vp.elements}));
console.log('Three.js r'+T.REVISION+' · '+count.toLocaleString()+' vertices');
}
if (import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) writeScene();
