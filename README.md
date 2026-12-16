# Splat Viewer (web)

Browser viewer for 3D Gaussian Splatting files and frame sequences (4D / volumetric video exported as one file per frame).

Runs entirely in the browser: files are read on the device and never uploaded. Rendering uses [Spark](https://sparkjs.dev) on top of three.js.

**Formats:** PLY (3DGS), SPZ, SPLAT, KSPLAT, SOG.

## Usage
- **Open folder…** (any browser; Chrome/Edge use the File System Access API, Safari/Firefox a folder upload picker): browse a folder on your disk from the side panel. Click a file to view it, or **Load folder as sequence** to play every frame in it (sorted by name).
- **Open files…** or drag & drop: any browser. Select several files to play them as a sequence.
- To limit memory with long sequences, load 1 of every N frames and/or cap the number of frames.

## Controls
- **Transport:** play/pause, step, first/last, scrubber, FPS, loop, ping-pong.
- **Mouse / trackpad:** left-drag orbit · right-drag look around · middle-drag, Shift+drag or two fingers pan · wheel/pinch zoom to cursor · double-click orbit that point.
- **Game-style movement:** W A S D or arrow keys move towards where you look · Q / E down / up · Shift faster.
- **Keyboard:** C orbit scene centre · F frame · Space play/pause · `,` `.` step (Shift: ±10) · Home/End · L loop.
- **Orientation:** automatic up axis (standing subjects use their long axis, flat scenes the dominant plane) and robust auto-framing; override with the *Up* selector and free X/Y/Z rotation sliders.

## Lens and lighting
- **Lens / depth of field:** focal length (14–200 mm, full-frame field of view), aperture f/1.2–f/22 and focus distance for real bokeh. Click-to-focus (🎯 or Alt+click), or let focus follow the orbit point. Set the scene scale (metres per unit) for physically plausible blur.
- **Spotlight:** positionable 3D spot with a gizmo (move the light, its target, or both together), intensity, cone angle, soft edge, colour, amount of original (baked) light, and shadows from a light-space shadow map. Splat normals come from each splat's thinnest axis; it is an approximation, since captured colours already contain the original lighting.

## Install / offline
Install it as an app from Chrome (install icon in the address bar) or on iPhone/iPad from Safari with Share → Add to Home Screen. After the first load it also works offline.

## Local folder server (optional)
`serve.py` serves a local folder so the side panel can browse it in any browser:

```
python3 serve.py /path/to/splats
```
It only listens on 127.0.0.1.
