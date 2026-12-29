/* Lazy texture table for the ez-tree generator: only the bark and leaves that are used get downloaded. */
import * as THREE from 'three';
const loader = new THREE.TextureLoader(), BASE = 'assets/img/world/', cache = {};
function load(file, srgb) {
  if (!cache[file]) {
    const t = loader.load(BASE + file, () => window.dispatchEvent(new Event('world:texture')));
    t.premultiplyAlpha = true; t.anisotropy = 4;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    cache[file] = t;
  }
  return cache[file];
}
const BARK = { pine: 'bark-pine', oak: 'bark-oak', birch: 'bark-oak', willow: 'bark-oak' };
export function getBarkTexture(barkType, fileType, scale = { x: 1, y: 1 }) {
  if (fileType === 'ao' || fileType === 'roughness') return null;
  const t = load((BARK[barkType] || 'bark-oak') + (fileType === 'normal' ? '-normal.jpg' : '.jpg'), fileType === 'color');
  t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.RepeatWrapping; t.repeat.x = scale.x; t.repeat.y = 1 / scale.y;
  return t;
}
const LEAF = { pine: 'pine', oak: 'oak', ash: 'ash', aspen: 'ash' };
export function getLeafTexture(leafType) {
  const t = load('leaves-' + (LEAF[leafType] || 'oak') + '.png', true);
  t.generateMipmaps = false; t.minFilter = THREE.LinearFilter;      /* keeps thin needles from fading out at a distance */
  return t;
}
