// Heavy curtains suspended from a heading tape, with a relaxed tie at mid-height.
import {field} from '../v6/scene.mjs';
import {T, cloth, fixed, sash, place, writeScene} from '../v4/scene.mjs';
import {buildInserts, RoundedBoxGeometry} from './sets.mjs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

// Eased arrises give the moving oak stile and the fixed jambs a grazing highlight.
for(const owner of [fixed,sash]) for(const m of owner.children){
  if(!m.isMesh || m.geometry.type!=='BoxGeometry' || m.userData.kind!==2 || Math.abs(m.position.z)>.36)continue;
  const {width,height,depth}=m.geometry.parameters;
  if(height<1.7 || width>.14)continue;
  m.geometry.dispose();
  m.geometry=new RoundedBoxGeometry(width,height,depth,3,Math.min(.0048,width*.17,depth*.17));
}

cloth.clear();
const previousCords = [];
fixed.traverse(mesh => { if (mesh.userData.kind === 21) previousCords.push(mesh); });
for (const mesh of previousCords) mesh.removeFromParent();

function drape(side, cols, rows) {
  const part = side < 0 ? 2 : 3;
  const width = side < 0 ? .685 : .635;
  function fall(u, v) {
    const tie = Math.exp(-(((v-.54)/.26)**2));
    const span = width * (1 - .099*tie + .054*v*v);
    const phase = 2*Math.PI*(3.26*u + .112*Math.sin(5.47*u+.8*side)
        + .038*v*Math.sin(4.6*u+side) + .027*Math.sin(v*3.0 + 2.3*u));
    const rib = (.84+.13*Math.sin(8.7*u+side))*Math.cos(phase) + .095*Math.cos(phase*2+.45);
    const x = side*(1.805 - span*u + .009*v + .007*Math.sin(2.7*v+side)*u);
    const y = 1.426 - 2.586*v - .016*Math.sin(Math.PI*u)**2*(1-v)**4
        + v**6*(.013*Math.cos(phase) + .014*Math.sin(3.4*u+side));
    const z = -.441 + (.045 + .014*v - .011*tie)*rib + .026*u + .014*v*v;
    return [x,y,z];
  }
  field(cloth, cols, rows, fall, (u,v)=>[u,v], 0x403853, 3, part, side<0);
  // Each seam carries the cloth coordinates beneath it, including during animation.
  const selvage = (u,v) => {
    const p = fall(1-.016*u,v);
    p[2] -= .0035 + .003*Math.sin(Math.PI*u);
    return p;
  };
  field(cloth, 4, rows, selvage, (u,v)=>[1-.016*u,v], 0x635767, 20, part, side>0);
  const hem = (u,v) => { const p = fall(u,.986+.014*v); p[2] -= .0032; return p; };
  field(cloth, cols, 3, hem, (u,v)=>[u,.986+.014*v], 0x5c5064, 20, part, side<0);
  // A slack matte textile braid follows the envelope on both sides of the folds.
  const loop=[];
  for (let i=0; i<48; i++) {
    const phi=2*Math.PI*i/48, u=(1-Math.cos(phi))/2;
    const front=Math.sin(phi), p=fall(u,.535);
    loop.push(new T.Vector3(p[0]+side*.001*Math.cos(phi),
      p[1]-.026*front, p[2]*Math.cos(phi)**4+(-.430-.055*front+.016*u)*(1-Math.cos(phi)**4)));
  }
  const braid=new T.CatmullRomCurve3(loop,true);
  place(fixed,new T.TubeGeometry(braid,64,.0055,8,true),[0,0,0],0x786b72,21);
}

export function buildWindow(cols=84, rows=56){
  for(const side of [-1,1]) drape(side,cols,rows);
  writeScene();
  buildInserts();
}
if(import.meta.url===pathToFileURL(path.resolve(process.argv[1])).href) buildWindow();
