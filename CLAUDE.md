# Setlog

Chris's workout tracker. Vanilla JS single-file app.

- Edit `src/app_src.html` (and `src/lib.json` for the exercise library). Never edit `index.html` by hand.
- Build: `python3 tools/build.py` → `index.html` + `sw.js` + `manifest.webmanifest` (GitHub Pages PWA at https://christophermoller.github.io/Setlog/) and `dist/artifact.html` (Claude artifact build).
- The PWA stores data only in the phone's localStorage (`saetlog.v2`). Never change that key or the data shape without a migration.
- UI text: English, minimal, fitness lingo, no commas or "·" or "~" as separators. Chris writes in Danish.
- Commit and push to `main` after building; Pages deploys automatically.
- The service worker opens the app from cache at once; a new version downloads in the background and shows on the next launch. `tools/build.py` stamps the version in `index.html` and `sw.js`.
- Never commit a user's exported data (`setlog-*.json`); the repo is public.
- Notes on a workout: `n.ex` lists exercise ids and the optional `n.va` lists the equipment at the same index. Older notes have no `va`; `noteRefs()` then reads it from the workout.
