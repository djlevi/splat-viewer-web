# Splat Viewer (web)

Browser viewer for 3D Gaussian Splatting files and frame sequences (4D / volumetric video exported as one file per frame).

Runs entirely in the browser: files are read on the device and never uploaded. Rendering uses [Spark](https://sparkjs.dev) on top of three.js.

**Formats:** PLY (3DGS), SPZ, SPLAT, KSPLAT, SOG, RAD (Spark streamed LoD), and 4D Gaussian splat timelines in the `.trigsbin` format of [Open4DGS](https://open4dgs.asunemlabs.com/).

## Usage
- **Open folder…** (any browser; Chrome/Edge use the File System Access API, Safari/Firefox a folder upload picker): browse a folder on your disk from the side panel. Click a file to view it, or **Load folder as sequence** to play every frame in it (sorted by name).
- **Open files…** or drag & drop: any browser. Select several files to play them as a sequence.
- To limit memory with long sequences, load 1 of every N frames and/or cap the number of frames.

## Controls
- **Transport:** play/pause, step, first/last, scrubber, FPS, loop, ping-pong.
- **Mouse / trackpad:** left-drag orbit · right-drag look around · middle-drag, Shift+drag or two fingers pan · wheel/pinch zoom to cursor · double-click orbit that point.
- **Game-style movement:** relative to the current view — W/S forward/back where you look, A/D strafe, Q/E down/up along the camera's own axes · Shift faster.
- **Orbit follows the scene orientation:** after re-orienting the geometry (Up axis or free rotation), horizontal orbit turns around the scene's vertical and vertical orbit tilts towards it.
- **Keyboard:** C orbit scene centre · F frame · Space play/pause · `,` `.` step (Shift: ±10) · Home/End · L loop.
- **Orientation:** automatic up axis (standing subjects use their long axis, flat scenes the dominant plane) and robust auto-framing; override with the *Up* selector and free X/Y/Z rotation sliders.

## Large files
Files over 256 MB load progressively: a quick preview (a uniform 1-in-N sample of the splats, streamed from disk in a couple of seconds) appears first, then the full file is streamed and a level-of-detail tree is built in a background worker, so only the splats needed for the current view are drawn. A 2.2 GB / 10M-splat PLY shows its preview in about a second and full detail in under half a minute on a recent Mac. *Detail* sets the LoD splat budget. `.rad` files (Spark's streamed LoD format) load coarse-to-fine when served over HTTP.

## 4D sequences (.trigsbin)
A `.trigsbin` file stores how each splat moves, not one file per frame. The viewer computes every frame on the fly in background workers (the TRiGS motion model: per-splat SE(3) motion with quadratic Bézier coefficients and a Gaussian temporal opacity window, as described in the [TRiGS paper](https://arxiv.org/abs/2604.00538)), so a 300 MB file plays as a full sequence without unpacking it to disk. This is an independent implementation from the published equations and the open (MIT) file format; it does not include code from the AGPL-licensed trainer. Colour uses the base (view-independent) term only. Sample sequences are available on the Open4DGS site; they require attribution.

## Layers
Combine several splats, for example a 4D performer inside a scanned set:

1. Open the set.
2. Tick *Add on top (keep current scene)* in the side panel (or hold Shift when clicking a file or *Load folder as sequence*).
3. Load the sequence (a folder of PLY frames or a `.trigsbin`). The set becomes a layer and the sequence is placed at its centre without moving the camera.

Single files opened this way are added as static layers. Each row in *Layers* has ✥ to put the gizmo on that layer (move / rotate / scale; *Size* sets an exact uniform scale), 👁 to hide it and ⟲ to reset its placement. Only one gizmo is active at a time — a layer or the light — and *Hide gizmos* (G) hides them all. The spotlight lights every layer.

## Smooth playback and memory
Sequences play through a single splat buffer that each frame is copied into, so frames that are not on screen use no GPU memory. *Res* in the transport bar sets the render resolution; *auto* (default) draws at 1× while playing and at full Retina resolution when paused — on a Retina display full resolution can cut sequence playback to a few frames per second. Lighting is computed in background workers and frames are lit ahead of playback, so the animation never blocks and a frame is never shown unlit. For long PLY sequences, untick *View-dependent colour (SH)* before loading: frames load without spherical-harmonic coefficients, using about 2–4× less memory. *Load 1 of every N frames* and *Max frames in memory* reduce it further.

## Lens and lighting
- **Lens / depth of field:** focal length (14–200 mm, full-frame field of view), aperture f/1.2–f/22 and focus distance for real bokeh. Click-to-focus (🎯 or Alt+click), or let focus follow the orbit point. Set the scene scale (metres per unit) for physically plausible blur.
- **Spotlight:** positionable 3D spot with a gizmo (move the light, its target, or both together), intensity, cone angle, soft edge, colour, amount of original (baked) light, and shadows from a light-space shadow map. Splat normals come from each splat's thinnest axis; it is an approximation, since captured colours already contain the original lighting. In sequences every frame is lit before it is shown and the remaining frames are pre-lit in the background, so playback does not flicker.

## Install / offline
Install it as an app from Chrome (install icon in the address bar) or on iPhone/iPad from Safari with Share → Add to Home Screen. After the first load it also works offline.

## Local folder server (optional)
`serve.py` serves a local folder so the side panel can browse it in any browser:

```
python3 serve.py /path/to/splats
```
It only listens on 127.0.0.1.

## License

MIT © djlevi (see `LICENSE`). Uses [three.js](https://github.com/mrdoob/three.js) and [Spark](https://github.com/sparkjsdev/spark), both MIT, loaded from their CDNs.
