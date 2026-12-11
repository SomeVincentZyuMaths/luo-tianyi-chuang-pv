// Three.js owns the scale, geometry, hinge, optics and camera of this miniature set.
// Bake world-space meshes and lens matrices once, then render them on the offline GPU.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const work = process.argv[2];
if (!work) throw Error('Pass the render working directory.');
const THREE = await import(pathToFileURL(path.resolve(work, 'deps/node_modules/three/build/three.module.js')));
const { Vector3, Group, Mesh, Matrix3, BoxGeometry, SphereGeometry, CylinderGeometry,
  BufferGeometry, Float32BufferAttribute, CatmullRomCurve3, TubeGeometry, PerspectiveCamera } = THREE;
const vec = a => new Vector3(...a);
const room = new Group(), sash = new Group(), glass = new Group();
const world = new Group();
world.add(room, sash, glass);
const HINGE = [-1.49, 0, 0];
const PI = Math.PI;
let randomState = 42679;
function random() {
  randomState = (1664525 * randomState + 1013904223) >>> 0;
  return randomState / 4294967296;
}
function put(parent, geometry, xyz, color, kind, angles = [0,0,0]) {
  const m = new Mesh(geometry);
  m.position.set(...xyz); m.rotation.set(...angles);
  m.userData = { color, kind };
  parent.add(m);
  return m;
}
function box(p, at, size, color, kind=1, rot=[0,0,0]) {
  return put(p, new BoxGeometry(...size), at, color, kind, rot);
}
function ell(p, at, size, color, kind=3, rot=[0,0,0]) {
  const m = put(p, new SphereGeometry(1, 24, 16), at, color, kind, rot);
  m.scale.set(...size);
  return m;
}
function rod(p, a, b, r, color, kind=2, r2=r, seg=12) {
  const av=vec(a), bv=vec(b), d=bv.clone().sub(av);
  const m=put(p,new CylinderGeometry(r2,r,d.length(),seg),av.add(bv).multiplyScalar(.5).toArray(),color,kind);
  m.quaternion.setFromUnitVectors(new Vector3(0,1,0),d.normalize());
  return m;
}
function tube(p, pts, r, color, kind=2) {
  const curve=new CatmullRomCurve3(pts.map(vec));
  return put(p,new TubeGeometry(curve,Math.max(10,pts.length*5),r,6,false),[0,0,0],color,kind);
}
function face(p, corners, color, kind=1) {
  const vals=[];
  for(let i=1;i<corners.length-1;i++)vals.push(...corners[0],...corners[i],...corners[i+1]);
  const g=new BufferGeometry();
  g.setAttribute('position',new Float32BufferAttribute(vals,3));g.computeVertexNormals();
  return put(p,g,[0,0,0],color,kind);
}
function group(p, at=[0,0,0], angle=0) {
  const g=new Group();g.position.set(...at);g.rotation.y=angle;p.add(g);return g;
}

// Front wall with a genuine opening. Separate inside and outside finishes meet in the reveal.
const wx=4.25, wh=4.02, low=1.14, high=3.40, half=1.59, length=6.25;
function frontWall(p, a,b,y0,y1) {
  box(p,[(a+b)/2,(y0+y1)/2,-.20],[b-a,y1-y0,.30],0x564353,1);
  box(p,[(a+b)/2,(y0+y1)/2,-.035],[b-a,y1-y0,.045],0xbd9f8f,1);
}
frontWall(room,-wx,-half,0,wh);frontWall(room,half,wx,0,wh);
frontWall(room,-half,half,0,low);frontWall(room,-half,half,high,wh);
for(const x of [-wx,wx])box(room,[x,wh/2,length/2],[.15,wh,length],0xb39a91,1);
box(room,[0,wh/2,length],[wx*2,wh,.16],0xdbb888,1);
box(room,[0,wh+.05,length/2],[wx*2,.12,length],0x8b7476,1);
for(let i=0;i<25;i++){
  const w=2*wx/25;
  const cc=[0xb48d72,0xb28a70,0xac866f,0xba967a,0xb18d75][i%5];
  box(room,[-wx+(i+.5)*w,-.039,length/2-.09],[w-.005,.076,length+.39],cc,4);
}
for(const z of [.32,2.45,4.60,6.10])box(room,[0,3.92,z],[8.5,.17,.13],0x685159,2);
for(const x of [-4.16,4.16])box(room,[x,.105,3.10],[.12,.21,6.15],0x6d5055,2);
box(room,[0,.10,.015],[8.48,.20,.10],0x715452,2);
for (const x of [-3.89,3.89]) box(room,[x,1.99,.03],[.12,3.98,.13],0x947573,2);
for (const x of [-half,half]){
  box(room,[x,2.27,-.075],[.145,2.48,.40],0x6b4b4b,2);
  box(room,[x,2.27,.137],[.145,2.48,.045],0xd8b491,2);
  box(room,[x+Math.sign(x)*.093,2.28,.07],[.034,2.45,.091],0x8d6964,2);
}
for(const y of [low,high]){
  box(room,[0,y,-.06],[3.34,.147,.42],0x69494c,2);
  box(room,[0,y,.138],[3.35,.090,.043],0xddb591,2);
}
box(room,[0,low-.045,.10],[3.66,.103,.64],0xb58c71,2);
box(room,[0,low-.080,.23],[3.59,.037,.38],0x96706a,2);
for(const x of [-1.25,1.25])box(room,[x,low-.17,.13],[.12,.19,.30],0x95736a,2);
// Warm varnish, a slim divider and brass hardware belong to the moving leaf.
const a=-1.49,b=1.49, bot=1.235, top=3.307;
for(const x of [a,b]) {
  box(sash,[x,(top+bot)/2,0],[.057,top-bot,.093],0x75565a,2);
  box(sash,[x-.004,(top+bot)/2,.051],[.023,top-bot,.015],0xdebd95,2);
}
for(const y of [bot,top]){
  box(sash,[0,y,.0],[3.03,.057,.093],0x85625e,2);
  box(sash,[0,y+.009,.053],[3.0,.016,.013],0xe6c79a,2);
}
box(sash,[.77,2.27,0],[.028,2.04,.067],0x83646c,2);
box(sash,[.765,2.27,.041],[.011,2.04,.009],0xd8bd9c,2);
box(sash,[0,2.972,0],[2.99,.034,.064],0x8f7477,2);
for(const y of [1.61,2.91]){
  rod(room,[-1.511,y-.078,.01],[-1.511,y+.078,.01],.025,0x9f875f,3);
  box(room,[-1.55,y,.040],[.082,.095,.017],0xb9a272,3);
}
box(sash,[1.42,2.01,.062],[.084,.23,.024],0xb99a63,3);
rod(sash,[1.42,2.04,.061],[1.42,2.04,.133],.026,0xe7cb8c,3);
rod(sash,[1.42,2.04,.127],[1.235,2.015,.127],.029,0xe4bc77,3,.021);
for(const y of [1.923,2.095])ell(sash,[1.42,y,.080],[.009,.010,.007],0x54434c,3);
face(glass,[[a+.028,bot+.025,.012],[b-.025,bot+.025,.012],[b-.025,top-.026,.012],[a+.028,top-.026,.012]],0xffffff,12);

// Gathered linen frames the shot, with a narrow hem that lifts when the window opens.
rod(room,[-2.24,3.59,.22],[2.23,3.59,.22],.026,0x7e6961,3);
for(const side of [-1,1]){
  ell(room,[side*2.24,3.59,.22],[.065,.046,.046],0xac916e,3);
  const verts=[],nu=44,nv=29;
  function cloth(u,v){
    const gather=Math.exp(-Math.pow((v-.60)/.13,2)),span=(side<0?.76:.58)*(1.-.57*gather);
    const x=side*(2.16-span*u+.04*Math.sin(v*6.4+side));
    const y=3.54-v*(2.82+.047*Math.cos(u*28+side));
    const z=.21+.070*Math.cos(2*PI*(u*4.7+.16*v))*(1.-.71*gather)+.052*v+.038*u;
    return [x,y,z];
  }
  for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){
    const u=i/nu,v=j/nv,du=1/nu,dv=1/nv;
    const a=cloth(u,v),b=cloth(u+du,v),c=cloth(u+du,v+dv),d=cloth(u,v+dv);
    verts.push(...a,...b,...c,...a,...c,...d);
  }
  const cg=new BufferGeometry();cg.setAttribute('position',new Float32BufferAttribute(verts,3));cg.computeVertexNormals();
  put(room,cg,[0,0,0],side<0?0x61516a:0x705569,13);
  const selv=[];for(let k=0;k<=28;k++)selv.push(cloth(.981,k/28));
  tube(room,selv,.008,0x9d8390,13);
  const belt=[];
  for(let k=0;k<=16;k++){const u=k/16,q=cloth(u,.60+.011*Math.sin(u*PI));q[2]+=.016;belt.push(q);}
  tube(room,belt,.016,0xb99a7f,3);
  const q=belt[8];tube(room,[q,[q[0]+side*.059,q[1]-.12,q[2]+.018],[q[0]+side*.043,q[1]-.30,q[2]]],.009,0xc8aa89,3);
  for(let k=0;k<6;k++)rod(room,[side*(2.14-k*.11),3.51,.21],[side*(2.14-k*.11),3.59,.23],.012,0x957e68,3);
}
// Bentwood chair and a satchel. Curved handles, piped seams, two buckles and a hanging strap
// keep its silhouette readable in the close-up.
const chair=group(room,[1.83,0,1.21],-.37);
box(chair,[0,.55,0],[.78,.105,.71],0x91705f,2);
for(const x of [-.285,.285]){
  rod(chair,[x*1.23,.005,.30],[x,.53,.233],.047,0x73565c,2,.051);
  rod(chair,[x*1.18,.005,-.27],[x,.58,-.235],.045,0x73565c,2,.05);
  rod(chair,[x,.53,-.235],[x,1.41,-.335],.043,0x967761,2,.040);
}
tube(chair,[[-.32,.90,-.28],[-.35,1.40,-.34],[-.23,1.51,-.35],[.23,1.51,-.35],[.35,1.40,-.34],[.32,.90,-.28]],.049,0xa88269);
for(const x of [-.19,-.063,.063,.19])rod(chair,[x,.61,-.249],[x,1.38,-.322],.018,0xaa8a70,2);
rod(chair,[-.3,.25,.26],[.3,.25,.26],.023,0x71565c);
const bag=group(chair,[0,.67,.08],.04);
ell(bag,[0,.22,.015],[.345,.32,.17],0x53616a,5);
box(bag,[0,.25,.025],[.55,.38,.24],0x52606b,5);
ell(bag,[0,.325,.170],[.34,.182,.047],0x927a6e,5,[.05,0,0]);
tube(bag,[[-.31,.35,.181],[-.26,.216,.201],[0,.168,.215],[.26,.216,.201],[.31,.35,.181]],.008,0xcfad83,2);
for(const x of [-.192,.192]){
  box(bag,[x,.231,.208],[.043,.21,.021],0x71554e,2);
  for(const s of [-1,1]){
    box(bag,[x+s*.030,.197,.223],[.009,.057,.011],0xd8b778,3);
    box(bag,[x,.197+s*.027,.223],[.064,.008,.011],0xd8b778,3);
  }
}
tube(bag,[[-.125,.45,0],[-.12,.565,-.01],[.10,.58,-.008],[.137,.45,0]],.021,0x7b6055);
tube(chair,[[-.29,.97,.12],[-.34,1.27,-.08],[-.26,1.52,-.32],[-.12,1.48,-.39],[.225,.90,-.22]],.017,0xbd9c72);
// Modest desk, a shaded bedside lantern, notebooks and graphite pencil.
const desk=group(room,[3.08,0,.63],-.04);
box(desk,[0,.87,0],[1.42,.092,.76],0xaa846d,2);
for(const x of [-.58,.58])for(const z of [-.28,.28])box(desk,[x,.43,z],[.070,.87,.07],0x705658,2);
for(let i=0;i<3;i++) {
  const bk=group(desk,[-.27,.948+i*.054,.07],.055-i*.077);
  box(bk,[0,0,0],[.45,.045,.31],0xd2bca0,6);
  for(const sign of [-1,1])box(bk,[0,sign*.024,0],[.46,.009,.32],[0x806e77,0x7a8580,0x987d69][i],5);
}
rod(desk,[.34,.92,-.01],[.34,1.00,-.01],.13,0x816a5e,3,.115,24);
rod(desk,[.34,1.0,-.01],[.34,1.40,-.01],.021,0xac8d67,3);
rod(desk,[.34,1.39,-.01],[.34,1.67,-.01],.223,0xe7c38d,8,.107,32);
rod(desk,[.34,1.38,-.01],[.34,1.398,-.01],.225,0xffe1a0,7,.225,32);
rod(desk,[-.45,1.102,.10],[-.10,1.102,.04],.009,0xc59b6f,2);
// A travel chart tacked to the plaster. All its contours are geometry generated here.
const chart=group(room,[-2.56,2.14,.035]);
box(chart,[0,0,0],[.80,.96,.021],0xc3aa94,6,[0,0,-.025]);
for(let row=0;row<6;row++){
  const ys=-.28+row*.10, pts=[];
  for(let j=0;j<11;j++){const x=-.31+j*.062;pts.push([x,ys+.039*Math.sin(j*.85+row*.8)+.028*Math.cos(j*.46-row),.017]);}
  tube(chart,pts,.004,0x9c8980,6);
}
for(let k=0;k<8;k++){
  const pts=[];
  for(let j=0;j<=34;j++){
    const a=j/34*PI*2,rx=(.043+k*.014)*(1+.20*Math.sin(3*a+.13*k)+.08*Math.sin(5*a));
    pts.push([.108+rx*Math.cos(a),.055+1.23*rx*Math.sin(a),.021]);
  }
  tube(chart,pts,.0026,0x9b887a,6);
}
for(let k=0;k<12;k++){
  const f=k/12,g=(k+.5)/12;
  function pen(u){return [-.27+.52*u,-.32+.62*u+.052*Math.sin(u*11),.023];}
  tube(chart,[pen(f),pen((f+g)/2),pen(g)],.0041,0x7b7476,6);
}
for(const x of [-.34,.34])ell(chart,[x,.412,.034],[.012,.012,.008],0xa2876b,3);
const door=group(room,[-1.71,0,6.12]);
box(door,[0,1.28,0],[1.50,2.56,.10],0x856c65,2);
for(const x of [-.78,.78])box(door,[x,1.31,-.045],[.09,2.64,.098],0x6f5756,2);
box(door,[0,2.61,-.045],[1.66,.10,.098],0x6f5756,2);

// Exterior silhouette and illuminated reveal around the same working window.
for(const x of [-4.15,4.15])box(room,[x,1.96,-.39],[.17,3.96,.12],0x463a4e,2);
for(let i=0;i<13;i++){
  const y=.19+i*.294;
  if(y<low-.04||y>high+.04)box(room,[0,y,-.373],[8.42,.025,.03],0x54444f,9);
  else for(const sign of [-1,1])box(room,[sign*2.94,y,-.373],[2.53,.026,.03],0x55454f,9);
}
for(const x of [-half,half])box(room,[x,2.27,-.378],[.155,2.41,.10],0xb0977b,2);
for(const y of [low,high])box(room,[0,y,-.394],[3.37,.145,.13],0xb29878,2);
for(const z of [-.48,6.53]){
  face(room,[[-4.46,3.99,z],[4.46,3.99,z],[0,5.61,z]],0x493c50,9);
  for(let i=-5;i<=5;i++){
    const x=i*.67, topY=5.44-Math.abs(x)*.36;
    if(topY>4.04)box(room,[x,(topY+4.04)/2,z-.02],[.044,topY-4.04,.04],0x605062,9);
  }
}
for(const sign of [-1,1]){
  face(room,[[sign*4.69,3.91,-.75],[0,5.66,-.75],[0,5.66,6.83],[sign*4.69,3.91,6.83]],0x53475b,9);
  rod(room,[sign*4.67,3.91,-.77],[0,5.67,-.77],.064,0x716274,9,.064,4);
  rod(room,[sign*4.67,3.91,-.77],[sign*4.67,3.91,6.83],.052,0x554659,9,.052,4);
}
box(room,[-2.56,4.96,3.89],[.55,1.64,.64],0x514353,9);
box(room,[-2.56,5.79,3.89],[.65,.13,.73],0x776475,9);
box(room,[0,-.25,3.0],[8.66,.34,6.99],0x514857,9);
for(const sign of [-1,1]){
  box(room,[sign*4.34,1.98,3.02],[.045,3.98,6.49],0x514454,9);
  for(let k=0;k<13;k++)box(room,[sign*4.372,.18+k*.295,3.02],[.024,.026,6.49],0x61505b,9);
}
for(let i=0;i<4;i++)box(room,[1.32+i*.10,-.24-i*.026,-.55-i*.26],[1.12-i*.06,.075,.29],0x716370,10);

// Hills encircle the house, so the reverse shot sees the other half of the same landscape.
function ridge(theta,k){
  return 1.1*Math.sin(theta*3.0+k*1.8)+.62*Math.sin(theta*7+k)+.38*Math.cos(theta*13-k)+.19*Math.sin(theta*23+k*2);
}
const radial=[34,61,96], heights=[1.20,4.78,8.57], amplitude=[1.22,1.58,2.22];
for(let k=0;k<3;k++){
  const n=210, r=radial[k], base=heights[k], amp=amplitude[k];
  function pt(i,band){
    const a=i/n*2*PI, v=ridge(a,k), rr=r+1.6*Math.sin(5*a+k)+(band===1?.7:0);
    return [rr*Math.sin(a),band===0?base+amp*v:band===1?base+amp*v-.38-.38*Math.abs(Math.sin(a*15+k)):-8,rr*Math.cos(a)];
  }
  const lower=[0x443c54,0x655970,0x827486][k], rim=[0x51475d,0x72657a,0x928092][k];
  for(let i=0;i<n;i++){
    face(room,[pt(i,0),pt(i+1,0),pt(i+1,1),pt(i,1)],rim,9);
    face(room,[pt(i,1),pt(i+1,1),pt(i+1,2),pt(i,2)],lower,9);
  }
}
function terrain(x,z) {
  const r=Math.hypot(x,z);return -.32-.010*r+.30*Math.min(1,r/17)*(Math.sin(x*.33+z*.11)+.43*Math.cos(z*.38));
}
const landColors=[0x494152,0x4e4354,0x4b4252,0x4e4556,0x4b4354];
for(let i=-14;i<14;i++)for(let j=-14;j<14;j++){
  const w=3,x=i*w,z=j*w;
  const pts=[[x,z],[x+w,z],[x+w,z+w],[x,z+w]].map(([xx,zz])=>[xx,terrain(xx,zz),zz]);
  face(room,pts,landColors[Math.floor(random()*landColors.length)],10);
}
for(let i=0;i<49;i++){
  const z=-.55-i*.65, next=z-.67;
  function edge(zz,side) {
    const x=1.9+2.25*Math.sin(-zz*.14)-.09*zz+side*(.32+Math.max(0,-zz)*.013);
    return [x,terrain(x,zz)+.052,zz];
  }
  face(room,[edge(z,-1),edge(z,1),edge(next,1),edge(next,-1)],0x665d70,10);
}
function pine(x,z,h) {
  const y=terrain(x,z);
  const seed=random()*5,slim=.13+.06*random(),lean=(random()-.52)*.10;
  rod(room,[x,y,z],[x+lean*h*.8,y+h*.82,z],h*.019,0x3c3445,9,h*.005,5);
  for(let layer=0;layer<3;layer++){
    const phi=seed+layer*PI/3,dx=Math.cos(phi),dz=Math.sin(phi),outline=[];
    function point(w,v){return [x+h*(lean*v+dx*w),y+h*v,z+h*dz*w];}
    for(const side of [-1,1]){
      const chain=[point(0,.99)];
      for(let tier=0;tier<7;tier++){
        const v=.89-tier*.102,w=slim*(1.-v+.11)*(.8+.22*Math.sin(tier*2.67+seed+side));
        chain.push(point(side*w*.34,v+.022),point(side*w*1.01,v-.052),point(side*w*1.16,v-.071),
                   point(side*w*.72,v-.055),point(side*w*.85,v-.104),point(side*w*.24,v-.074));
      }
      chain.push(point(0,.175));outline.push(chain);
    }
    const [left,right]=outline;
    for(let k=0;k<left.length-1;k++)face(room,[left[k],left[k+1],right[k+1],right[k]],[0x39394c,0x423e51,0x494254][layer],9);
  }
}
for(let n=0;n<140;n++){
  const a=random()*2*PI, r=12+random()*23;
  const x=Math.sin(a)*r,z=Math.cos(a)*r;
  if(Math.abs(x-.27*(-z))<6.2&&z<1)continue;
  pine(x,z,1.7+random()*3.8);
}
for(let n=0;n<115;n++){
  const a=random()*2*PI,r=23+random()*9;
  const x=Math.sin(a)*r,z=Math.cos(a)*r,y=terrain(x,z)+.26+random()*.85;
  if (Math.abs(x)<2 && z>0)continue;
  ell(room,[x,y,z],[.037+random()*.061,.021+random()*.043,.048],n%4===0?0xb7d4ce:0xf2ce99,7);
}
for(let n=0;n<100;n++) {
  const x=random()*25-12.5,z=random()*23-13;
  if(x>-4.4&&x<4.4&&z>-.48&&z<6.8)continue;
  for(let k=0;k<3;k++){
    const s=.05+random()*.11,y=terrain(x,z);
    face(room,[[x-.023*k,y,z],[x+.035+.024*k,y,z+.02],[x+.05*(k-1),y+s*(1+k*.23),z-.006]],0x685b6c,10);
  }
}

world.updateMatrixWorld(true);
function collect(p) {
  const out=[];
  p.traverse(m=>{
    if(!m.isMesh)return;
    const geom=m.geometry,pos=geom.attributes.position,norm=geom.attributes.normal,idx=geom.index;
    const normalMat=new Matrix3().getNormalMatrix(m.matrixWorld);
    const co=m.userData.color, rgb=[(co>>16&255)/255,(co>>8&255)/255,(co&255)/255];
    const v=new Vector3(), n=new Vector3();
    for(let i=0,count=idx?idx.count:pos.count;i<count;i++){
      const j=idx?idx.getX(i):i;
      v.fromBufferAttribute(pos,j).applyMatrix4(m.matrixWorld);
      n.fromBufferAttribute(norm,j).applyMatrix3(normalMat).normalize();
      out.push(v.x,v.y,v.z,n.x,n.y,n.z,...rgb,m.userData.kind);
    }
  });
  return new Float32Array(out);
}
const ranges={}, buffers=[];
let offset=0;
for(const [key,grp] of [['fixed',room],['leaf',sash],['pane',glass]]){
  const arr=collect(grp);ranges[key]=[offset,arr.length/10];offset+=arr.length/10;
  buffers.push(Buffer.from(arr.buffer));
}
fs.writeFileSync(path.join(work,'mesh.bin'),Buffer.concat(buffers));
fs.writeFileSync(path.join(work,'scene.json'),JSON.stringify({ranges,hinge:HINGE}));

const camera=new PerspectiveCamera(44,16/9,.034,215);
const duration=148.608979, fps=60;
const smooth=u=>{u=Math.min(1,Math.max(0,u));return u*u*(3-2*u)};
const mix=(a,b,t)=>a+(b-a)*t;
const ease=(a,b,t)=>smooth((t-a)/(b-a));
const positions=[
 [0,2.193,[2.63,1.34,2.15],[2.48,1.38,2.09],[.54,1.64,-.17],[.45,1.69,-.23],48,47],
 [2.193,12.30,[2.94,1.66,3.72],[2.37,1.69,3.47],[-.20,2.12,-.25],[-.38,2.23,-.46],47,45],
 [12.30,22.74,[-1.64,1.66,3.64],[-1.05,1.78,3.38],[.20,2.29,-.23],[.18,2.34,-.35],47,44],
 [22.74,32.473,[-2.75,1.79,5.38],[-2.04,1.85,4.84],[-.35,1.96,.26],[-.17,2.05,.15],48,45],
 [32.473,42.59,[-2.93,1.93,2.18],[-2.53,1.98,2.22],[-1.77,2.05,-.05],[-1.38,2.13,-.11],48,49],
 [42.59,55.24,[2.99,1.53,2.97],[2.48,1.68,3.36],[1.22,1.36,.29],[.50,2.00,-.16],44,48],
 [55.24,71.642,[-.34,2.02,4.15],[-.17,2.12,1.22],[.05,2.21,-1.2],[-.08,2.16,-.20],47,51],
 [71.642,75.76,[-.17,2.12,1.22],[-.14,2.12,1.25],[-.08,2.16,-.20],[-.08,2.16,-.20],51,51],
 [75.76,93.133,[-1.00,1.69,1.65],[1.04,1.62,1.92],[-.18,1.77,-.06],[.07,1.82,-.08],55,53],
 [93.133,95.623,[1.23,1.58,4.05],[1.12,1.61,4.07],[-.29,1.93,-.10],[-.28,1.96,-.18],47,48],
 [95.623,103.24,[-2.53,1.16,3.80],[-2.09,1.34,3.59],[-.38,.59,.70],[-.21,1.31,.33],53,50],
 [103.24,115.873,[-1.63,1.41,3.76],[-.63,1.68,3.06],[.17,1.80,-.55],[.18,2.00,-.7],49,46]
];
function sampleCamera(t){
  let eye, target, fov;
  if(t<115.873){
    const s=positions.find(v=>t>=v[0]&&t<v[1])||positions[0];
    let u=ease(s[0],s[1],t);
    if(s[0]===55.24){const l=(t-s[0])/(s[1]-s[0]);u=.38*smooth(l)+.62*l*l;}
    eye=vec(s[2]).lerp(vec(s[3]),u); target=vec(s[4]).lerp(vec(s[5]),u);fov=mix(s[6],s[7],u);
    if(t>=71.642&&t<73.6){const d=t-71.642;eye.z+=.052*Math.sin(19*d)*Math.exp(-3.5*d);}
  }else if(t<136.083){
    const u=(t-115.873)/(136.083-115.873),f=ease(0,.77,u);
    eye=vec([.28+5.45*ease(.30,1,u),mix(1.95,3.43,ease(.25,1,u)),mix(3.04,-12.8,f)]);
    const yaw=2.79*ease(.53,1,u), pitch=.023-.10*ease(.56,1,u);
    target=eye.clone().add(vec([-Math.sin(yaw),pitch,-Math.cos(yaw)]));fov=46+3*ease(.10,.78,u);
  }else{
    const u=.25*ease(136.083,143.952,t)+.75*ease(143.952,148.609,t);
    eye=vec([5.73+7.1*u,3.43+4.8*u,-12.8-35.8*u]);
    target=vec([-1.0-3.3*u,2.15+1.04*u,.50]);fov=mix(49,46,u);
  }
  camera.position.copy(eye);camera.up.set(0,1,0);camera.lookAt(target);
  camera.fov=fov;camera.updateProjectionMatrix();camera.updateMatrixWorld(true);
  const vp=camera.projectionMatrix.clone().multiply(camera.matrixWorldInverse);
  return [...vp.elements,...vp.clone().invert().elements,...eye.toArray()];
}
const nFrames=Math.ceil(duration*fps), cameraFrames=new Float32Array(nFrames*35);
for(let i=0;i<nFrames;i++)cameraFrames.set(sampleCamera(i/fps),i*35);
fs.writeFileSync(path.join(work,'lens.bin'),Buffer.from(cameraFrames.buffer));
console.log('Three.js r'+THREE.REVISION+', '+offset.toLocaleString()+' vertices, '+nFrames+' camera samples.');
