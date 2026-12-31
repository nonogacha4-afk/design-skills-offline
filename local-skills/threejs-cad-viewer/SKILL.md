---
name: threejs-cad-viewer
description: Build zero-CDN, fully offline Three.js HTML viewers for CAD parts (.glb, .gltf, .stl) exported from build123d, CadQuery, or trimesh. Use when asked to preview, rotate, inspect, slice (cross-section), or measure 3D CAD models in a browser without internet or Blender.
---

# Offline Three.js CAD Viewer

Create lightweight, zero-CDN 3D inspection viewers for CAD models exported from `text-to-cad` (`build123d` / `threejs-materials`) or `geometry-extra` (`trimesh`).

## Offline Bundle Assets (`vendor/three/`)

This bundle ships pinned `three@0.188.0` locally under `<bundle-root>/vendor/three/`:

- `build/three.module.js` (+ `build/three.core.js` when present)
- `examples/jsm/controls/OrbitControls.js`
- `examples/jsm/loaders/GLTFLoader.js`
- `examples/jsm/loaders/STLLoader.js`
- `examples/jsm/environments/RoomEnvironment.js`
- `examples/jsm/utils/BufferGeometryUtils.js`
- `LICENSE`

**Rules:**
- NEVER reference `unpkg`, `jsdelivr`, `cdnjs`, or any external URL.
- Always copy `<bundle-root>/vendor/three` next to the generated `viewer.html` (so the viewer folder is completely self-contained).
- Serve via local HTTP (`python -m http.server 8000` inside the viewer folder) because browsers block ES module imports on `file://`.

## CAD Export Workflow (No Blender Needed)

1. Export manufacturing source: `part.step` (and `part.dxf` if 2D drawing requested).
2. Export web preview mesh: `part.glb` (preferred — preserves materials/colors) or `part.stl` (geometry only).
   - If you only have `.stl`/`.obj`, convert to `.glb` with `trimesh` from the `geometry-extra` runtime.
3. Generate `viewer.html` with:
   - Local `<script type="importmap">` pointing to `./vendor/three/build/three.module.js` and `./vendor/three/examples/jsm/`.
   - `OrbitControls` with damping, auto-center, and bounding-box camera framing.
   - `PMREMGenerator` + `RoomEnvironment` studio lighting + hemisphere + directional light.
   - Clean engineering HUD: bounding-box size (`X × Y × Z mm`), wireframe toggle, reset camera, and cross-section clipping slider (`renderer.localClippingEnabled = true`).

## Minimal Offline `viewer.html` Template

```html
<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>Offline CAD Viewer</title>
  <style>
    html,body{margin:0;height:100%;overflow:hidden;font-family:system-ui,sans-serif;background:#1b1f27;color:#eef2f7}
    #hud{position:fixed;top:12px;left:12px;background:rgba(20,24,32,.85);padding:10px 14px;border-radius:8px;font-size:13px;line-height:1.6}
    #hud button,#hud input{margin-top:4px}
    #hud button{background:#2d6cdf;color:#fff;border:0;border-radius:6px;padding:4px 10px;cursor:pointer;margin-right:6px}
  </style>
  <script type="importmap">
  {
    "imports": {
      "three": "./vendor/three/build/three.module.js",
      "three/addons/": "./vendor/three/examples/jsm/"
    }
  }
  </script>
</head>
<body>
  <div id="hud">
    <div><strong>모델:</strong> <span id="name">part.glb</span></div>
    <div><strong>외곽 치수(mm):</strong> <span id="dims">-</span></div>
    <div>
      <button id="wire">와이어프레임</button>
      <button id="reset">시점 초기화</button>
    </div>
    <div>
      <label>단면(Z): <input id="clip" type="range" min="0" max="100" value="100" /></label>
    </div>
  </div>
  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
    import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
    import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

    const MODEL = './part.glb'; // or swap loader to STLLoader for .stl
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#222732');

    const camera = new THREE.PerspectiveCamera(40, innerWidth / innerHeight, 0.1, 10000);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(innerWidth, innerHeight);
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.localClippingEnabled = true;
    document.body.appendChild(renderer.domElement);

    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.add(new THREE.GridHelper(200, 20, '#445066', '#2e3545'));

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;

    const clipPlane = new THREE.Plane(new THREE.Vector3(0, -1, 0), 1e6);
    let root = null, box = null, wireOn = false;

    function fitCamera(b) {
      const size = b.getSize(new THREE.Vector3());
      const center = b.getCenter(new THREE.Vector3());
      const maxDim = Math.max(size.x, size.y, size.z, 1);
      const dist = maxDim * 1.8;
      camera.position.set(center.x + dist, center.y + dist * 0.75, center.z + dist);
      controls.target.copy(center);
      controls.update();
      document.getElementById('dims').textContent = `${size.x.toFixed(1)} × ${size.y.toFixed(1)} × ${size.z.toFixed(1)}`;
    }

    new GLTFLoader().load(MODEL, (gltf) => {
      root = gltf.scene;
      root.traverse((o) => {
        if (o.isMesh && o.material) {
          o.material.clippingPlanes = [clipPlane];
          o.material.side = THREE.DoubleSide;
        }
      });
      scene.add(root);
      box = new THREE.Box3().setFromObject(root);
      fitCamera(box);
    });

    document.getElementById('wire').onclick = () => {
      wireOn = !wireOn;
      root?.traverse((o) => { if (o.isMesh && o.material) o.material.wireframe = wireOn; });
    };
    document.getElementById('reset').onclick = () => box && fitCamera(box);
    document.getElementById('clip').oninput = (e) => {
      if (!box) return;
      const t = Number(e.target.value) / 100;
      clipPlane.constant = THREE.MathUtils.lerp(box.min.y, box.max.y + 0.01, t);
    };

    addEventListener('resize', () => {
      camera.aspect = innerWidth / innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(innerWidth, innerHeight);
    });

    (function animate() {
      requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    })();
  </script>
</body>
</html>
```

## Notes
- For `.stl` files, replace `GLTFLoader` with `STLLoader` from `three/addons/loaders/STLLoader.js` and wrap the loaded `BufferGeometry` in a `MeshStandardMaterial({ color: '#c4cdd9', metalness: 0.35, roughness: 0.45, clippingPlanes: [clipPlane], side: THREE.DoubleSide })`.
- Check orientation if your CAD tool exports Z-up vs Y-up (`root.rotation.x = -Math.PI / 2`).
