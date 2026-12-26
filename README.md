# Snowfall in Jinling · 雪落金陵

A red paper carp wakes in a snowy lane. First its eye catches the light. A few windows answer. By the time it crosses the Qinhuai, the whole city has joined in.

This one-minute interactive film imagines a winter night in Nanjing. You can follow the lantern, turn it in your hands or choose which streets light up. [Read the creative brief](PROMPT.md) or [see the credits and sample sources](CREDITS.md).

## Screen the film

Open [the player](site/index.html) in a browser after downloading the project. Light the fish, rotate its body or guide it across the snow. The self-contained page is about 75 MB. See the [production prompt](PROMPT.md) and [credits](CREDITS.md).

Use GitHub Pages with GitHub Actions as its source. Run the Publish film workflow on main. It deploys only the site directory and the two public notes. A renderer rebuild does not replace the screening copy automatically.

## Play

Open `site/index.html` in a browser, or use `release/Snowfall-in-Jinling.html` after a local build. The complete page contains the film, music, model and shaders. Once saved locally, it works offline.

- **Light the lantern** starts the 60-second journey.
- **Explore the lantern** lets you drag to rotate the carp, zoom and change the flame.
- **Light the city** lets you steer with a pointer, touch or arrow keys. The windows you pass stay lit.
- **Save film** downloads the fixed HD cut with stereo audio. Your own route stays in the browser.

Select the fish at top left or press Escape to go home. WebGL 2 enables live rendering and interaction. A browser with H.264 and AAC playback can show the fixed cut if WebGL is unavailable.

## Build from source

Use Python 3.11, a desktop OpenGL 3.3 driver, and FFmpeg with ffprobe on your PATH. The full build uses libx265 with 10-bit support, libx264, AAC and MP3 encoding. Run these commands from the directory containing `film.py`, ideally in a clean virtual environment.

```sh
python -m pip install -r requirements.txt
python -B film.py proof -w 960
python -B build.py --proof
```

Inspect the 24 frames in `work/sheet.jpg`. Open `work/preview.html` for a quick WebGL 2 check with audio. The preview omits the downloadable film and video fallback. For the complete offline edition, run the following steps in order.

```sh
python -B film.py master -w 3840
python -B build.py
python -B verify.py
```

The master uses CPU video encoding by default. OpenGL still renders every frame. Add `--nvenc` to the master command if your FFmpeg build and GPU support 10-bit HEVC NVENC. Expect the encoded size and exact bytes to vary between encoders.

The `release/` directory receives a 3840 × 1920 HEVC master, a 1920 × 960 H.264 film and the self-contained HTML page. The verifier checks all three video encodes, including the compact copy used by the page. It checks 1,440 presentation times at 24 fps, stereo AAC at 48 kHz, duration and full decoding, then writes a manifest and SHA-256 checksums.

## How it works

- `fish.py` builds 49,289 vertices and 84,732 triangles for the envelope, cane ribs, eyes, fins and tassels. The fish shaders shade the ink, paper fibres and flickering core.
- `camera.py` drives the seven shots, the projected lantern position and the ember trail. The browser and Python renderer share the same motion and GLSL code.
- `land.vert` and `land.frag` project five illustrated views onto depth meshes. Small camera moves preserve the silhouettes. The people in the lane are part of the artwork. The city is an imagined composite with a limited camera path.
- `insert.frag`, the snow shaders and `print.frag` combine the moving carp, reflections, snow and finishing passes. `screen.js` also tracks the viewer's route across the city.

## Optional authoring tools

The supplied `assets/` directory already contains the processed artwork, title textures, cover and lossless stereo mix. Rendering works offline after the dependencies are installed. Set `JINLING_BUILD` and `JINLING_OUT` to redirect work and release files.

To make replacement scenery, copy `assets/` into a separate directory and point `JINLING_ASSETS` at the copy for both preparation and rendering. Supply `10-street.png`, `09-roofs.png`, `10-qinhuai.png`, `pagoda.png`, `panorama.png`, a compatible inverse-depth model named `depth.onnx` and licensed font files `brush.ttf` and `georgia.ttf` in `input/`. The model must accept a normalized RGB image shaped 1 × 3 × 420 × 840 and return a single depth plane. Install `onnxruntime` and `opencv-python`, then run `python -B prepare.py`. The cover remains the supplied image until you replace it with a freshly rendered `work/light-1.jpg`.

To reorchestrate the music, install SciPy and follow [the sample map](score/sources.json). Store the instrument WAV files under `input/samples/` using the JSON keys as filenames. Save the field recording as `input/field/water.mp3`. Run `python -B score/score.py`. The stems and new mix appear in `work/score/`. Copy `light.wav` into `score/` inside your separate assets directory to use it in your own render.
