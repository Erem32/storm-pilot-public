# Storm Pilot

500 simulated 3D drones learn to fly through an obstacle course by crashing into it. They see with lasers and decide with
a neural network of 235 numbers. Nobody programs them how to dodge.

Python calculates everything, and the browser only draws it.

**Status:** being built. [The plan](docs/PLAN.md) has the goals, and [the design](docs/DESIGN.md) has the reasons.

It is a simulation, not a real drone.

## Start it

You need Python 3.12 or newer and Node 22 or newer. Run this once, in the project folder:

```powershell
py -m venv simulation\.venv
simulation\.venv\Scripts\python -m pip install -e "simulation[dev]"
npm --prefix viewer install
```

Open the viewer and leave it running. Then open http://localhost:5173.

```powershell
npm --prefix viewer run dev
```

In a second terminal, let the drones learn. New generations appear in the browser by themselves.

```powershell
simulation\.venv\Scripts\python -m storm_pilot train my-first --generations 30 --processes 8
```

## More commands

All of them start with `simulation\.venv\Scripts\python -m storm_pilot`. Add `--help` to see every option.

| Command | What it does |
|---|---|
| `fly --pilot rules --seed 3` | One drone flies one course with hand-written rules |
| `fly --pilot rules --seed 3 --wind 10` | The same course in a storm. `measure` and `train` know `--wind` too |
| `fly --pilot brain --brain my-first --seed 3` | The same course with the best brain of a training run |
| `measure --pilot brain --brain my-first` | Counts how many of 200 unseen courses it finishes |
| `compare-sights` | Trains blindfolded and seeing drones several times and compares them. Takes long |

To make a video, open http://localhost:5173/film.html?film=learning. It is saved in `runs/videos/`.

The public page is at http://localhost:5173/website.html. `publish <run>` collects its flights and results, and
`npm --prefix viewer run build` writes the finished page into `viewer/dist/`.

## Test it

```powershell
simulation\.venv\Scripts\python -m pytest simulation
```

```powershell
npm --prefix viewer run check
```
