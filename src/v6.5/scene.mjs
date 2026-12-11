import {glazing} from '../v4/scene.mjs';
import '../v6.2/scene.mjs';

// Both the fixed light and the casement have a true plane, including underneath their putty.
for (const pane of glazing.children) {
  const geometry=pane.geometry;
  const positions=geometry.getAttribute('position');
  for (let i=0;i<positions.count;i++) positions.setZ(i,.002);
  geometry.computeVertexNormals();
}
await import('../v6.4/scene.mjs');
