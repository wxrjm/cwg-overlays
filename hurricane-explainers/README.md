# Hurricane explainers

Created by Ricky Matthews for the Carolina Weather Group.

| Page | Film |
|---|---|
| `cwg-explain-hurricane-wind-shear.html` | `src/shear.py` |
| `cwg-explain-hurricane-ingredients.html` | `src/form.py` |

To rebuild, from `src/`:

    pip install cairocffi fonttools brotli opencv-python numpy pillow
    python bake.py
    gcc -O3 -march=native -ffast-math -shared -fPIC storm.c -o build/storm.so -lm
    python film.py shear ../../cwg-explain-hurricane-wind-shear.mp4
    python film.py form ../../cwg-explain-hurricane-ingredients.mp4

`python film.py shear still 24 test.jpg` draws one frame. Captions and timing are at the top of each film file.

Storms spin counter-clockwise: the spin angle grows with time, seen from above.
Facts: NOAA/AOML Hurricane FAQ (six formation conditions, about 20 kt / 23 mph shear limit). Cloud pattern: NASA image of Hurricane Florence. Globe outline: Natural Earth.
