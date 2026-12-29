# Hurricane simulator

Created by Ricky Matthews for the Carolina Weather Group. Teaching model, not a forecast.

Open `index.html`. For a stream source, add options to the link:

- `?scenario=shear` (also `ideal wrap ahead trough combo cool stall eye recover land`)
- `?text=A Cat 2 hits dry air in 24 hours, then low shear` runs a written scenario
- `&view=visible` (or `infrared`, `vapor`)
- `&full` shows only the animation, edge to edge
- `&clean` hides the controls, `&play` starts it running, `&speed=4` sets the speed (1, 2, 4 or 8)

`sim.js` is the intensity model, `scenario.js` reads written scenarios (Claude reads them instead when the page runs as a Claude artifact), `storm-view.js` draws the satellite view, `florence.js` is the cloud texture (NASA image of Hurricane Florence).
Keys: space plays and pauses, left and right arrows move an hour, `f` is full screen.
Storms spin counter-clockwise.
