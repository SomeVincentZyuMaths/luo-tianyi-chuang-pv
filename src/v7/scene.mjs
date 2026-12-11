// A working sight ring on the interior sill. The sight, carriage and foot are one object.
import {T, fixed, group, place, rod} from '../v4/scene.mjs';
import {RoundedBoxGeometry} from '../v6.2/sets.mjs';

const brass = 50, patina = 51, etching = 52, steel = 53, enamel = 54, walnut = 55, dial = 56;
const mount = group(fixed, [-.81,-1.115,-.215]);
const sight = group(mount, [0,.388,-.038]);
sight.rotation.set(.84,-.07,-.095);

function turned(parent, profile, at, color, kind, axial=false) {
  const geo = new T.LatheGeometry(profile.map(([r,y])=>new T.Vector2(r,y)),112);
  if (axial) geo.rotateX(Math.PI/2);
  if (kind===dial) {
    const points=geo.getAttribute('position'),uv=[];
    for(let i=0;i<points.count;i++) uv.push(.5-points.getX(i)/.46,.5-points.getY(i)/.46);
    geo.setAttribute('paintUV',new T.Float32BufferAttribute(uv,2));
  }
  return place(parent,geo,at,color,kind);
}
function bar(parent, at, size, bevel, color, kind) {
  return place(parent,new RoundedBoxGeometry(...size,3,bevel),at,color,kind);
}
function mark(parent, radius, angle, width, length, z, pigment, kind) {
  const geo = new T.BoxGeometry(width,length,.00095);
  const m = place(parent,geo,[Math.sin(angle)*radius,Math.cos(angle)*radius,z],pigment,kind);
  m.rotation.z=-angle;
}
function rail(parent, radius, wire, z, pigment, kind) {
  return place(parent,new T.TorusGeometry(radius,wire,10,144),[0,0,z],pigment,kind);
}
function screw(parent,x,y,z,size) {
  turned(parent,[[0,-.001],[size*.83,-.001],[size,0],[size*.87,.002],[0,.002]],
    [x,y,z],0x9c8a66,steel,true);
  const groove=bar(parent,[x,y,z-.0018],[size*1.4,size*.17,.001],.00015,0x382e32,etching);
  groove.rotation.z=.65+3*x-y;
}

bar(mount,[0,.003,.020],[.53,.056,.33],.014,0x4a332f,walnut);
bar(mount,[0,.030,.020],[.49,.013,.294],.004,0x9c7544,brass);
bar(mount,[0,.044,.020],[.46,.022,.275],.007,0x513a31,walnut);
for (const sign of [-1,1]) {
  const x=.211*sign;
  for (const z of [-.089,.116]) {
    turned(mount,[[0,-.027],[.028,-.027],[.025,-.020],[.017,-.015],[.014,0],[0,0]],
      [x,-.017,z],0x766249,patina);
  }
  turned(mount,[[0,0],[.045,0],[.050,.006],[.045,.012],[.030,.018],[.025,.044],
    [.020,.061],[.016,.065],[0,.065]],[x,.055,-.016],0xb39359,brass);
  rod(mount,[x,.117,-.016],[sign*.215,.385,-.040],.012,0xa38759,brass,.008);
  rod(mount,[x,.059,.065],[sign*.213,.350,-.039],.006,0x6d6655,patina,.007);
  const pin = turned(mount,[[0,-.011],[.021,-.011],[.025,-.008],[.025,.006],[.020,.010],[0,.010]],
    [sign*.217,.388,-.038],0xc8ad72,brass);
  pin.rotation.z=Math.PI/2;
}

// Two rolled lips frame a satin face. The front surface is a fully open annulus.
turned(sight,[[.164,-.012],[.164,-.019],[.168,-.023],[.172,-.022],[.175,-.019],
  [.203,-.019],[.206,-.022],[.212,-.020],[.218,-.010],[.217,.008],
  [.212,.016],[.174,.016],[.164,.012],[.164,-.012]],[0,0,0],0xb99860,dial,true);
rail(sight,.208,.0019,-.022,0xe4c78a,brass);
rail(sight,.173,.00145,-.0215,0xb79965,brass);
rail(sight,.197,.00055,-.020,0x66583f,etching);
for(let i=0;i<144;i++) {
  const a=i*2*Math.PI/144, major=i%12===0, mid=i%3===0;
  const length=major?.0122:mid?.0076:.0040;
  mark(sight,.1905+length*.44,a,major?.00155:.00089,length,-.0200,0x4f4339,etching);
  if(major) mark(sight,.179,a,.0021,.0029,-.0203,0x513d30,etching);
}
const axis = group(sight,[0,0,.005]);
axis.rotation.set(.48,-.31,.45);
rail(axis,.165,.0043,.000,0x8c7853,patina);
for(const s of [-1,1]) {
  rod(axis,[s*.025,0,0],[s*.164,0,0],.0016,0xbcb4a0,steel);
}
function pointer(radius,width,angle,pigment) {
  const shape=new T.Shape();
  shape.moveTo(0,radius);shape.lineTo(-width,.027);shape.lineTo(0,-.014);
  shape.lineTo(width,.027);shape.closePath();
  const geom=new T.ExtrudeGeometry(shape,{depth:.0025,bevelEnabled:true,
    bevelSegments:2,bevelSize:.0011,bevelThickness:.0012});
  const blade=place(sight,geom,[0,0,-.026],pigment,enamel);
  blade.rotation.z=angle;
}
pointer(.149,.012,-.57,0x52737e);
pointer(.125,.010,Math.PI-.57,0xa5644f);
turned(sight,[[0,-.034],[.009,-.034],[.012,-.030],[.011,-.022],[0,-.021]],
  [0,0,0],0xc2a368,brass,true);
for(let i=0;i<4;i++) {
  const a=(i+.5)*Math.PI/2;
  screw(sight,.183*Math.sin(a),.183*Math.cos(a),-.0215,.0044);
}
await import('../v6.5/scene.mjs');
