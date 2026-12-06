import { Html } from '@react-three/drei';
import { CuboidCollider, RigidBody } from '@react-three/rapier';
import i18nJson from '../data/i18n.json';
import type { I18nData } from '../types/data';
import { useSettingsStore } from '../stores/useSettingsStore';
import { AssetModel } from './AssetModel';

const i18n = i18nJson as I18nData;

/**
 * Phase 2 1:1m calibration room featuring a flat Rapier floor, perimeter walls,
 * a 1.20m x 2.40m doorway passage test, live Draco `.glb` assets, and a 404 wireframe toggle.
 */
export function CalibrationRoomScene() {
  const language = useSettingsStore((s) => s.language);
  const showPlaceholderDemo = useSettingsStore((s) => s.showPlaceholderDemo);
  const t = i18n[language];

  return (
    <group name="calibration-room-1to1m">
      {/* Ground floor 30m x 30m + outer safety bounds */}
      <RigidBody type="fixed" colliders={false}>
        <CuboidCollider args={[15, 0.1, 15]} position={[0, -0.1, 0]} />
        <CuboidCollider args={[15, 2.0, 0.25]} position={[0, 2.0, -15.25]} />
        <CuboidCollider args={[15, 2.0, 0.25]} position={[0, 2.0, 15.25]} />
        <CuboidCollider args={[0.25, 2.0, 15]} position={[-15.25, 2.0, 0]} />
        <CuboidCollider args={[0.25, 2.0, 15]} position={[15.25, 2.0, 0]} />
      </RigidBody>

      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow position={[0, 0, 0]}>
        <planeGeometry args={[30, 30]} />
        <meshStandardMaterial color="#18191e" roughness={0.85} metalness={0.05} />
      </mesh>
      <gridHelper args={[30, 30, '#DA291C', '#2c2d35']} position={[0, 0.004, 0]} />

      {/* Calibration partition at Z = -2.0m with exact 1.20m x 2.40m doorway (X in [-0.6, +0.6]) */}
      <RigidBody type="fixed" colliders={false} position={[0, 0, -2.0]}>
        {/* Left wall segment: X in [-7.0, -0.60] -> width 6.40m */}
        <CuboidCollider args={[3.2, 1.6, 0.12]} position={[-3.8, 1.6, 0]} />
        <mesh position={[-3.8, 1.6, 0]} castShadow receiveShadow>
          <boxGeometry args={[6.4, 3.2, 0.24]} />
          <meshStandardMaterial color="#25272e" roughness={0.75} />
        </mesh>

        {/* Right wall segment: X in [+0.60, +7.0] -> width 6.40m */}
        <CuboidCollider args={[3.2, 1.6, 0.12]} position={[3.8, 1.6, 0]} />
        <mesh position={[3.8, 1.6, 0]} castShadow receiveShadow>
          <boxGeometry args={[6.4, 3.2, 0.24]} />
          <meshStandardMaterial color="#25272e" roughness={0.75} />
        </mesh>

        {/* Top doorway lintel: X in [-0.60, +0.60], Y in [2.40, 3.20] */}
        <CuboidCollider args={[0.6, 0.4, 0.12]} position={[0, 2.8, 0]} />
        <mesh position={[0, 2.8, 0]} castShadow receiveShadow>
          <boxGeometry args={[1.2, 0.8, 0.24]} />
          <meshStandardMaterial color="#DA291C" roughness={0.5} />
        </mesh>

        {/* Visible jamb markers highlighting the 1.20m clear opening */}
        <mesh position={[-0.62, 1.2, 0]}>
          <boxGeometry args={[0.04, 2.4, 0.26]} />
          <meshStandardMaterial color="#FBE122" roughness={0.4} />
        </mesh>
        <mesh position={[0.62, 1.2, 0]}>
          <boxGeometry args={[0.04, 2.4, 0.26]} />
          <meshStandardMaterial color="#FBE122" roughness={0.4} />
        </mesh>

        <Html center distanceFactor={10} position={[0, 2.65, 0.16]}>
          <div className="pointer-events-none whitespace-nowrap rounded border border-gold/50 bg-neutral-950/90 px-2.5 py-0.5 text-[11px] font-semibold text-gold shadow">
            {t.hud.doorwayTestLabel}
          </div>
        </Html>
      </RigidBody>

      {/* Verified Draco `.glb` assets behind the 1.20m calibration doorway */}
      <AssetModel
        glbPath="/models/trophy/trophy_ucl.glb"
        fallbackSize={[0.9, 1.1, 0.9]}
        position={[-3.0, 0, -6.5]}
        generateColliders
      />
      <AssetModel
        glbPath="/models/munich/munich_clock_plaque.glb"
        fallbackSize={[2.2, 2.5, 0.5]}
        position={[0, 0, -8.5]}
        generateColliders
      />
      <AssetModel
        glbPath="/models/dressing/locker_unit.glb"
        fallbackSize={[0.9, 2.1, 0.6]}
        position={[3.0, 0, -6.5]}
        generateColliders
      />

      {/* Toggleable missing `.glb` path to verify graceful 1:1m wireframe Placeholder */}
      {showPlaceholderDemo && (
        <AssetModel
          glbPath="/models/test/placeholder_demo.glb"
          fallbackSize={[1.4, 1.8, 1.4]}
          position={[3.6, 0, 2.0]}
        />
      )}
    </group>
  );
}
