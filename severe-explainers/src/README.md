# SLIM and wind shear explainers

1. `gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC cloud2.c -o cloud2.so -lm`, then `python3 bake2.py 0` renders the cloud frames to `hi/` (about 10 minutes).
2. Copy `history/assets/logo.png` here.
3. `python3 build.py` makes `cwg-slim.html`, the interactive checklist.
4. `python3 render.py` films every scene to `seg/` (add names such as `w3` for one scene). `python3 audio.py` makes the sound beds. Join with ffmpeg using `slim.txt` and `shear.txt`.

`slimscene.js` holds the storm logic, `films.js` the SLIM film, the still graphic and the wind shear scenes.
