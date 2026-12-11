import {T,MAT as M,mesh,group,cube,block,band,torus,cylinder,cord,plate,studs,stream,tau} from './props.mjs';

function column(owner,x,z){
  const g=group(owner,[x,0,z]);
  cube(g,[0,.041,0],[.29,.082,.29],M.iron,0x50545c);
  band(g,[0,0,0],[[.12,.08],[.132,.092],[.12,.115],[.095,.131],[.088,.23],[.112,.248],
    [.111,.269],[.082,.28],[.061,.44],[.055,2.48],[.066,2.54],[.084,2.566],[.092,2.607],
    [.079,2.644],[.095,2.72],[.120,2.756],[.132,2.783]],M.iron,0x485659,40);
  for(let i=0;i<8;i++){
    const a=tau*i/8,dx=Math.cos(a),dz=Math.sin(a);
    cylinder(g,[dx*.060,.40,dz*.060],[dx*.054,2.46,dz*.054],.0058,.0048,M.iron,0x626a65,7);
  }
  for(const h of [.256,2.576])torus(g,[0,h,0],h<1?.110:.089,.0049,M.brass,0x9e885e,[Math.PI/2,0,0],40);
  cube(g,[0,2.822,0],[.28,.092,.27],M.iron,0x69736b);
  for(const s of [-1,1]){
    const br=group(g,[0,0,0]);br.rotation.y=s*Math.PI/2;
    cord(br,[[.028,2.26,0],[.091,2.40,0],[.27,2.54,0],[.50,2.65,0],[.754,2.83,0]],
      .023,M.iron,0x5a6663);
    torus(br,[.318,2.691,0],.11,.012,M.iron,0x5c6864,[0,0,0],38);
    cylinder(br,[.022,2.73,0],[.76,2.815,0],.019,.014,M.iron,0x647069);
  }
}
function pendant(g,x,y,z){
  cylinder(g,[x,3.23,z],[x,y+.19,z],.012,.012,M.iron,0x525753,10);
  band(g,[x,y,z],[[.011,.225],[.039,.162],[.098,.139],[.166,.100],[.226,.075],
    [.238,.060],[.231,.048],[.150,.051]],M.enamel,0x62716f,54);
  band(g,[x,y,z],[[.110,.055],[.119,.039],[.113,-.001],[.081,-.071],[.037,-.091],[0,-.096]],
    M.lamp,0xfacd87,54);
  torus(g,[x,y+.053,z],.224,.006,M.brass,0xb79c6a,[Math.PI/2,0,0],54);
}
function bench(g,x,z){
  const b=group(g,[x,0,z]);b.rotation.y=Math.PI/2;
  for(const s of [-1,1]){
    cord(b,[[s*.67,.04,-.22],[s*.67,.32,-.17],[s*.67,.42,.00],[s*.67,.34,.19],[s*.67,.032,.25]],
      .026,M.iron,0x5c6059);
    cylinder(b,[s*.67,.30,-.13],[s*.67,.89,-.28],.018,.014,M.iron,0x5e6561);
  }
  for(let i=0;i<4;i++)
    block(b,[0,.448,-.148+i*.104],[1.73,.047,.083],.010,M.wood,i%2?0x866447:0x77583f);
  for(let i=0;i<3;i++)
    block(b,[0,.596+i*.11,-.202-i*.032],[1.73,.080,.037],.008,M.wood,0x7c6047);
}
function clock(g){
  const c=group(g,[-.74,2.12,3.88]);
  cylinder(c,[0,.29,0],[0,.96,0],.014,.014,M.iron,0x4f5557);
  torus(c,[0,.354,0],.036,.008,M.brass,0xba9b69,[0,0,0],28);
  const shell=group(c,[0,0,0]);shell.rotation.x=Math.PI/2;
  band(shell,[0,0,0],[[0,-.087],[.259,-.086],[.283,-.078],[.291,-.064],[.287,.057],
    [.279,.080],[.264,.089],[.242,.086],[.238,.073],[0,.073]],M.bronze,0xaa9268,96);
  for(const sign of [-1,1]){
    const d=mesh(c,new T.CircleGeometry(.253,96),[0,0,.089*sign],M.dial,0xeee0b8);
    if(sign<0)d.rotation.y=Math.PI;
    torus(c,[0,0,.090*sign],.256,.006,M.brass,0xc4ac75,[0,0,0],90);
    const face=group(c,[0,0,.093*sign]);if(sign<0)face.rotation.y=Math.PI;
    for(const [length,w,a] of [[.132,.013,1.34],[.207,.009,-.79]]){
      const holder=group(face,[0,0,0]);holder.rotation.z=a;
      const shape=new T.Shape();shape.moveTo(-w*.52,-.035);shape.lineTo(-w,.027);
      shape.lineTo(-w*.58,length*.73);shape.lineTo(0,length);shape.lineTo(w*.58,length*.73);
      shape.lineTo(w,.027);shape.lineTo(w*.52,-.035);shape.closePath();
      plate(holder,shape,[0,0,0],.002,.0008,M.iron,0x384348);
    }
    studs(face,[[0,0,.005]],.012,M.brass,0x92754f);
  }
}

function stationDetails(set){
  const sign=group(set,[-1.34,2.24,13.30]);sign.rotation.y=-.14;
  block(sign,[0,0,0],[1.34,.415,.055],.020,M.iron,0x415054);
  const face=mesh(sign,new T.PlaneGeometry(1.30,.383),[0,0,-.031],M.sign,0xe9dbba);
  face.rotation.y=Math.PI;
  for(const x of [-.48,.48]){
    cylinder(sign,[x,.215,0],[x,.89,0],.009,.009,M.iron,0x68706a,10);
    torus(sign,[x,.203,0],.026,.006,M.brass,0xa19172,[0,0,0],24);
  }
  const signal=group(set,[4.37,-.41,25.2]);
  cube(signal,[0,.16,0],[.31,.32,.31],M.stone,0x858180);
  cylinder(signal,[0,.21,0],[0,2.47,0],.064,.045,M.iron,0x586467,18);
  block(signal,[0,2.44,0],[.337,.701,.18],.058,M.iron,0x485153);
  for(const [y,k,c] of [[2.60,M.enamel,0x525862],[2.29,M.lamp,0xf7b864]]){
    const lens=mesh(signal,new T.SphereGeometry(.096,24,16),[0,y,-.112],k,c);lens.scale.z=.32;
    torus(signal,[0,y,-.099],.103,.010,M.bronze,0x726b60,[0,0,0],32);
  }
  const bridge=group(set,[2.26,0,33.6]);
  for(const x of [-4.32,4.32]){
    for(const z of [-.62,.62]){
      cube(bridge,[x,1.67,z],[.16,3.44,.15],M.iron,0x525d63);
      cylinder(bridge,[x,2.1,z],[x-Math.sign(x)*1.16,3.46,z],.046,.046,M.iron,0x5c6367,8);
    }
  }
  cube(bridge,[0,3.43,0],[9.2,.20,1.52],M.iron,0x63646f);
  for(const z of [-.68,.68]){
    cube(bridge,[0,4.10,z],[9.2,.068,.055],M.iron,0x6b706d);
    for(let j=0;j<14;j++){
      const x=-4.50+j*.65;
      cylinder(bridge,[x,3.55,z],[x+.64,4.09,z],.017,.017,M.iron,0x6c7271,8);
      cylinder(bridge,[x,4.09,z],[x+.64,3.55,z],.017,.017,M.iron,0x6c7271,8);
    }
  }
}

export function platform(){
  const set=new T.Group(),floor=new T.Group();
  cube(floor,[-1.84,-.111,13],[5.62,.22,57],M.paving,0x636370);
  cube(set,[.99,-.215,13],[.16,.43,57],M.stone,0x7b7980);
  cube(set,[.795,.002,13],[.063,.004,57],M.enamel,0xaa926a);
  cube(set,[2.95,-.468,15],[3.88,.084,66],M.ballast,0x504e5d);
  cube(set,[6.76,-.05,17],[3.32,.18,58],M.stone,0x6a6473);
  for(const x of [2.02,3.46]){
    cube(set,[x,-.317,14],[.13,.026,65],M.steel,0x766d75);
    cube(set,[x,-.266,14],[.038,.088,65],M.iron,0x55555f);
    cube(set,[x,-.219,14],[.080,.027,65],M.steel,0x99999c);
  }
  for(let j=-25;j<=83;j++){
    cube(set,[2.74,-.381,j*.57],[2.27,.091,.151],M.wood,j%3?0x614f50:0x675954);
    for(const x of [2.02,3.46]){
      cube(set,[x,-.333,j*.57],[.256,.016,.138],M.iron,0x585761);
      if(j>=-6 && j<49)for(const dx of [-.091,.091]){
        cube(set,[x+dx,-.318,j*.57],[.037,.017,.040],M.steel,0x797473);
      }
    }
  }
  // Corrugated roof, longitudinal I-beams and openwork bracket capitals.
  for(const x of [-3.68,.03]){
    cube(set,[x,2.91,12],[.096,.155,44],M.iron,0x586263);
    for(const y of [2.83,2.995])cube(set,[x,y,12],[.165,.021,44],M.iron,0x727872);
  }
  for(const [x,tilt,w] of [[-2.83,.13,2.97],[-.04,-.13,2.69]]){
    const roof=cube(set,[x,3.43,12],[w,.082,44],M.slate,0x637078);roof.rotation.z=tilt;
    for(let j=0;j<7;j++){
      const xx=(j-3)*w/7;
      cube(set,[x+xx,3.365+tilt*xx,12],[.036,.040,44],M.iron,0x576364);
    }
  }
  for(let i=-2;i<=9;i++){
    const z=i*3.75;
    column(set,-.16,z);column(set,-3.62,z);
    const g=group(set,[0,0,z]);
    cylinder(g,[-4.04,3.19,0],[-1.27,3.56,0],.046,.045,M.iron,0x626a67);
    cylinder(g,[-1.27,3.56,0],[1.14,3.20,0],.045,.039,M.iron,0x626a67);
    cylinder(g,[-3.79,2.96,0],[.64,2.96,0],.024,.024,M.iron,0x616864);
    for(let j=0;j<5;j++){
      const x=-3.6+j*.84;
      cylinder(g,[x,2.97,0],[x+.43,3.29,0],.014,.012,M.iron,0x616864,8);
      cylinder(g,[x+.43,3.29,0],[x+.84,2.97,0],.012,.014,M.iron,0x616864,8);
    }
    pendant(set,-1.05,2.60,z+1.74);
    if((i+10)%3===0)bench(set,-2.84,z+1.1);
  }
  clock(set);
  stationDetails(set);
  // The station facade has inset lit windows, separate sash bars, cornices and sill stones.
  const rand=stream(9214);
  for(const [x,side,offset] of [[-4.33,1,0],[7.99,-1,.83]]){
    cube(set,[x,1.49,14],[.23,3.80,53],M.stone,side>0?0x726875:0x635c6a);
    for(let i=-3;i<11;i++){
      const z=i*3.6+offset,c=rand()>.26?0xbb996d:0x4e5860;
      cube(set,[x+side*.131,1.37,z],[.074,1.36,1.63],M.iron,0x444953);
      const door=side>0 && (i==1 || i==5 || i==8);
      const paneY=door?1.19:1.37,paneH=door?1.68:1.22;
      if(door)cube(set,[x+side*.150,1.07,z],[.081,2.08,1.65],M.wood,0x514c50);
      cube(set,[x+side*.177,paneY,z],[.018,paneH,1.51],M.glazed,c);
      cube(set,[x+side*.191,1.37,z],[.021,1.25,.035],M.iron,0x59545b);
      cube(set,[x+side*.191,1.64,z],[.021,.036,1.54],M.iron,0x59545b);
      cube(set,[x+side*.194,.698,z],[.17,.068,1.77],M.stone,0x918382);
      cube(set,[x+side*.189,paneY+paneH*.5+.061,z],[.13,.11,1.77],M.stone,0x857c81);
      if(door){
        for(const dz of [-.94,.94])cube(set,[x+side*.183,1.03,z+dz],[.19,2.06,.13],M.stone,0x837780);
        cube(set,[x+side*.23,.055,z],[.46,.11,2.06],M.stone,0x867e82);
        cube(set,[x+side*.226,.86,z+.23],[.046,.19,.024],M.brass,0xb49b73);
      }
    }
    cube(set,[x,3.17,14],[.55,.16,54],M.stone,0x827882);
  }
  return {platform:set,paving:floor};
}
