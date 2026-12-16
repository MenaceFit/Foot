import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
window.renderCross = function (opt) {
  const { size = 640, fps = 30, dur = 2.4, color = '#ff1f1f' } = opt;
  const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  r.setSize(size, size); r.setClearColor(0, 0);
  r.toneMapping = THREE.ACESFilmicToneMapping; r.outputColorSpace = THREE.SRGBColorSpace; r.toneMappingExposure = 0.85;
  document.body.appendChild(r.domElement);
  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(r);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  const cam = new THREE.PerspectiveCamera(30, 1, 0.1, 100); cam.position.set(0, 0, 8.2);
  const a = 0.34, b = 1.25, s = new THREE.Shape();
  const P = [[-a,b],[a,b],[a,a],[b,a],[b,-a],[a,-a],[a,-b],[-a,-b],[-a,-a],[-b,-a],[-b,a],[-a,a]]
    .map(([x, y]) => [(x - y) * Math.SQRT1_2, (x + y) * Math.SQRT1_2]);
  s.moveTo(...P[0]); P.slice(1).forEach(p => s.lineTo(...p)); s.closePath();
  const geo = new THREE.ExtrudeGeometry(s, { depth: 0.7, bevelEnabled: true, bevelThickness: 0.16,
    bevelSize: 0.14, bevelSegments: 10, curveSegments: 8 });
  geo.center();
  const mat = new THREE.MeshPhysicalMaterial({ color, roughness: 0.22, metalness: 0.05, clearcoat: 1,
    clearcoatRoughness: 0.08, sheen: 0.3 });
  mat.envMapIntensity = 0.55;
  const side = new THREE.MeshPhysicalMaterial({ color: '#7a0000', roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.1 });
  side.envMapIntensity = 0.5;
  const m = new THREE.Mesh(geo, [mat, side]); scene.add(m);
  const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(-3, 4, 6); scene.add(key);
  const rim = new THREE.DirectionalLight(0xffb0a0, 2.5); rim.position.set(4, -2, -3); scene.add(rim);
  scene.add(new THREE.AmbientLight(0xffffff, 0.35));
  const back = (x, k = 2.2) => 1 + (k + 1) * Math.pow(x - 1, 3) + k * Math.pow(x - 1, 2);
  const out = [], N = Math.round(dur * fps), IN = 0.3;
  for (let i = 0; i < N; i++) {
    const t = i / fps, u = Math.min(1, t / IN), e = back(u);
    const sc = t < IN ? 1.75 + (1 - 1.75) * e : 1 + 0.03 * Math.sin((t - IN) * 3);
    m.scale.setScalar(sc);
    m.rotation.y = (t < IN ? (1 - e) * -3.6 : 0) + 0.38 * Math.min(1, t / IN) + 0.18 * Math.sin((t - IN) * 2.6) * Math.min(1, t / 0.6);
    m.rotation.x = (t < IN ? (1 - e) * 0.9 : 0) - 0.22 * Math.min(1, t / IN) + 0.08 * Math.sin((t - IN) * 1.9);
    m.rotation.z = (t < IN ? (1 - e) * -0.6 : 0);
    r.render(scene, cam); out.push(r.domElement.toDataURL('image/png'));
  }
  return out;
};
