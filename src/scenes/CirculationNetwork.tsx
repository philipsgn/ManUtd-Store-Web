import { useEffect, useLayoutEffect, useMemo, useRef } from 'react';
import { CuboidCollider, RigidBody } from '@react-three/rapier';
import * as THREE from 'three';
import circulationJson from '../data/circulation.json';
import roomsJson from '../data/rooms.json';
import type { CirculationData, RoomData, WalkwayData } from '../types/data';
import { WayfindingSign } from './WayfindingSign';

const circulation = circulationJson as CirculationData;
const rooms = roomsJson as RoomData[];

type BucketKey = 'matte' | 'metal' | 'led';

interface InstanceItem {
  matrix: THREE.Matrix4;
  color: string;
}

interface ColliderBoxSpec {
  key: string;
  args: [number, number, number];
  position: [number, number, number];
  rotation?: [number, number, number];
}

const STYLE_COLORS: Record<WalkwayData['style'], { floor: string; wall: string }> = {
  tunnel: { floor: '#2a1618', wall: '#3c1518' },
  concrete: { floor: '#2a2e36', wall: '#3a404c' },
  glass: { floor: '#1e2833', wall: '#283d4f' },
  plaza: { floor: '#38342f', wall: '#4d463e' },
};

function computeSegmentBasis(
  start: [number, number, number],
  end: [number, number, number],
  thickness = 0.24,
) {
  const s = new THREE.Vector3(...start);
  const e = new THREE.Vector3(...end);
  const delta = e.clone().sub(s);
  const length = Math.max(0.5, delta.length());
  const horizLength = Math.hypot(delta.x, delta.z);

  const forward = delta.clone().normalize();
  const worldUp = new THREE.Vector3(0, 1, 0);
  const right = new THREE.Vector3().crossVectors(worldUp, forward);
  if (right.lengthSq() < 1e-5) {
    right.set(1, 0, 0);
  } else {
    right.normalize();
  }
  const up = new THREE.Vector3().crossVectors(forward, right).normalize();

  const basis = new THREE.Matrix4().makeBasis(right, up, forward);
  const quat = new THREE.Quaternion().setFromRotationMatrix(basis);
  const euler = new THREE.Euler().setFromQuaternion(quat);
  const center = s
    .clone()
    .add(e)
    .multiplyScalar(0.5)
    .addScaledVector(up, -thickness / 2);

  return { center, quat, euler, length, horizLength, dy: delta.y };
}

function pushLocalInstance(
  bucket: InstanceItem[],
  parentPos: THREE.Vector3,
  parentQuat: THREE.Quaternion,
  localPos: [number, number, number],
  scale: [number, number, number],
  color: string,
) {
  const worldPos = new THREE.Vector3(...localPos).applyQuaternion(parentQuat).add(parentPos);
  const matrix = new THREE.Matrix4().compose(
    worldPos,
    parentQuat,
    new THREE.Vector3(...scale),
  );
  bucket.push({ matrix, color });
}

function pushArchFrameInstances(
  matte: InstanceItem[],
  metal: InstanceItem[],
  parentPos: THREE.Vector3,
  parentQuat: THREE.Quaternion,
  width: number,
  height: number,
  zOffset: number,
) {
  const jambX = width / 2 + 0.08;
  pushLocalInstance(matte, parentPos, parentQuat, [-jambX, height / 2, zOffset], [0.16, height, 0.26], '#181b22');
  pushLocalInstance(matte, parentPos, parentQuat, [jambX, height / 2, zOffset], [0.16, height, 0.26], '#181b22');
  pushLocalInstance(matte, parentPos, parentQuat, [0, height + 0.1, zOffset], [width + 0.34, 0.2, 0.3], '#DA291C');
  pushLocalInstance(metal, parentPos, parentQuat, [0, 0.13, zOffset], [width, 0.03, 0.28], '#D4AF37');
}

function pushBalusterInstances(
  metal: InstanceItem[],
  parentPos: THREE.Vector3,
  parentQuat: THREE.Quaternion,
  halfW: number,
  length: number,
  height: number,
) {
  const count = Math.max(2, Math.floor(length / 2.6) + 1);
  for (let i = 0; i < count; i += 1) {
    const z = -length / 2 + (length * i) / Math.max(1, count - 1);
    pushLocalInstance(metal, parentPos, parentQuat, [-(halfW - 0.05), height / 2 + 0.08, z], [0.05, height, 0.05], '#272c36');
    pushLocalInstance(metal, parentPos, parentQuat, [halfW - 0.05, height / 2 + 0.08, z], [0.05, height, 0.05], '#272c36');
  }
}

interface InstancedBatchProps {
  geometry: THREE.BoxGeometry;
  material: THREE.MeshStandardMaterial;
  items: InstanceItem[];
}

function InstancedBatch({ geometry, material, items }: InstancedBatchProps) {
  const meshRef = useRef<THREE.InstancedMesh | null>(null);

  useLayoutEffect(() => {
    const mesh = meshRef.current;
    if (!mesh) return;
    const tempColor = new THREE.Color();
    items.forEach((item, idx) => {
      mesh.setMatrixAt(idx, item.matrix);
      mesh.setColorAt(idx, tempColor.set(item.color));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  }, [items]);

  if (items.length === 0) return null;

  return (
    <instancedMesh
      ref={meshRef}
      args={[geometry, material, items.length]}
      frustumCulled={false}
      receiveShadow
    />
  );
}

/**
 * Physical 1:1m walkable multi-floor stadium network:
 * batches ~700 architectural meshes into 3 GPU InstancedMesh draw calls
 * and consolidates all static floor/ramp/wall colliders inside one single RigidBody.
 */
export function CirculationNetwork() {
  const unitBox = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
  const materials = useMemo<Record<BucketKey, THREE.MeshStandardMaterial>>(
    () => ({
      matte: new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.72, metalness: 0.12 }),
      metal: new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.34, metalness: 0.65 }),
      led: new THREE.MeshStandardMaterial({
        color: '#ffffff',
        emissive: new THREE.Color('#ffe8c8'),
        emissiveIntensity: 1.05,
        roughness: 0.3,
      }),
    }),
    [],
  );

  useEffect(() => {
    return () => {
      unitBox.dispose();
      materials.matte.dispose();
      materials.metal.dispose();
      materials.led.dispose();
    };
  }, [unitBox, materials]);

  const { buckets, colliders } = useMemo(() => {
    const matte: InstanceItem[] = [];
    const metal: InstanceItem[] = [];
    const led: InstanceItem[] = [];
    const colSpecs: ColliderBoxSpec[] = [];

    // 1. Exterior Ground Slabs + Outer Perimeter Guard Walls
    const staticGround: Array<Omit<ColliderBoxSpec, 'key'> & { id: string }> = [
      { id: 'slab-west', args: [30, 0.5, 110], position: [-105, -0.5, 0] },
      { id: 'slab-east-n', args: [34.5, 0.5, 72.1], position: [100.5, -0.5, -37.9] },
      { id: 'slab-se-plaza', args: [28.75, 0.5, 37.9], position: [106.25, -0.5, 72.1] },
      { id: 'slab-se-road', args: [5.75, 0.5, 27.5], position: [71.75, -0.5, 82.5] },
      { id: 'slab-center-n', args: [70.5, 0.5, 72.1], position: [-4.5, -0.5, -37.9] },
      { id: 'slab-apron-w', args: [8.9, 0.5, 1.4], position: [-66.1, -0.5, 35.6] },
      { id: 'slab-apron-e', args: [59.6, 0.5, 1.4], position: [6.4, -0.5, 35.6] },
      { id: 'slab-far-south', args: [70.5, 0.5, 21], position: [-4.5, -0.5, 89] },
      { id: 'bound-n', args: [136, 4, 0.5], position: [0, 4, -106] },
      { id: 'bound-s', args: [136, 4, 0.5], position: [0, 4, 106] },
      { id: 'bound-w', args: [0.5, 4, 106], position: [-132, 4, 0] },
      { id: 'bound-e', args: [0.5, 4, 106], position: [136, 4, 0] },
    ];
    for (const s of staticGround) {
      colSpecs.push({ key: s.id, args: s.args, position: s.position });
    }

    // 2. Interior Room Floor Slabs
    for (const room of rooms) {
      if (room.id === 'stadium-hub') continue;
      const { min, max } = room.worldBounds;
      colSpecs.push({
        key: `floor-${room.id}`,
        args: [(max[0] - min[0]) / 2 + 0.35, 0.25, (max[2] - min[2]) / 2 + 0.35],
        position: [(min[0] + max[0]) / 2, room.floorLevel - 0.25, (min[2] + max[2]) / 2],
      });
    }

    // 3. Walkways & Corridors
    for (const walkway of circulation.walkways) {
      const seg = computeSegmentBasis(walkway.start, walkway.end, 0.24);
      const halfW = walkway.width / 2;
      const halfL = seg.length / 2 + 0.35;
      const rot: [number, number, number] = [seg.euler.x, seg.euler.y, seg.euler.z];
      const palette = STYLE_COLORS[walkway.style];

      colSpecs.push({
        key: `${walkway.id}-deck`,
        args: [halfW, 0.12, halfL],
        position: [seg.center.x, seg.center.y, seg.center.z],
        rotation: rot,
      });

      if (walkway.renderGeometry === false) {
        continue;
      }

      const leftRailWorld = new THREE.Vector3(-(halfW + 0.1), 0.65, 0)
        .applyQuaternion(seg.quat)
        .add(seg.center);
      const rightRailWorld = new THREE.Vector3(halfW + 0.1, 0.65, 0)
        .applyQuaternion(seg.quat)
        .add(seg.center);
      colSpecs.push(
        {
          key: `${walkway.id}-rail-l`,
          args: [0.1, 0.65, halfL],
          position: [leftRailWorld.x, leftRailWorld.y, leftRailWorld.z],
          rotation: rot,
        },
        {
          key: `${walkway.id}-rail-r`,
          args: [0.1, 0.65, halfL],
          position: [rightRailWorld.x, rightRailWorld.y, rightRailWorld.z],
          rotation: rot,
        },
      );

      pushLocalInstance(matte, seg.center, seg.quat, [0, 0, 0], [walkway.width, 0.24, seg.length + 0.6], palette.floor);
      pushLocalInstance(metal, seg.center, seg.quat, [-(halfW - 0.06), 0.14, 0], [0.08, 0.05, seg.length + 0.5], '#D4AF37');
      pushLocalInstance(metal, seg.center, seg.quat, [halfW - 0.06, 0.14, 0], [0.08, 0.05, seg.length + 0.5], '#D4AF37');

      if (walkway.enclosed) {
        pushLocalInstance(matte, seg.center, seg.quat, [-(halfW + 0.06), walkway.height / 2, 0], [0.12, walkway.height, seg.length + 0.4], palette.wall);
        pushLocalInstance(matte, seg.center, seg.quat, [halfW + 0.06, walkway.height / 2, 0], [0.12, walkway.height, seg.length + 0.4], palette.wall);
        pushLocalInstance(matte, seg.center, seg.quat, [0, walkway.height + 0.06, 0], [walkway.width + 0.24, 0.14, seg.length + 0.4], '#181b22');
        pushLocalInstance(led, seg.center, seg.quat, [0, walkway.height - 0.03, 0], [0.25, 0.04, Math.max(0.8, seg.length - 0.6)], '#fff4e0');
        pushArchFrameInstances(matte, metal, seg.center, seg.quat, walkway.width, walkway.height, -(seg.length / 2));
        pushArchFrameInstances(matte, metal, seg.center, seg.quat, walkway.width, walkway.height, seg.length / 2);
      } else {
        pushLocalInstance(metal, seg.center, seg.quat, [-(halfW - 0.05), 0.55, 0], [0.06, 0.06, seg.length + 0.4], '#9aa4b2');
        pushLocalInstance(metal, seg.center, seg.quat, [halfW - 0.05, 0.55, 0], [0.06, 0.06, seg.length + 0.4], '#9aa4b2');
        pushBalusterInstances(metal, seg.center, seg.quat, halfW, seg.length, 0.5);
      }
    }

    // 4. Multi-Flight Physical Staircases + Intermediate Landings
    const identityQuat = new THREE.Quaternion();
    for (const staircase of circulation.staircases) {
      staircase.flights.forEach((flight, idx) => {
        const seg = computeSegmentBasis(flight.start, flight.end, 0.24);
        const halfW = flight.width / 2;
        const halfL = seg.length / 2 + 0.35;
        const rot: [number, number, number] = [seg.euler.x, seg.euler.y, seg.euler.z];

        if (idx > 0) {
          const prevEnd = staircase.flights[idx - 1].end;
          const lx = (prevEnd[0] + flight.start[0]) / 2;
          const ly = flight.start[1] - 0.12;
          const lz = (prevEnd[2] + flight.start[2]) / 2;
          const lw = Math.max(flight.width + 1.2, Math.abs(flight.start[0] - prevEnd[0]) + 2.4);
          const ld = Math.max(flight.width + 1.2, Math.abs(flight.start[2] - prevEnd[2]) + 2.4);

          colSpecs.push({
            key: `${staircase.id}-landing-${idx}`,
            args: [lw / 2, 0.12, ld / 2],
            position: [lx, ly, lz],
          });
          pushLocalInstance(matte, new THREE.Vector3(lx, ly, lz), identityQuat, [0, 0, 0], [lw, 0.24, ld], '#2a2e36');
        }

        colSpecs.push({
          key: `${staircase.id}-f${idx}-ramp`,
          args: [halfW, 0.12, halfL],
          position: [seg.center.x, seg.center.y, seg.center.z],
          rotation: rot,
        });

        const leftRailWorld = new THREE.Vector3(-(halfW + 0.1), 0.7, 0)
          .applyQuaternion(seg.quat)
          .add(seg.center);
        const rightRailWorld = new THREE.Vector3(halfW + 0.1, 0.7, 0)
          .applyQuaternion(seg.quat)
          .add(seg.center);
        colSpecs.push(
          {
            key: `${staircase.id}-f${idx}-rl`,
            args: [0.1, 0.7, halfL],
            position: [leftRailWorld.x, leftRailWorld.y, leftRailWorld.z],
            rotation: rot,
          },
          {
            key: `${staircase.id}-f${idx}-rr`,
            args: [0.1, 0.7, halfL],
            position: [rightRailWorld.x, rightRailWorld.y, rightRailWorld.z],
            rotation: rot,
          },
        );

        pushLocalInstance(matte, seg.center, seg.quat, [0, 0, 0], [flight.width, 0.24, seg.length + 0.4], '#242830');
        pushLocalInstance(metal, seg.center, seg.quat, [-(halfW - 0.05), 0.92, 0], [0.07, 0.07, seg.length + 0.3], '#DA291C');
        pushLocalInstance(metal, seg.center, seg.quat, [halfW - 0.05, 0.92, 0], [0.07, 0.07, seg.length + 0.3], '#DA291C');
        pushBalusterInstances(metal, seg.center, seg.quat, halfW, seg.length, 0.86);

        const stepCount = Math.max(4, Math.min(28, Math.round(Math.abs(seg.dy) / 0.18)));
        const yaw = Math.atan2(
          flight.end[0] - flight.start[0],
          flight.end[2] - flight.start[2],
        );
        const stepQuat = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, yaw, 0));
        const stepDepth = Math.max(0.28, seg.horizLength / stepCount) + 0.05;

        for (let stepIdx = 0; stepIdx < stepCount; stepIdx += 1) {
          const t = (stepIdx + 0.5) / stepCount;
          const sx = flight.start[0] + (flight.end[0] - flight.start[0]) * t;
          const sy = flight.start[1] + (flight.end[1] - flight.start[1]) * t;
          const sz = flight.start[2] + (flight.end[2] - flight.start[2]) * t;
          pushLocalInstance(
            matte,
            new THREE.Vector3(sx, sy + 0.05, sz),
            stepQuat,
            [0, 0, 0],
            [flight.width - 0.16, 0.12, stepDepth],
            '#3c424d',
          );
        }
      });
    }

    return {
      buckets: { matte, metal, led },
      colliders: colSpecs,
    };
  }, []);

  return (
    <group name="circulation-network">
      {/* Single Consolidated Fixed RigidBody for All Grounds, Rooms, Corridors & Ramps */}
      <RigidBody type="fixed" colliders={false} name="circulation-static-physics">
        {colliders.map((c) => (
          <CuboidCollider
            key={c.key}
            args={c.args}
            position={c.position}
            rotation={c.rotation}
          />
        ))}
      </RigidBody>

      {/* 3 Consolidated GPU InstancedMesh Draw Calls (~700 boxes merged cleanly) */}
      <InstancedBatch geometry={unitBox} material={materials.matte} items={buckets.matte} />
      <InstancedBatch geometry={unitBox} material={materials.metal} items={buckets.metal} />
      <InstancedBatch geometry={unitBox} material={materials.led} items={buckets.led} />

      {/* Wall-Mounted 3D Wayfinding Signs */}
      {circulation.signs.map((sign) => (
        <WayfindingSign key={sign.id} sign={sign} />
      ))}
    </group>
  );
}
