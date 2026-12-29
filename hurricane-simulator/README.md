# Hurricane simulator

Created by Ricky Matthews for the Carolina Weather Group. Teaching model, not a forecast.

Open `index.html`. For a stream source, add options to the link:

- `?scenario=shear` (also `ideal wrap ahead trough combo cool stall eye recover land`)
- `&view=visible` (or `infrared`, `vapor`)
- `&clean` hides the controls, `&play` starts it running

`sim.js` is the intensity model, `storm-view.js` draws the satellite view, `florence.js` is the cloud texture (NASA image of Hurricane Florence).
Storms spin counter-clockwise.
