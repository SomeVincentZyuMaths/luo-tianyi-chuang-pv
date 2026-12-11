import {T} from '../v4/scene.mjs';
import {mesh,group,block,lathe,cylinder,cord,patch} from '../v6.2/sets.mjs';
export {T,mesh,group,block,lathe,cylinder,cord,patch};
export const MAT={brass:1,bronze:2,velvet:3,wood:4,stone:5,enamel:6,glass:7,marks:8,
  globe:9,dial:10,lamp:11,steel:12,paving:13,water:14,rock:15,tower:16,prism:17,
  iron:18,slate:19,glazed:20,ballast:21,sign:22};
export const tau=2*Math.PI;
export const vec=p=>new T.Vector3(...p);
export function cube(g,p,s,k,c){
  return mesh(g,new T.BoxGeometry(...s),p,k,c);
}
export function torus(g,p,r,t,k,c,rotation=[0,0,0],segs=72){
  const m=mesh(g,new T.TorusGeometry(r,t,8,segs),p,k,c);
  m.rotation.set(...rotation);return m;
}
export function plate(g,shape,p,thickness,r,k,c){
  return mesh(g,new T.ExtrudeGeometry(shape,{depth:thickness,bevelEnabled:r>0,bevelSize:r,
    bevelThickness:r,bevelSegments:3,curveSegments:22}),p,k,c);
}
export function band(g,at,profile,k,c,segments=96){return lathe(g,at,profile,k,c,segments);}
export function studs(g,positions,r,k,c) {
  for(const p of positions)mesh(g,new T.SphereGeometry(r,10,7),p,k,c);
}
export function stream(seed){
  return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
}
