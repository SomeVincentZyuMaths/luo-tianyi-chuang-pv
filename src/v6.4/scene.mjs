import {T, fixed, group, place, rod} from '../v4/scene.mjs';
import {buildWindow} from '../v6.2/scene.mjs';
import {writeSets} from '../v6.2/sets.mjs';
import {observatory} from '../v6.3/observatory.mjs';
import {platform} from '../v6.3/platform.mjs';
import {beacon} from '../v6.3/beacon.mjs';

// A little brass reading lamp is visible from the street through the arched aperture.
const table = group(fixed, [1.49, -1.47, -2.28]);
function turned(parent,profile,color,material) {
  return place(parent,new T.LatheGeometry(profile.map(([r,h])=>new T.Vector2(r,h)),72),
               [0,0,0],color,material);
}
turned(table,[[.0,.76],[.245,.76],[.266,.773],[.271,.79],[.262,.809],[0,.812]],0x897063,2);
for(let i=0;i<3;i++){
  const a=i*Math.PI*2/3+.35;
  rod(table,[.22*Math.cos(a),.012,.22*Math.sin(a)],[.115*Math.cos(a),.762,.115*Math.sin(a)],.016,0x775c56,2,.024);
}
const lamp=group(table,[0,.812,0]);
turned(lamp,[[0,.002],[.098,.002],[.111,.013],[.106,.027],[.084,.035],[.075,.041],
             [.043,.049],[.024,.071],[.018,.094],[.016,.265],[.025,.281],[.031,.31]],0xa88b62,5);
for(const h of [.066,.245,.265])turned(lamp,[[.019,h],[.023,h+.004],[.019,h+.010]],0xc0a475,5);
const shade=turned(lamp,[[.065,.289],[.096,.304],[.136,.339],[.156,.39],[.151,.437],
              [.129,.474],[.084,.502],[.044,.518],[.033,.528],[.016,.527]],0xffdca0,46);
const p=shade.geometry.attributes.position;
for(let i=0;i<p.count;i++){
  const x=p.getX(i),z=p.getZ(i),a=Math.atan2(x,z);
  const w=1+.032*Math.cos(12*a)*Math.sin(Math.PI*(p.getY(i)-.288)/.242);
  p.setXYZ(i,x*w,p.getY(i),z*w);
}
shade.geometry.computeVertexNormals();
turned(lamp,[[.035,.521],[.042,.524],[.041,.531],[.032,.535],[0,.54]],0x998462,5);
buildWindow(128,84);
writeSets('locations',{observatory:observatory(),...platform(),...beacon()});
