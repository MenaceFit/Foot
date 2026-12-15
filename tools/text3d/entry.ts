// Headless bridge to the Text3D Studio engine (the user's own software).
// Bundled by build.mjs against the text3d-studio sources; exposes window.T3D.
import { renderProject } from '@/engine/renderer';
import { createProject, createTextLayer, cloneStyle } from '@/project/defaults';
import { BUILTIN_STYLE_PRESETS } from '@/project/stylePresets';
import { buildPresetTracks, mergeTracks } from '@/animation/presets';
import { createKeyframe } from '@/animation/keyframes';
import type { EasingKind, LayerStyle, Project, Track } from '@/types';

export interface Job {
  text: string;
  preset: string; // style preset id, e.g. '3d-blue'
  styleOverrides?: (style: LayerStyle) => void;
  overrides?: Record<string, unknown>; // deep path -> value, e.g. 'style.glow.opacity'
  font: string;
  weight: number;
  size: number;
  width: number;
  height: number;
  duration: number;
  fps: number;
  animations: string[]; // animation preset ids, merged in order
  uppercase?: boolean;
  letterSpacing?: number;
  /** Hand-made keyframes, merged after the presets: [{ property, keys: [[time, value, easing?], ...] }] */
  tracks?: { property: string; keys: [number, number, EasingKind?][] }[];
  /** Motion blur: sub-frames averaged per frame (1 = off) and shutter (fraction of a frame). */
  subframes?: number;
  shutter?: number;
  /** Motion blur is only computed before this time (s); later frames are rendered once. */
  blurUntil?: number;
}

function setPath(obj: Record<string, any>, path: string, value: unknown) {
  const keys = path.split('.');
  let cur = obj;
  for (let i = 0; i < keys.length - 1; i++) cur = cur[keys[i]!];
  cur[keys[keys.length - 1]!] = value;
}

function build(job: Job): Project {
  const project = createProject('job');
  const preset = BUILTIN_STYLE_PRESETS.find((p) => p.id === job.preset);
  if (!preset) throw new Error('unknown preset ' + job.preset);
  const layer = createTextLayer({ text: job.text, style: cloneStyle(preset.style) });
  layer.typography = {
    ...layer.typography,
    fontFamily: job.font,
    fontWeight: job.weight,
    fontSize: job.size,
    uppercase: job.uppercase ?? true,
    letterSpacing: job.letterSpacing ?? 2,
  };
  for (const [k, v] of Object.entries(job.overrides ?? {})) setPath(layer as any, k, v);
  project.layers = [layer];
  project.activeLayerId = layer.id;
  project.canvas.width = job.width;
  project.canvas.height = job.height;
  project.timeline.duration = job.duration;
  project.timeline.fps = job.fps;
  let tracks = layer.animation.tracks;
  for (const id of job.animations) tracks = mergeTracks(tracks, buildPresetTracks(id, layer, project.timeline));
  const custom: Track[] = (job.tracks ?? []).map((t) => ({
    property: t.property,
    keyframes: t.keys.map(([time, value, easing]) => createKeyframe(time, value, easing ?? 'easeInOut')),
  }));
  layer.animation.tracks = mergeTracks(tracks, custom);
  return project;
}

async function render(job: Job): Promise<string[]> {
  const project = build(job);
  const canvas = document.createElement('canvas');
  canvas.width = job.width;
  canvas.height = job.height;
  const ctx = canvas.getContext('2d')!;
  const frames: string[] = [];
  const n = Math.max(1, Math.round(job.duration * job.fps));
  const k = Math.max(1, Math.round(job.subframes ?? 1));
  const shutter = job.shutter ?? 0.5;
  const opts = { scale: 1, background: null, quality: 'final' as const };
  const size = job.width * job.height;
  for (let i = 0; i < n; i++) {
    const t = i / job.fps;
    if (k === 1 || t > (job.blurUntil ?? Infinity)) {
      renderProject(ctx, project, t, opts);
      frames.push(canvas.toDataURL('image/png'));
      continue;
    }
    // average k sub-frames spread over the shutter, in premultiplied alpha
    const acc = new Float32Array(size * 4);
    for (let j = 0; j < k; j++) {
      renderProject(ctx, project, t + ((j / k) * shutter) / job.fps, opts);
      const d = ctx.getImageData(0, 0, job.width, job.height).data;
      for (let p = 0; p < size; p++) {
        const a = d[p * 4 + 3]! / 255;
        acc[p * 4] += d[p * 4]! * a;
        acc[p * 4 + 1] += d[p * 4 + 1]! * a;
        acc[p * 4 + 2] += d[p * 4 + 2]! * a;
        acc[p * 4 + 3] += a;
      }
    }
    const img = ctx.createImageData(job.width, job.height);
    for (let p = 0; p < size; p++) {
      const a = acc[p * 4 + 3]!;
      if (a > 0) {
        img.data[p * 4] = acc[p * 4]! / a;
        img.data[p * 4 + 1] = acc[p * 4 + 1]! / a;
        img.data[p * 4 + 2] = acc[p * 4 + 2]! / a;
        img.data[p * 4 + 3] = (a / k) * 255;
      }
    }
    ctx.putImageData(img, 0, 0);
    frames.push(canvas.toDataURL('image/png'));
  }
  return frames;
}

(window as any).T3D = { render, presets: BUILTIN_STYLE_PRESETS.map((p) => p.id) };
