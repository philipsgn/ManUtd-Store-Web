import * as THREE from 'three';
import {
  DRACOLoader,
  GLTFLoader,
  KTX2Loader,
  MeshoptDecoder,
  type GLTF,
} from 'three-stdlib';
import { assetUrl } from '../utils/assetUrl';

let dracoLoader: DRACOLoader | null = null;
let ktx2Loader: KTX2Loader | null = null;
let ktx2Detected = false;
let sharedGltfLoader: GLTFLoader | null = null;

/**
 * Returns a configured singleton GLTFLoader wired with local /draco/, Meshopt, and /ktx2/ decoders.
 */
export function getConfiguredGLTFLoader(gl?: THREE.WebGLRenderer): GLTFLoader {
  if (!dracoLoader) {
    dracoLoader = new DRACOLoader();
    dracoLoader.setDecoderPath(assetUrl('/draco/'));
  }

  if (!ktx2Loader) {
    ktx2Loader = new KTX2Loader();
    ktx2Loader.setTranscoderPath(assetUrl('/ktx2/'));
  }

  if (gl && !ktx2Detected) {
    try {
      ktx2Loader.detectSupport(gl);
      ktx2Detected = true;
    } catch {
      // Headless / test environments without full WebGL extensions gracefully continue
    }
  }

  if (!sharedGltfLoader) {
    sharedGltfLoader = new GLTFLoader();
    sharedGltfLoader.setDRACOLoader(dracoLoader);
    sharedGltfLoader.setKTX2Loader(ktx2Loader);
    const meshoptApi =
      typeof MeshoptDecoder === 'function' ? MeshoptDecoder() : MeshoptDecoder;
    sharedGltfLoader.setMeshoptDecoder(meshoptApi);
  }

  return sharedGltfLoader;
}

/** Loads a `.glb`/`.gltf` asset asynchronously using the shared configured loader. */
export async function loadGltfScene(url: string, gl?: THREE.WebGLRenderer): Promise<GLTF> {
  const loader = getConfiguredGLTFLoader(gl);
  return loader.loadAsync(assetUrl(url));
}

/** Disposes cached decoder worker pools when tearing down the 3D engine. */
export function disposeLoaders(): void {
  dracoLoader?.dispose();
  ktx2Loader?.dispose();
  dracoLoader = null;
  ktx2Loader = null;
  ktx2Detected = false;
  sharedGltfLoader = null;
}
