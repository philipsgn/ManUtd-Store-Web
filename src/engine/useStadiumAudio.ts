import { useEffect, useRef } from 'react';
import { useSettingsStore } from '../stores/useSettingsStore';
import { useTourStore } from '../stores/useTourStore';

/**
 * Generates subtle copyright-free procedural stadium wind/interior room-tone
 * via Web Audio API (`pink/brown filtered noise`, gain <= 0.04) modulated by indoor/outdoor zone.
 */
export function useStadiumAudio() {
  const ambienceEnabled = useSettingsStore((s) => s.ambienceEnabled);
  const currentRoomId = useTourStore((s) => s.currentRoomId);

  const ctxRef = useRef<AudioContext | null>(null);
  const filterRef = useRef<BiquadFilterNode | null>(null);
  const gainRef = useRef<GainNode | null>(null);

  useEffect(() => {
    if (!ambienceEnabled || typeof window === 'undefined') {
      if (ctxRef.current) {
        void ctxRef.current.close();
        ctxRef.current = null;
        filterRef.current = null;
        gainRef.current = null;
      }
      return;
    }

    const AudioCtx =
      window.AudioContext ||
      (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (!AudioCtx) return;

    const ctx = new AudioCtx();
    const bufferSize = ctx.sampleRate * 3;
    const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
    const data = buffer.getChannelData(0);

    let lastOut = 0;
    for (let i = 0; i < bufferSize; i += 1) {
      const white = Math.random() * 2 - 1;
      lastOut = (lastOut + 0.025 * white) / 1.025;
      data[i] = lastOut * 2.2;
    }

    const source = ctx.createBufferSource();
    source.buffer = buffer;
    source.loop = true;

    const filter = ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = currentRoomId === 'stadium-hub' ? 420 : 180;

    const gain = ctx.createGain();
    gain.gain.value = currentRoomId === 'stadium-hub' ? 0.036 : 0.018;

    source.connect(filter);
    filter.connect(gain);
    gain.connect(ctx.destination);
    source.start();

    ctxRef.current = ctx;
    filterRef.current = filter;
    gainRef.current = gain;

    return () => {
      try {
        source.stop();
        source.disconnect();
        filter.disconnect();
        gain.disconnect();
        void ctx.close();
      } catch {
        // Ignore already-closed audio context on hot reload/unmount
      }
      ctxRef.current = null;
      filterRef.current = null;
      gainRef.current = null;
    };
  }, [ambienceEnabled]);

  // Smoothly modulate acoustic timbre as visitor walks from open stadium pitch into indoor rooms
  useEffect(() => {
    const ctx = ctxRef.current;
    const filter = filterRef.current;
    const gain = gainRef.current;
    if (!ctx || !filter || !gain) return;

    const now = ctx.currentTime;
    const isOutdoor = currentRoomId === 'stadium-hub';
    filter.frequency.setTargetAtTime(isOutdoor ? 420 : 180, now, 0.4);
    gain.gain.setTargetAtTime(isOutdoor ? 0.036 : 0.018, now, 0.4);
  }, [currentRoomId]);
}
