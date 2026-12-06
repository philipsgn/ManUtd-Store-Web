import { useEffect, useMemo } from 'react';
import * as THREE from 'three';
import { useSettingsStore } from '../stores/useSettingsStore';
import type { WayfindingSignData } from '../types/data';

const ARROW_GLYPH: Record<WayfindingSignData['arrow'], string> = {
  up: '▲',
  down: '▼',
  left: '◄',
  right: '►',
  straight: '↑',
};

export interface WayfindingSignProps {
  sign: WayfindingSignData;
}

/**
 * Architectural 3D Old Trafford directional signboard rendered via cached CanvasTexture
 * (zero HTML DOM overlay overhead) with bilingual VI/EN label and floor elevation badge.
 */
export function WayfindingSign({ sign }: WayfindingSignProps) {
  const language = useSettingsStore((s) => s.language);
  const labelText = language === 'vi' ? sign.textVi : sign.textEn;

  const texture = useMemo(() => {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 160;
    const ctx = canvas.getContext('2d');
    if (ctx) {
      // Slate architectural background
      ctx.fillStyle = '#11141c';
      ctx.fillRect(0, 0, 512, 160);

      // Crimson top band
      ctx.fillStyle = '#DA291C';
      ctx.fillRect(0, 0, 512, 34);

      // Gold border
      ctx.strokeStyle = '#D4AF37';
      ctx.lineWidth = 4;
      ctx.strokeRect(4, 4, 504, 152);

      // Floor badge
      ctx.fillStyle = '#FFE89E';
      ctx.font = 'bold 20px sans-serif';
      ctx.textBaseline = 'middle';
      ctx.fillText(sign.floorLabel, 18, 18);

      // Arrow glyph box
      ctx.fillStyle = '#D4AF37';
      ctx.font = 'bold 42px sans-serif';
      ctx.fillText(ARROW_GLYPH[sign.arrow], 20, 98);

      // Main directional text (wrap up to 2 lines cleanly)
      ctx.fillStyle = '#F8FAFC';
      ctx.font = 'bold 23px sans-serif';
      const words = labelText.split(' ');
      let line1 = '';
      let line2 = '';
      for (const word of words) {
        if ((line1 + ' ' + word).trim().length <= 24 && line2 === '') {
          line1 = (line1 + ' ' + word).trim();
        } else {
          line2 = (line2 + ' ' + word).trim();
        }
      }
      if (line2) {
        ctx.fillText(line1, 76, 82);
        ctx.fillText(line2.slice(0, 28), 76, 118);
      } else {
        ctx.fillText(line1, 76, 98);
      }
    }

    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.needsUpdate = true;
    return tex;
  }, [labelText, sign.floorLabel, sign.arrow]);

  useEffect(() => {
    return () => {
      texture.dispose();
    };
  }, [texture]);

  return (
    <group position={sign.position} rotation={[0, sign.rotationY, 0]} name={sign.id}>
      {/* Support frame backing */}
      <mesh>
        <boxGeometry args={[2.3, 0.72, 0.08]} />
        <meshStandardMaterial color="#181c24" metalness={0.5} roughness={0.4} />
      </mesh>
      {/* Front & back readable sign plates */}
      <mesh position={[0, 0, 0.045]}>
        <planeGeometry args={[2.22, 0.66]} />
        <meshStandardMaterial map={texture} roughness={0.35} metalness={0.1} />
      </mesh>
      <mesh position={[0, 0, -0.045]} rotation={[0, Math.PI, 0]}>
        <planeGeometry args={[2.22, 0.66]} />
        <meshStandardMaterial map={texture} roughness={0.35} metalness={0.1} />
      </mesh>
    </group>
  );
}
