# Storm Pilot

Simulated 3D drones that learn to fly through an obstacle course by crashing into it. Python calculates everything, the
browser only draws it.

**Status:** being built. The goals are in [docs/PLAN.md](docs/PLAN.md), the reasons in [docs/DESIGN.md](docs/DESIGN.md).

## Start it

You need Python 3.12 or newer and Node 22 or newer.

```powershell
cd simulation
py -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m storm_pilot hello
```

In a second terminal:

```powershell
cd viewer
npm install
npm run dev
```

Then open http://localhost:5173.

## Test it

```powershell
cd simulation
.venv\Scripts\python -m pytest
```

```powershell
cd viewer
npm run check
```
