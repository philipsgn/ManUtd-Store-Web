import { useEffect, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { AssetModel } from '../engine/AssetModel';
import { useTourStore } from '../stores/useTourStore';
import type { InspectPayload } from '../types/data';

const INTERACT_RADIUS_M = 2.9;

export interface InteractiveExhibitProps {
  glbPath: string;
  localPosition: [number, number, number];
  fallbackSize: [number, number, number];
  payload: InspectPayload;
}

/**
 * Interactive 3D exhibit wrapper mounting a room `.glb` prop with a floor spotlight ring,
 * click-to-inspect support, and `[E]` proximity registration in `useTourStore`.
 */
export function InteractiveExhibit({
  glbPath,
  localPosition,
  fallbackSize,
  payload,
}: InteractiveExhibitProps) {
  const groupRef = useRef<THREE.Group | null>(null);
  const ringMatRef = useRef<THREE.MeshBasicMaterial | null>(null);
  const worldVecRef = useRef(new THREE.Vector3());
  const isNearRef = useRef(false);
  const accumRef = useRef(0);

  const setNearbyExhibit = useTourStore((s) => s.setNearbyExhibit);
  const openInspectModal = useTourStore((s) => s.openInspectModal);

  const ringOuterR = Math.max(0.65, Math.max(fallbackSize[0], fallbackSize[2]) * 0.65);

  useEffect(() => {
    return () => {
      if (
        isNearRef.current &&
        useTourStore.getState().nearbyExhibit?.id === payload.id
      ) {
        setNearbyExhibit(null);
      }
    };
  }, [payload.id, setNearbyExhibit]);

  useFrame((state, delta) => {
    const group = groupRef.current;
    if (!group) return;

    if (ringMatRef.current) {
      const pulse = 0.55 + Math.sin(state.clock.elapsedTime * 3.2) * 0.2;
      ringMatRef.current.opacity = isNearRef.current ? 0.9 : pulse * 0.45;
      ringMatRef.current.color.set(isNearRef.current ? '#D4AF37' : '#DA291C');
    }

    accumRef.current += delta;
    if (accumRef.current < 0.16) return;
    accumRef.current = 0;

    group.getWorldPosition(worldVecRef.current);
    const [px, py, pz] = useTourStore.getState().playerPosition;
    const dist = Math.hypot(
      px - worldVecRef.current.x,
      py - worldVecRef.current.y,
      pz - worldVecRef.current.z,
    );

    const withinRange = dist <= INTERACT_RADIUS_M;
    if (withinRange && !isNearRef.current) {
      isNearRef.current = true;
      setNearbyExhibit(payload);
    } else if (!withinRange && isNearRef.current) {
      isNearRef.current = false;
      if (useTourStore.getState().nearbyExhibit?.id === payload.id) {
        setNearbyExhibit(null);
      }
    }
  });

  return (
    <group
      ref={groupRef}
      position={localPosition}
      onClick={(e) => {
        e.stopPropagation();
        openInspectModal(payload);
      }}
      name={`exhibit-${payload.id}`}
    >
      <AssetModel
        glbPath={glbPath}
        position={[0, 0, 0]}
        fallbackSize={fallbackSize}
        centerAtOrigin
      />

      {/* Floor Interaction Halo Ring */}
      <mesh position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[ringOuterR * 0.84, ringOuterR, 36]} />
        <meshBasicMaterial
          ref={ringMatRef}
          color="#DA291C"
          transparent
          opacity={0.4}
          side={2}
          depthWrite={false}
        />
      </mesh>
    </group>
  );
}
