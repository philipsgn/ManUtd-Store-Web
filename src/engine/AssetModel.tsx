import { useEffect, useMemo, useState } from 'react';
import { useThree } from '@react-three/fiber';
import { Html } from '@react-three/drei';
import { CuboidCollider, RigidBody } from '@react-three/rapier';
import * as THREE from 'three';
import { disposeObject3D } from './dispose';
import { loadGltfScene } from './loaders';
import { useSettingsStore } from '../stores/useSettingsStore';
import { useTourStore } from '../stores/useTourStore';

interface ColliderBoxSpec {
  id: string;
  center: [number, number, number];
  halfExtents: [number, number, number];
}

export interface AssetModelProps {
  glbPath: string;
  fallbackSize?: [number, number, number];
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number | [number, number, number];
  generateColliders?: boolean;
  castShadow?: boolean;
  receiveShadow?: boolean;
  name?: string;
  showPlaceholderLabel?: boolean;
  centerAtOrigin?: boolean;
}

/**
 * Loads a Draco/Meshopt/KTX2 `.glb` asset with automatic `COL_*` collider mapping, GPU disposal,
 * optional X/Z origin centering, and a 1:1m wireframe fallback when the `.glb` fails to load.
 */
export function AssetModel({
  glbPath,
  fallbackSize = [1, 1, 1],
  position = [0, 0, 0],
  rotation = [0, 0, 0],
  scale = 1,
  generateColliders = false,
  castShadow = true,
  receiveShadow = true,
  name,
  showPlaceholderLabel = true,
  centerAtOrigin = false,
}: AssetModelProps) {
  const { gl } = useThree();
  const incrementLoading = useTourStore((s) => s.incrementLoading);
  const decrementLoading = useTourStore((s) => s.decrementLoading);
  const reduceSeatDensity = useSettingsStore((s) => s.reduceSeatDensity);

  const [loadedScene, setLoadedScene] = useState<THREE.Group | null>(null);
  const [colliders, setColliders] = useState<ColliderBoxSpec[]>([]);
  const [hasError, setHasError] = useState(false);

  useEffect(() => {
    let active = true;
    let settled = false;
    let ownedScene: THREE.Group | null = null;

    const finishLoading = () => {
      if (!settled) {
        settled = true;
        decrementLoading();
      }
    };

    setLoadedScene(null);
    setColliders([]);
    setHasError(false);
    incrementLoading();

    loadGltfScene(glbPath, gl)
      .then((gltf) => {
        if (!active) {
          disposeObject3D(gltf.scene);
          finishLoading();
          return;
        }

        const root = gltf.scene;
        root.updateMatrixWorld(true);

        if (centerAtOrigin) {
          const renderBox = new THREE.Box3();
          const meshBox = new THREE.Box3();
          root.traverse((obj) => {
            if ((obj as THREE.Mesh).isMesh && !obj.name.startsWith('COL_')) {
              meshBox.setFromObject(obj);
              if (!meshBox.isEmpty()) {
                renderBox.union(meshBox);
              }
            }
          });
          if (!renderBox.isEmpty()) {
            const center = new THREE.Vector3();
            renderBox.getCenter(center);
            const yShift = renderBox.min.y > 0.15 || renderBox.min.y < -0.5 ? -renderBox.min.y : 0;
            root.position.set(-center.x, yShift, -center.z);
            root.updateMatrixWorld(true);
          }
        }

        const extractedColliders: ColliderBoxSpec[] = [];
        const tempBox = new THREE.Box3();
        const boxCenter = new THREE.Vector3();
        const boxSize = new THREE.Vector3();

        root.traverse((obj) => {
          if (obj.name.startsWith('COL_')) {
            obj.visible = false;
            if (generateColliders) {
              tempBox.setFromObject(obj);
              if (!tempBox.isEmpty()) {
                tempBox.getCenter(boxCenter);
                tempBox.getSize(boxSize);
                if (boxSize.x > 0.01 && boxSize.y > 0.01 && boxSize.z > 0.01) {
                  extractedColliders.push({
                    id: `${obj.name}-${extractedColliders.length}`,
                    center: [boxCenter.x, boxCenter.y, boxCenter.z],
                    halfExtents: [boxSize.x / 2, boxSize.y / 2, boxSize.z / 2],
                  });
                }
              }
            }
            return;
          }

          if ((obj as THREE.Mesh).isMesh) {
            obj.castShadow = castShadow;
            obj.receiveShadow = receiveShadow;
            const inst = obj as THREE.InstancedMesh;
            if (inst.isInstancedMesh) {
              inst.computeBoundingBox();
              inst.computeBoundingSphere();
              obj.frustumCulled = false;
              if (inst.count > 500) {
                inst.userData.__origCount = inst.count;
                if (useSettingsStore.getState().reduceSeatDensity) {
                  inst.count = Math.max(250, Math.floor(inst.count * 0.45));
                }
              }
            } else {
              obj.frustumCulled = true;
            }
          } else if ((obj as THREE.Light).isLight) {
            // Blender physical candela lights exported via KHR_lights_punctual blow out R3F scenes
            const light = obj as THREE.Light;
            light.intensity = 0;
            light.castShadow = false;
            light.visible = false;
          }
        });

        ownedScene = root;
        setLoadedScene(root);
        setColliders(extractedColliders);
        finishLoading();
      })
      .catch(() => {
        if (active) {
          setHasError(true);
        }
        finishLoading();
      });

    return () => {
      active = false;
      finishLoading();
      disposeObject3D(ownedScene);
      ownedScene = null;
    };
  }, [
    glbPath,
    gl,
    generateColliders,
    castShadow,
    receiveShadow,
    centerAtOrigin,
    incrementLoading,
    decrementLoading,
  ]);

  useEffect(() => {
    if (!loadedScene) return;
    loadedScene.traverse((obj) => {
      const inst = obj as THREE.InstancedMesh;
      if (inst.isInstancedMesh && typeof inst.userData.__origCount === 'number') {
        const orig = inst.userData.__origCount as number;
        inst.count = reduceSeatDensity ? Math.max(250, Math.floor(orig * 0.45)) : orig;
      }
    });
  }, [loadedScene, reduceSeatDensity]);

  const edgesGeometry = useMemo(() => {
    const [w, h, d] = fallbackSize;
    const box = new THREE.BoxGeometry(w, h, d);
    const edges = new THREE.EdgesGeometry(box);
    box.dispose();
    return edges;
  }, [fallbackSize]);

  useEffect(() => {
    return () => {
      edgesGeometry.dispose();
    };
  }, [edgesGeometry]);

  const [, fh] = fallbackSize;

  return (
    <group position={position} rotation={rotation} scale={scale} name={name}>
      {loadedScene && <primitive object={loadedScene} />}

      {loadedScene && generateColliders && colliders.length > 0 && (
        <RigidBody type="fixed" colliders={false}>
          {colliders.map((col) => (
            <CuboidCollider
              key={col.id}
              args={col.halfExtents}
              position={col.center}
            />
          ))}
        </RigidBody>
      )}

      {hasError && (
        <group position={[0, fh / 2, 0]}>
          <lineSegments geometry={edgesGeometry}>
            <lineBasicMaterial color="#D4AF37" />
          </lineSegments>
          {showPlaceholderLabel && (
            <Html center distanceFactor={10} position={[0, fh / 2 + 0.25, 0]}>
              <div className="pointer-events-none whitespace-nowrap rounded border border-gold/60 bg-black/85 px-2 py-0.5 font-mono text-[10px] text-gold shadow">
                {glbPath}
              </div>
            </Html>
          )}
        </group>
      )}
    </group>
  );
}
