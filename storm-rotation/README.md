# How wind shear makes a storm rotate

Created by Ricky Matthews for the Carolina Weather Group. Page: `cwg-explain-storm-rotation.html`.

To rebuild, from `src/`:

    pip install cairocffi fonttools brotli opencv-python numpy pillow
    python bake.py
    gcc -O3 -march=native -ffast-math -shared -fPIC storm.c -o build/storm.so -lm
    python film.py ../../cwg-explain-storm-rotation.mp4

`python film.py still 33 test.jpg` draws one frame. Captions, timing and camera moves are at the top of `film.py`.

The view is from the southeast, looking northwest. Low-level wind is from the south and upper wind is from the west, so the roll lies along the inflow (streamwise) and becomes one counter-clockwise spin when the updraft tilts it upright. Simplified: stretching, storm splitting and downdrafts are left out.
Source: NWS Louisville, Supercell Structure.
