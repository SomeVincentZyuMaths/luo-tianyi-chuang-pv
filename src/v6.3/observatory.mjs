import {T,MAT as M,mesh,group,block,cube,band,torus,cord,cylinder,studs,tau} from './props.mjs';

function circleMount(room){
  const cx=-.27,cy=1.07,z=1.54,rx=.91,ry=.92;
  // Open masonry surround. The galaxy is visible through a real round aperture.
  const p=[],st=[];
  for(let i=0;i<128;i++){
    const edge=a=>{
      const x=Math.cos(a),y=Math.sin(a);
      const scale=Math.min(4.8/Math.max(.001,Math.abs(x)),(y>=0?3.1:2.0)/Math.max(.001,Math.abs(y)));
      return [[cx+x*rx,cy+y*ry,z],[cx+x*scale,cy+y*scale,z]];
    };
    const a=edge(tau*i/128),b=edge(tau*(i+1)/128);
    for(const v of [a[0],b[0],a[1],b[0],b[1],a[1]]){p.push(...v);st.push(v[0],v[1]);}
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(p,3));geo.setAttribute('uv',new T.Float32BufferAttribute(st,2));geo.computeVertexNormals();
  mesh(room,geo,[0,0,0],M.stone,0x655b70);
  for(const [r,th,d,k,c] of [[.921,.043,-.011,M.stone,0x9d8990],[.991,.014,-.038,M.bronze,0x92715a],
       [1.012,.025,.005,M.stone,0x746773],[.902,.011,.077,M.brass,0xab8f65]]){
    torus(room,[cx,cy,z+d],r,th,k,c,[0,0,0],140);
  }
  for(let j=0;j<16;j++){
    const a=tau*j/16;
    cylinder(room,[cx+Math.cos(a)*.942,cy+Math.sin(a)*.942,z-.035],
      [cx+Math.cos(a)*.986,cy+Math.sin(a)*.986,z-.019],.004,.003,M.stone,0x68596b);
  }
  block(room,[0,-.050,.55],[6,.11,3.3],.019,M.wood,0x594348);
  block(room,[0,.135,.87],[4.7,.065,.60],.018,M.stone,0x83707a);
  const atlas=group(room,[.55,.167,.85]);atlas.rotation.y=-.20;
  for(const [j,c] of [0x48565c,0x705052].entries()){
    const book=group(atlas,[.018*j,.071*j,0]);book.rotation.y=.09*j;
    block(book,[0,.033,0],[.38,.045,.254],.004,M.stone,0xb39b7e);
    for(const h of [.004,.060])block(book,[0,h,0],[.402,.009,.268],.004,M.wood,c);
    block(book,[0,.032,-.132],[.40,.062,.020],.008,M.enamel,c);
    for(const x of [-.146,-.116,.119,.149])cube(book,[x,.033,-.143],[.004,.045,.004],M.brass,0xa18c68);
  }
  for(const s of [-1,1]){
    cube(room,[s*2.14,.98,.40],[.48,2.45,3.54],M.wood,0x393546);
    for(let i=0;i<4;i++)
      cube(room,[s*(1.93+.061*i),1.05,.72],[.033,2.6,.22],M.bronze,0x625260);
  }
}

export function observatory(){
  const room=new T.Group();circleMount(room);
  armillary(room,[-.34,0,.04]);
  return room;
}

export function armillary(room, position){
  const base=group(room,position);
  // Three claw feet, stepped rosewood base and a fluted central stem.
  for(let i=0;i<3;i++){
    const a=tau*i/3+.33;
    const foot=group(base,[Math.cos(a)*.16,0,Math.sin(a)*.16]);foot.rotation.y=-a;
    block(foot,[.052,.040,0],[.17,.066,.108],.022,M.wood,0x6e4338);
    band(foot,[.089,.010,0],[[.037,0],[.043,.005],[.042,.014],[.031,.021]],M.brass,0x9b825b,40);
  }
  band(base,[0,.045,0],[[.001,0],[.230,0],[.244,.012],[.245,.026],[.226,.043],
    [.199,.046],[.188,.061],[.161,.067],[.123,.075],[.106,.089],[.104,.098],[0,.100]],M.wood,0x744e3d);
  band(base,[0,.071,0],[[.224,0],[.236,.002],[.236,.006],[.225,.009]],M.brass,0xbfa16c);
  band(base,[0,.14,0],[[.096,0],[.102,.016],[.074,.029],[.065,.048],[.060,.117],
    [.049,.165],[.064,.176],[.071,.194],[.064,.209],[.042,.232],[.045,.316],[.060,.330]],
    M.brass,0xb0925c);
  for(let i=0;i<20;i++){
    const a=tau*i/20,point=(r,h)=>[r*Math.cos(a),h,r*Math.sin(a)];
    cylinder(base,point(.065,.19),point(.055,.303),.0038,.0031,M.bronze,0x806744,8);
  }
  const center=group(base,[0,.873,0]);
  const saddle=new T.CatmullRomCurve3(Array.from({length:39},(_,i)=>{
    const a=Math.PI*(1.02+.96*i/38);return new T.Vector3(.448*Math.cos(a),.434*Math.sin(a),.014);
  }));
  mesh(center,new T.TubeGeometry(saddle,85,.020,12,false),[0,0,0],M.bronze,0x9b7955);
  function circle(radius,width,depth,rotation,color,drive=0){
    const g=group(center,[0,0,0]);g.rotation.set(...rotation);
    const t=depth/2;
    band(g,[0,0,0],[[radius-width,-t],[radius-.003,-t],[radius,-t+.003],[radius,t-.003],
      [radius-.003,t],[radius-width,t],[radius-width-.002,t-.002],[radius-width-.002,-t+.002],[radius-width,-t]],
      M.marks,color,144);
    torus(g,[0,t-.002,0],radius-.003,.0027,M.brass,0xd9ba7b,[Math.PI/2,0,0],128);
    for(const m of g.children)m.userData.seed=drive;
  }
  circle(.427,.033,.020,[1.43,.17,-.20],0xbb9b63);
  circle(.380,.025,.014,[.20,.33,-.40],0xb39157,1);
  circle(.339,.029,.014,[-.59,.18,.62],0xc8aa68,2);
  circle(.297,.016,.013,[1.10,-.56,-.77],0xa88953);
  const axis=[.107,.300,.057];
  cylinder(center,axis.map(v=>-v),axis,.010,.011,M.brass,0xd1b77a,24);
  for(const s of [-1,1]){
    const x=.443*s;
    cylinder(center,[x-.024,0,.012],[x+.024,0,.012],.028,.026,M.brass,0xc6a374,32);
    studs(center,[[s*.111,s*.311,s*.059]],.023,M.brass,0xd0aa73);
  }
  const globe=mesh(center,new T.SphereGeometry(.196,96,64),[0,0,0],M.globe,0x304953);
  globe.rotation.set(.16,-.47,-.36);
  globe.userData.seed=3;
  torus(center,[0,0,0],.198,.003,M.brass,0xb7a36b,[.91,.30,.37],100);
  // An index arm, a fine adjuster and a pearl at its north end.
  cylinder(center,[-.292,.19,-.20],[-.14,.31,-.139],.005,.008,M.brass,0xd0ad72);
  studs(center,[[-.14,.31,-.139]],.015,M.enamel,0xc2c3aa);
  return base;
}
