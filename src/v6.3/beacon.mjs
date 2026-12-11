import {T,MAT as M,mesh,group,cube,block,band,torus,cylinder,plate,stream,tau} from './props.mjs';

function reef(g,at,scale,heading,tint,seed){
  const pieces=new T.IcosahedronGeometry(1,scale[0]>1.3?10:5);
  const vertices=[],indices=[],lookup=new Map(),points=pieces.attributes.position;
  for(let i=0;i<points.count;i++){
    const x=points.getX(i),y=points.getY(i),z=points.getZ(i);
    const key=[x,y,z].map(v=>Math.round(v*1e5)).join('/');
    if(!lookup.has(key)){lookup.set(key,vertices.length/3);vertices.push(x,y,z);}
    indices.push(lookup.get(key));
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));geo.setIndex(indices);
  const pos=geo.attributes.position;pieces.dispose();
  for(let i=0;i<pos.count;i++){
    const x=pos.getX(i),y=pos.getY(i),z=pos.getZ(i);
    const vein=.091*Math.sin(4.1*x+6.3*y-3.8*z+seed)+.058*Math.sin(7.6*x+4.8*z+2.*y+seed*.73)
      +.026*Math.sin(15.*z-7.*x+5.*y);
    const crown=y>.50?.50+.46*(y-.50):y;
    const ledge=crown*(.91+.14*Math.sin(3*x-4*z));
    const fissure=.047*Math.abs(Math.sin(7.8*x-4.4*z+seed))+.026*Math.sin(9.*y+5.*z);
    pos.setXYZ(i,x*(1+vein)+.10*y,ledge+.16*x+.075*Math.sin(4*z+seed)+fissure,z*(1+.86*vein));
  }
  geo.computeVertexNormals();
  const m=mesh(g,geo,at,M.rock,tint);m.scale.set(...scale);m.rotation.y=heading;
}
function archedWindow(g,height,angle,r,scale){
  const a=group(g,[0,height,0]);a.rotation.y=angle;
  const frame=group(a,[0,0,-r]);frame.scale.setScalar(scale);
  function arch(w,h){
    const s=new T.Shape();s.moveTo(-w/2,0);s.lineTo(w/2,0);s.lineTo(w/2,h-w/2);
    s.absarc(0,h-w/2,w/2,0,Math.PI,false);s.closePath();return s;
  }
  plate(frame,arch(.270,.46),[0,0,-.035],.078,.011,M.stone,0x948887);
  plate(frame,arch(.203,.380),[0,.032,-.058],.020,.004,M.iron,0x40464a);
  plate(frame,arch(.157,.328),[0,.054,-.071],.010,.0025,M.glazed,0xc3986c);
  cube(frame,[0,.213,-.075],[.011,.314,.012],M.iron,0x47484c);
  cube(frame,[0,.234,-.075],[.154,.012,.012],M.iron,0x47484c);
  block(frame,[0,.004,-.056],[.325,.046,.168],.009,M.stone,0xaaa095);
}
export function beacon(){
  const set=new T.Group(), sea=new T.Group(),rand=stream(22871);
  const tower=group(set,[-.78,0,5.81]);
  reef(tower,[0,.005,0],[2.16,.95,1.50],.14,0x696473,4.2);
  for(let i=0;i<18;i++){
    const a=rand()*tau,r=1.5+rand()*1.12;
    reef(tower,[Math.cos(a)*r,-.12+rand()*.15,Math.sin(a)*r*.65],
      [.36+rand()*.55,.19+rand()*.36,.32+rand()*.52],rand()*tau,i%3?0x66616d:0x79717a,rand()*10);
  }
  for(const [x,z,s] of [[8.5,14,1.9],[-10.6,18,2.5],[16.4,26,3.1],[-19.1,32,3.4],[2.1,34,1.5]])
    reef(set,[x,-.27,z],[s*1.75,s*.40,s*.73],.43,0x696879,s);
  band(tower,[0,.18,0],[[.86,0],[.87,.15],[.83,.22],[.79,.32],[.71,.36]],
    M.stone,0x827a79,100);
  // A boat landing gives the island scale. The lowest stone step disappears into the swell.
  for(let i=0;i<9;i++){
    const step=block(tower,[.35+i*.121,.49-i*.055,-.72-i*.073],
      [.48,.12,.245],.016,M.stone,i%3?0x8a817a:0xa09589);step.rotation.y=-.90;
  }
  const railPoint=(i,y)=>[.54+i*.121,.49-i*.055+y,-.55-i*.073];
  for(const i of [0,4,8])cylinder(tower,railPoint(i,0),railPoint(i,.33),.014,.012,M.bronze,0x837c70,12);
  cylinder(tower,railPoint(0,.33),railPoint(8,.33),.013,.013,M.bronze,0x9e9180,14);
  band(tower,[0,.43,0],[[.77,0],[.78,.12],[.71,.21],[.69,.28],[.65,.31],[.63,.48],
    [.596,.86],[.55,1.44],[.494,2.08],[.447,2.69],[.444,2.78]],M.tower,0xd2bda7,120);
  for(const [h,r] of [[.72,.69],[1.58,.575],[3.13,.465]]){
    band(tower,[0,h,0],[[r+.012,0],[r+.027,.016],[r+.026,.040],[r+.004,.064]],M.stone,0xaa9894,112);
  }
  archedWindow(tower,1.20,.30,.589,1.0);
  archedWindow(tower,2.15,-.11,.510,.78);
  archedWindow(tower,2.67,1.87,.462,.60);
  band(tower,[0,3.185,0],[[.443,0],[.462,.060],[.548,.107],[.613,.157],[.667,.181],
    [.684,.202],[.680,.245],[.640,.258],[0,.258]],M.stone,0xaa9690,128);
  for(let i=0;i<16;i++){
    const a=tau*i/16,unit=[Math.cos(a),Math.sin(a)];
    const p=(r,y)=>[unit[0]*r,y,unit[1]*r];
    cylinder(tower,p(.455,3.14),p(.637,3.388),.023,.032,M.iron,0x545257);
    cylinder(tower,p(.641,3.43),p(.641,3.76),.009,.009,M.iron,0x55595a,10);
  }
  for(const h of [3.54,3.744])torus(tower,[0,h,0],.641,.0095,M.bronze,0x85776a,[Math.PI/2,0,0],112);
  band(tower,[0,3.44,0],[[.42,0],[.462,.030],[.468,.068],[.428,.108],[.421,.136]],
    M.bronze,0x897568,100);
  for(let i=0;i<10;i++){
    const a=tau*i/10;
    cylinder(tower,[.417*Math.cos(a),3.52,.417*Math.sin(a)],
      [.406*Math.cos(a),4.21,.406*Math.sin(a)],.016,.013,M.iron,0x555a60,14);
  }
  // The lantern is hollow. Cut Fresnel prisms surround a luminous core behind the mullions.
  const lantern=group(tower,[0,3.87,0]);
  const bulb=mesh(lantern,new T.SphereGeometry(.135,48,32),[0,0,0],M.lamp,0xffe1a7);bulb.scale.y=1.26;
  for(let i=-4;i<=4;i++){
    const y=i*.048,r=.207-.006*Math.abs(i);
    band(lantern,[0,y,0],[[r-.025,-.021],[r,-.017],[r+.007,-.005],[r-.016,.019],[r-.025,.022]],
      M.prism,0xecc58a,100);
  }
  for(const h of [3.58,4.16])torus(tower,[0,h,0],.411,.010,M.brass,0xb39874,[Math.PI/2,0,0],96);
  band(tower,[0,4.17,0],[[.414,0],[.495,.043],[.522,.071],[.514,.094],[.453,.116],[.401,.171],
    [.314,.259],[.189,.331],[.076,.382],[.047,.421],[0,.429]],M.bronze,0x84766e,112);
  for(let i=0;i<10;i++){
    const a=tau*i/10;
    for(const [r1,y1,r2,y2] of [[.482,4.270,.322,4.420],[.322,4.420,.079,4.545]]){
      cylinder(tower,[r1*Math.cos(a),y1,r1*Math.sin(a)],[r2*Math.cos(a),y2,r2*Math.sin(a)],
        .007,.005,M.bronze,0xa58e77,8);
    }
  }
  cylinder(tower,[0,4.57,0],[0,4.81,0],.019,.004,M.brass,0x9f8b71,20);
  mesh(tower,new T.SphereGeometry(.043,24,18),[0,4.626,0],M.brass,0xb69e70);
  const ocean=new T.PlaneGeometry(1,1,230,184);
  ocean.rotateX(-Math.PI/2);
  // More geometry near the tracking camera, with the outer rows falling toward the horizon.
  const pos=ocean.attributes.position;
  for(let i=0;i<pos.count;i++){
    const u=pos.getX(i)*2,v=pos.getZ(i)+.5;
    pos.setXYZ(i,Math.sign(u)*(Math.abs(u)*13+Math.abs(u)**3*82),0,-17.+16*v+117*v*v);
  }
  mesh(sea,ocean,[0,0,0],M.water,0x364657);
  return {beacon:set,sea};
}
