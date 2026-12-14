// Physical dimensions in metres. Positive Z faces the main casement.
import {T, fixed, group, place, rod} from '../v4/scene.mjs';
import {RoundedBoxGeometry, survey, compass} from '../v6.2/sets.mjs';
import {armillary} from '../v6.3/observatory.mjs';
import {MAT} from '../v6.3/props.mjs';
import '../v6.2/scene.mjs';

const wood = 60, brass = 61, atlas = 62, dial = 63, globe = 64;
const scale = 65, page = 66, paint = 67, sky = 68, walnut = 69;
const tau = Math.PI*2;
function board(parent, at, size, radius, pigment, kind = wood) {
  return place(parent, new RoundedBoxGeometry(...size, 2, radius), at, pigment, kind);
}

// The desk and observatory inserts have their own material indices and UVs.
// Bring their original meshes into the room's shadow and material passes.
function mount(model, materials) {
  model.traverse(item => {
    if (!item.isMesh) return;
    const {color, kind} = item.userData;
    item.userData = {color, kind: materials[kind] ?? paint, grain: 1, part: 0};
    const uv = item.geometry.getAttribute('uv');
    if (uv) item.geometry.setAttribute('paintUV', uv);
  });
}

// Light the desk with the small table lamp. Keep the globe's silhouette clear.
const sconce = fixed.children.find(child => child.isGroup && child.position.x === 2.32);
sconce.removeFromParent();
const wall = group(fixed, [3.79, .47, -1.34]);
wall.rotation.y = -Math.PI/2;

function ring(radius, thickness, depth, color, material = brass) {
  place(wall, new T.TorusGeometry(radius, thickness, 12, 160),
        [0, 0, depth], color, material);
}

// Recessed round light. The sky shader samples the world ray through this opening.
place(wall, new T.CircleGeometry(.821, 160), [0, 0, .009], 0xffffff, sky);
ring(.872, .077, .075, 0x443138, walnut);
ring(.858, .041, .124, 0x876345, brass);
ring(.803, .022, .097, 0xb89b67);
ring(.918, .010, .121, 0xac895f);
ring(.950, .016, .071, 0x553842, wood);
for (let i = 0; i < 96; i++) {
  const angle = i*tau/96;
  const long = i % 8 === 0;
  const index = board(wall, [.853*Math.sin(angle), .853*Math.cos(angle), .165],
                      [long ? .010 : .004, long ? .044 : .017, .003], .001,
                      long ? 0xecc784 : 0x432f27, long ? brass : paint);
  index.rotation.z = -angle;
  if (long) {
    place(wall, new T.SphereGeometry(.012, 12, 8),
          [.912*Math.sin(angle), .912*Math.cos(angle), .13], 0xc8ae7a, brass);
  }
}
for (const side of [-1, 1]) {
  board(wall, [side*1.068, -.42, .043], [.065, 3.02, .085], .006, 0x574047);
  board(wall, [side*1.068, -.42, .088], [.012, 3.02, .008], .003, 0x9e7950, brass);
}
for (let i = -3; i <= 3; i++) {
  board(wall, [i*.358, -1.471, .05], [.348, .964, .087], .008, 0x45353c);
  board(wall, [i*.358, -1.46, .093], [.281, .84, .032], .011, 0x312939);
}
board(wall, [0, -.98, .075], [2.45, .075, .18], .009, 0x654337);
board(wall, [0, -.961, .170], [2.45, .008, .006], .002, 0xc1965e, brass);

const desk = group(fixed, [2.11, -.66, -1.18]);
board(desk, [0, -.036, 0], [1.38, .072, 1.62], .016, 0x75463b, walnut);
board(desk, [0, -.086, 0], [1.33, .028, 1.58], .009, 0x3b252c);
board(desk, [0, -.068, 0], [1.355, .007, 1.595], .003, 0xb59460, brass);
for (const side of [-1, 1]) {
  for (const x of [-.56,.56]) {
    const z = side*.70;
    rod(desk, [x, -.81, z], [x, -.085, z], .038, 0x493138, wood, .061);
    for (const y of [-.72, -.27, -.16]) {
      rod(desk, [x, y, z], [x, y+.022, z], y < -.5 ? .049 : .068, 0xa18055, brass);
    }
  }
  board(desk, [-.572, -.16, side*.355], [.106, .145, .681], .006, 0x563632);
  place(desk, new T.SphereGeometry(.023, 12, 8), [-.64, -.16, side*.355], 0xc39860, brass);
}

const paper = group(desk, [-.323, .001, .017]);
paper.rotation.y = Math.PI*.5;
paper.scale.setScalar(.79);
survey(paper);
compass(paper);
mount(paper, {1: atlas, 2: page, 3: brass, 4: dial});
const instrument = armillary(desk, [.369, -.006, .185]);
instrument.rotation.y = -1.09;
instrument.scale.setScalar(.90);
mount(instrument, {
  [MAT.brass]: brass, [MAT.bronze]: brass, [MAT.wood]: walnut,
  [MAT.globe]: globe, [MAT.marks]: scale
});
const books = group(desk, [.28, .001, -.474]);
for (const [i, color] of [0x3a444e, 0x732f37, 0x34473d].entries()) {
  const book = group(books, [0, i*.078, -.018*i]);
  book.rotation.y = -.16 + .14*i;
  board(book, [0,.036,0], [.287,.06,.38], .004, 0xc4a87a, page);
  for (const y of [.004,.070]) board(book, [0,y,0], [.31,.008,.395], .003, color);
  board(book, [-.152,.037,0], [.026,.072,.397], .009, color);
  for (const z of [-.164,-.14,.14,.164]) {
    board(book, [-.164,.037,z], [.006,.066,.009], .002, 0xcc9e57, brass);
  }
}

// The shared scene entry serializes the augmented fixed group once.
await import('../v7/scene.mjs');
