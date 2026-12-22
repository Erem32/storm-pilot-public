# Storm Pilot

Simulated 3D drones learn to fly through an obstacle course by crashing into it, first in calm air and then in a storm. They
see with lasers and decide with a neural network. Nobody programs them how to dodge.

![A swarm of drones in a storm](docs/storm.jpg)

It is a simulation, not a real drone, and the drones don't cooperate. A swarm is 500 separate attempts, shown at
the same time.

## Results

Finished flights on 400 courses that were kept for this one test. In a storm, the wind blows with 10 m/s on average, from any
direction. The gaps are 3.2 m, 2.5 m and 1.8 m wide, and a drone is about 0.4 m wide.

| Pilot | Calm: easy | medium | tight | Storm: easy | medium | tight |
|---|---:|---:|---:|---:|---:|---:|
| Rules written by hand | 83.0% | 69.5% | 27.3% | 25.8% | 7.0% | 0.2% |
| Evolution, middle of 5 trainings | 80.5% | 75.5% | 46.2% | 66.0% | 49.5% | 5.8% |
| Deep learning (PPO), middle of 5 trainings | 78.5% | 80.2% | 40.5% | 67.5% | 49.8% | 10.8% |
| **The champion** | **100%** | **100%** | **100%** | **100%** | **100%** | **96.5%** |

The champion also learned with PPO, but it has better senses, a bigger brain and far more practice, so this isn't a fair
contest between methods. What made the difference is in [why it fails](docs/goals/7.2-why-it-fails.md): I looked at every crash
instead of only training longer.

## How it works

```mermaid
flowchart LR
    subgraph Python["simulation/ (Python, NumPy, PyTorch)"]
        World["World<br/>course, wind, physics, crashes"] --> Senses["Senses<br/>lasers, speed, position"]
        Senses --> Pilot["Pilot<br/>rules, evolution or PPO"]
        Pilot --> World
        Training["Training<br/>makes better pilots"] --> Pilot
    end
    subgraph Cluster["cluster/ (Kubernetes)"]
        Queue[("PostgreSQL<br/>list of experiments")] --> Workers["Workers<br/>one training each"]
        Workers --> Grafana["Prometheus<br/>and Grafana"]
    end
    Python -- "recorded flights in runs/" --> Viewer["viewer/<br/>TypeScript, Three.js"]
    Python --> Workers
    Viewer --> Page["Public page"]
```

Python calculates everything, and the browser only draws it. [The plan](docs/PLAN.md) has the goals, and
[the design](docs/DESIGN.md) has the reasons.

## Start it

You need Python 3.12 or newer and Node 22 or newer. Run this once, in the project folder:

```powershell
py -m venv simulation\.venv
simulation\.venv\Scripts\python -m pip install -e "simulation[dev,rival,cluster]"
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
| `train-rival my-rival` | Trains the rival with deep learning (PPO in PyTorch) |
| `train-champion my-champion` | Trains the best drone we know how to train. Needs a graphics card, see below |
| `limit` | How many courses are possible at all? A pilot that knows the map and the wind tries them |
| `race my-first my-rival` | Rules, evolution and deep learning in the same course and the same wind |
| `compare-sights` | Trains blindfolded and seeing drones several times and compares them. Takes long |

To make a video, open http://localhost:5173/film.html?film=learning. It is saved in `runs/videos/`.

The public page is at http://localhost:5173/website.html. `publish <run>` collects its flights and results, and
`npm --prefix viewer run build` writes the finished page into `viewer/dist/`.

## The champion needs a graphics card

The normal installation of PyTorch on Windows only uses the processor. This one uses an NVIDIA card. A training takes about
20 minutes on an RTX 4070 that does nothing else.

```powershell
simulation\.venv\Scripts\python -m pip install torch --index-url https://download.pytorch.org/whl/cu132
```

## Many experiments on Kubernetes

This needs Docker Desktop. The cluster runs in one container on this PC, and nobody else can reach it.

```powershell
python cluster\cluster.py start
```

```powershell
python cluster\cluster.py add
```

After a restart of the PC or Docker, `start` brings the cluster back with all its results.

Grafana shows the progress at http://localhost:3000. `python cluster\cluster.py table` shows the results, and
`python cluster\cluster.py stop` stops everything.

## Test it

```powershell
simulation\.venv\Scripts\python -m pytest simulation
```

```powershell
npm --prefix viewer run check
```

The tests of the experiment queue need a PostgreSQL. They are skipped unless its address is in `TEST_DATABASE_URL`.
