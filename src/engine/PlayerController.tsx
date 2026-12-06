import { useEffect, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { CapsuleCollider, RigidBody, useRapier, type RapierRigidBody } from '@react-three/rapier';
import * as THREE from 'three';
import worldJson from '../data/world.json';
import type { WorldConfig } from '../types/data';
import { useSettingsStore } from '../stores/useSettingsStore';
import { useTourStore } from '../stores/useTourStore';
import { AssetModel } from './AssetModel';
import { detectZoneAtPosition } from './zoneDetector';

const worldConfig = worldJson as WorldConfig;
const WALK_SPEED = 4.5;
const SPRINT_SPEED = 6.8;
const THIRD_PERSON_DISTANCE = 3.2;
const THIRD_PERSON_PIVOT_HEIGHT = 1.85;
const CAPSULE_CENTER_OFFSET =
  worldConfig.player.halfHeight + worldConfig.player.radius;

export interface PlayerControllerProps {
  spawnPosition?: [number, number, number];
  initialYaw?: number;
}

function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

/**
 * 1:1m Rapier CapsuleController (1.75m tall, r=0.30m) supporting WASD/Shift,
 * Pointer Lock / drag look, Mobile Joystick, and 1st/3rd SpringArm camera raycast.
 */
export function PlayerController({
  spawnPosition = [0, 0, 5],
  initialYaw = 0,
}: PlayerControllerProps) {
  const { camera, gl } = useThree();
  const { rapier, world } = useRapier();

  const cameraMode = useSettingsStore((s) => s.cameraMode);
  const mouseSensitivity = useSettingsStore((s) => s.mouseSensitivity);
  const toggleCameraMode = useSettingsStore((s) => s.toggleCameraMode);

  const setCurrentZone = useTourStore((s) => s.setCurrentZone);
  const setPlayerTransform = useTourStore((s) => s.setPlayerTransform);
  const setPointerLocked = useTourStore((s) => s.setPointerLocked);
  const consumeMobileLookDelta = useTourStore((s) => s.consumeMobileLookDelta);

  const rigidBodyRef = useRef<RapierRigidBody | null>(null);
  const avatarGroupRef = useRef<THREE.Group | null>(null);

  const keysRef = useRef<Record<string, boolean>>({});
  const yawRef = useRef(initialYaw);
  const pitchRef = useRef(-0.04);
  const avatarYawRef = useRef(Math.PI);
  const draggingRef = useRef(false);
  const lastDragPosRef = useRef<{ x: number; y: number }>({ x: 0, y: 0 });
  const hudSyncAccumRef = useRef(0);
  const walkBobRef = useRef(0);

  const lookEulerRef = useRef(new THREE.Euler(0, 0, 0, 'YXZ'));
  const lookDirRef = useRef(new THREE.Vector3());
  const pivotVecRef = useRef(new THREE.Vector3());
  const backDirRef = useRef(new THREE.Vector3());
  const camTargetRef = useRef(new THREE.Vector3());

  useEffect(() => {
    const dom = gl.domElement;

    const handleKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA')) return;

      keysRef.current[e.code] = true;
      if (e.code === 'KeyV' && !e.repeat) {
        toggleCameraMode();
      } else if (e.code === 'KeyE' && !e.repeat) {
        const state = useTourStore.getState();
        if (state.inspectedExhibit) {
          state.closeInspectModal();
        } else if (state.nearbyExhibit) {
          state.openInspectModal(state.nearbyExhibit);
        }
      } else if (e.code === 'Escape') {
        const state = useTourStore.getState();
        if (state.inspectedExhibit) {
          state.closeInspectModal();
        }
      }
    };

    const handleKeyUp = (e: KeyboardEvent) => {
      keysRef.current[e.code] = false;
    };

    const handlePointerLockChange = () => {
      setPointerLocked(document.pointerLockElement === dom);
    };

    const handleMouseMove = (e: MouseEvent) => {
      const uiOpen = useTourStore.getState().inspectedExhibit !== null;
      if (uiOpen) return;

      if (document.pointerLockElement === dom) {
        yawRef.current -= e.movementX * mouseSensitivity;
        pitchRef.current = clamp(
          pitchRef.current - e.movementY * mouseSensitivity,
          -1.25,
          1.25
        );
      } else if (draggingRef.current) {
        const dx = e.clientX - lastDragPosRef.current.x;
        const dy = e.clientY - lastDragPosRef.current.y;
        lastDragPosRef.current = { x: e.clientX, y: e.clientY };
        yawRef.current -= dx * mouseSensitivity * 1.3;
        pitchRef.current = clamp(
          pitchRef.current - dy * mouseSensitivity * 1.3,
          -1.25,
          1.25
        );
      }
    };

    const handleCanvasPointerDown = (e: PointerEvent) => {
      if (e.pointerType === 'mouse') {
        draggingRef.current = true;
        lastDragPosRef.current = { x: e.clientX, y: e.clientY };
        if (document.pointerLockElement !== dom) {
          const lockResult = dom.requestPointerLock?.() as unknown;
          if (lockResult && typeof (lockResult as Promise<unknown>).catch === 'function') {
            (lockResult as Promise<unknown>).catch(() => undefined);
          }
        }
      }
    };

    const handlePointerUp = () => {
      draggingRef.current = false;
    };

    window.addEventListener('keydown', handleKeyDown);
    window.addEventListener('keyup', handleKeyUp);
    window.addEventListener('mousemove', handleMouseMove);
    window.addEventListener('pointerup', handlePointerUp);
    document.addEventListener('pointerlockchange', handlePointerLockChange);
    dom.addEventListener('pointerdown', handleCanvasPointerDown);

    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      window.removeEventListener('keyup', handleKeyUp);
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('pointerup', handlePointerUp);
      document.removeEventListener('pointerlockchange', handlePointerLockChange);
      dom.removeEventListener('pointerdown', handleCanvasPointerDown);
      if (document.pointerLockElement === dom) {
        document.exitPointerLock?.();
      }
    };
  }, [gl, mouseSensitivity, setPointerLocked, toggleCameraMode]);

  useFrame((_, delta) => {
    const rb = rigidBodyRef.current;
    if (!rb) return;

    // 1. Apply mobile drag look deltas
    const touchLook = consumeMobileLookDelta();
    if (touchLook.x !== 0 || touchLook.y !== 0) {
      yawRef.current -= touchLook.x * mouseSensitivity * 1.5;
      pitchRef.current = clamp(
        pitchRef.current - touchLook.y * mouseSensitivity * 1.5,
        -1.25,
        1.25
      );
    }

    const tourSnapshot = useTourStore.getState();
    const inspected = tourSnapshot.inspectedExhibit !== null;

    // 2. Combine keyboard & virtual joystick axes (paused when reading InspectModal)
    const keys = keysRef.current;
    let moveRight = inspected
      ? 0
      : (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0);
    let moveForward = inspected
      ? 0
      : (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0);

    if (!inspected) {
      moveRight += tourSnapshot.mobileMove.x;
      moveForward += tourSnapshot.mobileMove.y;
    }

    const inputLen = Math.hypot(moveRight, moveForward);
    if (inputLen > 1) {
      moveRight /= inputLen;
      moveForward /= inputLen;
    }

    const sprinting = !inspected && Boolean(keys.ShiftLeft || keys.ShiftRight);
    const speed = sprinting ? SPRINT_SPEED : WALK_SPEED;

    const yaw = yawRef.current;
    const forwardX = -Math.sin(yaw);
    const forwardZ = -Math.cos(yaw);
    const rightX = Math.cos(yaw);
    const rightZ = -Math.sin(yaw);

    const vx = (forwardX * moveForward + rightX * moveRight) * speed;
    const vz = (forwardZ * moveForward + rightZ * moveRight) * speed;

    const currentVel = rb.linvel();
    const bodyPos = rb.translation();
    const feetY = bodyPos.y - CAPSULE_CENTER_OFFSET;

    // Slope & staircase traction: project vertical velocity cleanly across ramp colliders
    let vy = currentVel.y;
    const horizSpeed = Math.hypot(vx, vz);
    if (horizSpeed > 0.15) {
      const groundRay = new rapier.Ray(
        { x: bodyPos.x, y: feetY + 0.35, z: bodyPos.z },
        { x: 0, y: -1, z: 0 },
      );
      const groundHit = world.castRay(groundRay, 0.7, true, undefined, undefined, undefined, rb);
      if (groundHit !== null) {
        const probeDist = 0.38;
        const dirX = vx / horizSpeed;
        const dirZ = vz / horizSpeed;
        const aheadRay = new rapier.Ray(
          {
            x: bodyPos.x + dirX * probeDist,
            y: feetY + 0.65,
            z: bodyPos.z + dirZ * probeDist,
          },
          { x: 0, y: -1, z: 0 },
        );
        const aheadHit = world.castRay(aheadRay, 1.15, true, undefined, undefined, undefined, rb);
        if (aheadHit !== null) {
          const nextGroundY = feetY + 0.65 - aheadHit.timeOfImpact;
          const dy = nextGroundY - feetY;
          if (Math.abs(dy) <= 0.42) {
            const slopeVy = clamp((dy / probeDist) * horizSpeed, -5.5, 5.5);
            vy = dy > 0.01 ? slopeVy + 0.55 : slopeVy - 0.35;
          }
        }
      }
    }

    rb.setLinvel({ x: vx, y: vy, z: vz }, true);

    // Subtle sprint FOV & 1st-person grounded walking stride feel
    const perspCam = camera as THREE.PerspectiveCamera;
    if ('fov' in perspCam) {
      const targetFov = sprinting && horizSpeed > 0.5 ? 64.5 : 60;
      if (Math.abs(perspCam.fov - targetFov) > 0.05) {
        perspCam.fov += (targetFov - perspCam.fov) * Math.min(1, delta * 8);
        perspCam.updateProjectionMatrix();
      }
    }

    if (horizSpeed > 0.35 && Math.abs(vy) < 4.5) {
      walkBobRef.current += delta * (sprinting ? 13 : 9.5);
    }
    const strideBob =
      cameraMode === 'first' && horizSpeed > 0.35 ? Math.sin(walkBobRef.current) * 0.018 : 0;

    // 3. Position 1st or 3rd-person SpringArm camera
    if (cameraMode === 'first') {
      camera.position.set(
        bodyPos.x,
        feetY + worldConfig.player.eyeHeight + strideBob,
        bodyPos.z,
      );
      lookEulerRef.current.set(pitchRef.current, yaw, 0, 'YXZ');
      camera.quaternion.setFromEuler(lookEulerRef.current);
    } else {
      lookEulerRef.current.set(pitchRef.current, yaw, 0, 'YXZ');
      lookDirRef.current.set(0, 0, -1).applyEuler(lookEulerRef.current).normalize();
      backDirRef.current.copy(lookDirRef.current).negate();

      pivotVecRef.current.set(
        bodyPos.x,
        feetY + THIRD_PERSON_PIVOT_HEIGHT,
        bodyPos.z
      );

      let armDistance = THIRD_PERSON_DISTANCE;
      const ray = new rapier.Ray(
        {
          x: pivotVecRef.current.x,
          y: pivotVecRef.current.y,
          z: pivotVecRef.current.z,
        },
        {
          x: backDirRef.current.x,
          y: backDirRef.current.y,
          z: backDirRef.current.z,
        }
      );
      const hit = world.castRay(
        ray,
        THIRD_PERSON_DISTANCE,
        true,
        undefined,
        undefined,
        undefined,
        rb
      );
      if (hit && hit.timeOfImpact > 0.1) {
        armDistance = Math.max(0.55, hit.timeOfImpact - 0.25);
      }

      camera.position
        .copy(pivotVecRef.current)
        .addScaledVector(backDirRef.current, armDistance);
      camTargetRef.current.set(bodyPos.x, feetY + 1.45, bodyPos.z);
      camera.lookAt(camTargetRef.current);

      // Update 3rd-person avatar placement & facing orientation
      if (avatarGroupRef.current) {
        avatarGroupRef.current.position.set(bodyPos.x, feetY, bodyPos.z);
        const targetYaw =
          Math.hypot(vx, vz) > 0.25 ? Math.atan2(vx, vz) : yaw + Math.PI;
        avatarYawRef.current = targetYaw;
        avatarGroupRef.current.rotation.y = avatarYawRef.current;
      }
    }

    // 4. Sync HUD coordinates & live zone/floor detection (~4 Hz)
    hudSyncAccumRef.current += delta;
    if (hudSyncAccumRef.current >= 0.25) {
      hudSyncAccumRef.current = 0;
      setPlayerTransform([bodyPos.x, feetY, bodyPos.z], yaw);

      const detectedZone = detectZoneAtPosition(bodyPos.x, feetY, bodyPos.z);
      const storeState = useTourStore.getState();
      if (
        detectedZone.id !== storeState.currentRoomId ||
        Math.abs(feetY - storeState.currentFloorMeters) >= 0.2
      ) {
        setCurrentZone(detectedZone.id, feetY);
      }
    }
  });

  return (
    <>
      <RigidBody
        name="player-capsule"
        ref={rigidBodyRef}
        colliders={false}
        type="dynamic"
        position={[
          spawnPosition[0],
          spawnPosition[1] + CAPSULE_CENTER_OFFSET,
          spawnPosition[2],
        ]}
        enabledRotations={[false, false, false]}
        linearDamping={0.4}
      >
        <CapsuleCollider
          args={[worldConfig.player.halfHeight, worldConfig.player.radius]}
          friction={0}
        />
      </RigidBody>

      {cameraMode === 'third' && (
        <group
          ref={avatarGroupRef}
          position={[spawnPosition[0], spawnPosition[1], spawnPosition[2]]}
        >
          <AssetModel
            glbPath={worldConfig.player.avatarGlbPath}
            fallbackSize={[0.6, worldConfig.player.height, 0.45]}
            name="visitor-avatar-175cm"
          />
        </group>
      )}
    </>
  );
}
