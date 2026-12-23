# CWG Winter Driving Safety

3D scenes (three.js) drawn frame by frame in headless Chromium and piped to ffmpeg.

1. `npm i three@0.170 esbuild playwright`, then copy `../../../history/assets/logo.png` and `Poppins-Bold.ttf` here.
2. `npx esbuild src/main.js --bundle --outfile=app.js`
3. `mkdir -p out && node shot.mjs still top@2.6` checks one frame. `node shot.mjs render` renders every scene to `seg/`.
4. `python3 audio.py` makes `winter.wav`. Join the scenes in the order listed in `src/scenes.js` and add the sound.
