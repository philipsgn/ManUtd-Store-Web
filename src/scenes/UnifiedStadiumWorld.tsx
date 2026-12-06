import { Sky } from '@react-three/drei';
import roomsJson from '../data/rooms.json';
import worldJson from '../data/world.json';
import type { RoomData, WorldConfig } from '../types/data';
import { AssetModel } from '../engine/AssetModel';
import { PlayerController } from '../engine/PlayerController';
import { useSettingsStore } from '../stores/useSettingsStore';
import { CirculationNetwork } from './CirculationNetwork';
import { ProximityZoneStreamer } from './ProximityZoneStreamer';

const rooms = roomsJson as RoomData[];
const worldConfig = worldJson as WorldConfig;

const FLOODLIGHT_TOWERS: [number, number, number][] = [
  [-65, 42, -45],
  [65, 42, -45],
  [-65, 42, 45],
  [65, 42, 45],
];

/**
 * 100% Unified Continuous 1:1m Old Trafford Stadium World:
 * combines the central pitch, stands, roof trusses, East plaza & surrounding site context
 * with multi-floor walkable staircases/corridors, proximity-streamed 20 interior zones,
 * and a single persistent 1.75m PlayerController.
 */
export function UnifiedStadiumWorld() {
  const quality = useSettingsStore((s) => s.quality);
  const lightingMode = useSettingsStore((s) => s.lightingMode);
  const shadowsEnabled = quality === 'high';
  const hubRoom = rooms.find((room) => room.id === 'stadium-hub');

  if (!hubRoom) return null;

  const glbLayers = [hubRoom.glbPath, ...hubRoom.extraGlbPaths];
  const initialSpawn: [number, number, number] = [
    hubRoom.spawnPoint[0],
    0,
    hubRoom.spawnPoint[2],
  ];

  return (
    <group name="unified-old-trafford-world">
      {lightingMode === 'day' ? (
        <>
          <color attach="background" args={['#9ab4cf']} />
          <fog attach="fog" args={['#b8c9da', 165, 430]} />
          <Sky
            distance={450000}
            sunPosition={[80, 48, 60]}
            inclination={0.48}
            turbidity={6}
            rayleigh={1.6}
          />
          <hemisphereLight args={['#cfe0f5', '#2a3d24', 0.65]} />
          <directionalLight
            position={[65, 85, 50]}
            intensity={2.2}
            color="#fff6e6"
            castShadow={shadowsEnabled}
            shadow-mapSize={[1024, 1024]}
            shadow-camera-left={-85}
            shadow-camera-right={85}
            shadow-camera-top={85}
            shadow-camera-bottom={-85}
            shadow-camera-near={10}
            shadow-camera-far={240}
          />
          <directionalLight position={[-60, 45, -55]} intensity={0.55} color="#bcd4f5" />
        </>
      ) : (
        <>
          <color attach="background" args={['#060a14']} />
          <fog attach="fog" args={['#091020', 145, 390]} />
          <hemisphereLight args={['#3b527a', '#101812', 0.45]} />
          {FLOODLIGHT_TOWERS.map((pos, idx) => {
            const yawToCenter = Math.atan2(-pos[0], -pos[2]);
            return (
              <group key={`floodlight-${idx}`}>
                <directionalLight
                  position={pos}
                  intensity={1.15}
                  color="#eef5ff"
                  castShadow={idx === 0 && shadowsEnabled}
                  shadow-mapSize={[1024, 1024]}
                  shadow-camera-left={-80}
                  shadow-camera-right={80}
                  shadow-camera-top={80}
                  shadow-camera-bottom={-80}
                  shadow-camera-near={10}
                  shadow-camera-far={200}
                />
                {/* Visible Stadium Floodlight LED Bank under Roof */}
                <group position={pos} rotation={[0, yawToCenter, 0]}>
                  <group rotation={[-0.42, 0, 0]}>
                    <mesh>
                      <boxGeometry args={[9.4, 2.2, 0.4]} />
                      <meshStandardMaterial color="#181c24" metalness={0.7} roughness={0.35} />
                    </mesh>
                    <mesh position={[0, 0, 0.22]}>
                      <boxGeometry args={[8.8, 1.8, 0.08]} />
                      <meshStandardMaterial
                        color="#ffffff"
                        emissive="#e6f0ff"
                        emissiveIntensity={2.2}
                      />
                    </mesh>
                  </group>
                </group>
              </group>
            );
          })}
        </>
      )}

      {/* Always-Loaded Outer Stadium & Site Context Layers */}
      {glbLayers.map((path, index) => (
        <AssetModel
          key={path}
          glbPath={path}
          centerAtOrigin={false}
          castShadow={false}
          receiveShadow={index === 0}
          fallbackSize={
            index === 0
              ? [worldConfig.pitch.length, 0.2, worldConfig.pitch.width]
              : hubRoom.boundsMeters
          }
          name={`hub-layer-${index}`}
        />
      ))}

      {/* Physical Corridors, Multi-Flight Concrete Staircases, South Cutout & 3D Signs */}
      <CirculationNetwork />

      {/* Distance-Streamed 20 Interior Zones + 6 Lazy Exhibit Modules */}
      <ProximityZoneStreamer />

      {/* Single Continuous 1.75m Visitor Across All 21 Zones & 6 Floors */}
      <PlayerController spawnPosition={initialSpawn} />
    </group>
  );
}
