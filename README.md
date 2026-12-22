# Zfour Motion

An offline exercise library and 3D renderer with a realistic athlete. Clone the repository and open [index.html](index.html) locally to search the **105 included clips** by exercise, equipment or ID. No API key or build step is needed for playback.

[Watch the preview](preview.mp4) · [Exercise catalog](exercises.json) · [MoveKit crosswalk](data/crosswalk.json) · [Attribution](ATTRIBUTION.md)

<img src="posters/push_up.jpg" width="32%" alt="Push-up"><img src="posters/wger_184.jpg" width="32%" alt="Barbell deadlift"><img src="posters/glute_bridge.jpg" width="32%" alt="Glute bridge">

## Choose a collection

| Collection | Entries | How to use |
| --- | ---: | --- |
| Training plan | 26 | Included in the repository with stable IDs such as `squat` |
| Additional exercises | 79 | Included with the supplied `wger_*` IDs |
| Extended studies | 651 | Run `make full` to generate the `mk_*` files locally |

The [reference dataset](data/movekit.json) contains 697 MoveKit records. The crosswalk maps 46 to existing entries and 651 to experimental studies. The expanded gallery has 756 IDs. Several IDs share a motion, including `bird_dog` and `wger_957`. The expanded manifest flags byte-identical encodings with `sharedWith`. A different file hash does not necessarily mean a different technique.

**Review status.** All clips are prototypes. Use the extended collection to review movement families. Some studies share a generic pose or omit details of the named variation, such as grip, resistance, machine geometry, balance, or phases of a compound lift. The renderer approximates contact with the ground and equipment. Running, walking and sled exercises use a fixed stage. Check each movement with a qualified coach before presenting it as instruction. Technical tests cover media integrity only.

## Use in an app

Copy `exercises.json`, `videos/` and `posters/` together. Paths are relative to the catalog. Each silent H.264 MP4 is 720 × 720 at 30 fps with a matching JPEG. Use the exercise ID as a key and load only the active clip. Duration is the loop length in seconds. The app controls sets, time and distance.

```js
async function loadExercise(catalogUrl, id, video) {
  const response = await fetch(catalogUrl)
  if (!response.ok) throw new Error('Catalog request failed')
  const exercise = (await response.json()).find(item => item.id === id)
  if (!exercise) throw new Error('Unknown exercise')
  Object.assign(video, {
    loop: true, muted: true, playsInline: true, controls: true,
    poster: new URL(exercise.poster, response.url).href,
    src: new URL(exercise.video, response.url).href
  })
  return exercise.name.en
}
```

## Light and dark themes

Every clip exists in three looks traced from the same frames: `studio` (default, the warm grey backdrop), `light` (white) and `dark` (RGB 18,19,22). `render.py` writes all three; `--themes` limits them, and `make check-themes` validates light and dark.

```sh
python render.py --themes dark wger_184   # writes themes/dark/videos/wger_184.mp4
python validate.py --dir themes/dark
```

```
videos/ posters/ exercises.json      studio look (default)
themes/light/{videos,posters,exercises.json}
themes/dark/{videos,posters,exercises.json}
```

Each `themes/<theme>/exercises.json` has the same content as the root catalog, and its paths are relative to its own folder, so an app can point at one folder.

Every clip has a review status in [REVIEW.md](REVIEW.md).

## Serve the clips from a CDN

`make dist` packages the light and dark clips into `dist/` with content-hashed file names, a `manifest.json`, and Cloudflare Pages `_headers` (immutable caching, CORS). `make dist-check` runs its tests. See [docs/HOSTING.md](docs/HOSTING.md) for Pages and R2 deployment and for how an app should consume the manifest.

## Build on Linux

Use Python 3.10+, GNU Make, g++ with C++17, FFmpeg with libx264, and ffprobe. Run commands from the repository root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make check
make full
make check-all
```

`make full` uses the 105 tracked clips and renders the additional studies. Open `all.html` locally or use `all-exercises.json`. The portable archive is written to `dist/zfour-motion-complete.zip`. The extended media and distribution files are ignored by Git. `make base` regenerates the 105 included clips. `make export` repackages existing base clips.

To work on a single exercise after building `tracer.so`:

```sh
python render.py wger_184
python validate.py wger_184
python expanded.py mk_298
python validate.py --all mk_298
```

## Add an exercise

1. Write a function in `movements.py` that accepts a cycle phase from 0 to 1 and returns an `Athlete`. Coordinates use metres. X points forward, Y points up and Z spans the body. Use `view` to set the camera and `arm` and `leg` for joint targets.
2. Add its stable ID to `moves` and the English metadata to `catalog.py`. For the 79 additional IDs, see `requested.tsv` and `extra.py`. Keep `data/movekit.json` in its original order because `plan.py` references that frozen snapshot by row.
3. Render the clip, inspect start, middle and end poses, and run the validator. Run `make export` to refresh the gallery.

Review the pose with `python check.py out.png 0,.25,.5,.75 my_exercise`, which draws one row per exercise.

## How the renderer works

- `movements.py`, `extra.py` and `legs.py` describe a pose per phase: hip, torso direction and targets for hands and feet. `equipment.py` draws bars, benches and machines.
- `human.py` puts a skinned, photographed athlete on that pose. It solves the whole loop at once: elbows and knees never flip side, forearm and shoulder twist stay continuous, the body and feet are lifted out of the floor, empty hands flatten near the ground and hands close on any handle that runs through the palm.
- `tracer.cpp` is a small CPU ray tracer with no dependencies: a soft key light, a rim light, a dome, soft shadows and light diffusion in the skin. No GPU, Blender or paid service is needed.
- Each clip has one fixed camera. The projected body, equipment and floor mat are measured over every frame and the longest side fills 88% of the image.
- A movement that returns the way it came renders half of its frames and reuses them for the way back. Each mp4 must stay under 450 KB; the CRF is raised for a clip until it fits.

`make test` checks every loop for snapping joints, floor contact, reach and framing. The validator decodes each file and checks frame count, format, edge clearance, motion and loop continuity.

## Credits

The athlete is `Sports_Male_04` from the [Microsoft Rocketbox avatar library](https://github.com/microsoft/Microsoft-Rocketbox), Copyright (c) 2020 Microsoft, under the [MIT License](assets/athlete/LICENSE.md). Exercise metadata adapted from [MoveKit](https://movekit.com) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [ATTRIBUTION.md](ATTRIBUTION.md) for changes and attribution. The code and the media rendered by this project (`videos/`, `posters/`, `themes/`, `preview.mp4`) are released under the [MIT License](LICENSE). The exercise metadata adapted from MoveKit in `data/` stays under CC BY 4.0, with the attribution in [ATTRIBUTION.md](ATTRIBUTION.md).
