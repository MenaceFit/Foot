// Headless bridge to the Text3D Studio engine (the user's own software).
// Bundled by build.mjs against the text3d-studio sources; exposes window.T3D.
import { renderProject } from '@/engine/renderer';
import { createProject, createTextLayer, cloneStyle } from '@/project/defaults';
import { BUILTIN_STYLE_PRESETS } from '@/project/stylePresets';
import { buildPresetTracks, mergeTracks } from '@/animation/presets';
import type { LayerStyle, Project } from '@/types';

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
  layer.animation.tracks = tracks;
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
  for (let i = 0; i < n; i++) {
    renderProject(ctx, project, i / job.fps, { scale: 1, background: null, quality: 'final' });
    frames.push(canvas.toDataURL('image/png'));
  }
  return frames;
}

(window as any).T3D = { render, presets: BUILTIN_STYLE_PRESETS.map((p) => p.id) };
