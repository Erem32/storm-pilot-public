# Storm Pilot: an AI that flies simulated drones through storms

A neural network that taught itself to fly drones through an obstacle course in a storm, trained with deep reinforcement
learning on up to 32,768 simulated drones at once. In the hardest storm it finishes **96.5%** of courses it has never seen.
Rules written by hand finish 0.2%.

[Watch the recordings](https://mateusz-majos.dev) · [Documentation](docs/README.md) · [Design](docs/DESIGN.md) ·
[Roadmap](docs/ROADMAP.md)

| Before training: 0 of 500 finish | After training: 500 of 500 finish |
|---|---|
| ![Before training, most of the 500 drones lie crashed on the floor](docs/images/before.jpg) | ![After training, all 500 drones fly through a window in a storm](docs/images/storm.jpg) |

Same course, same storm, same 500 starting places. Red drones have crashed.

- **Built from scratch.** The physics, the wind, the lasers and the PPO training are written in Python, NumPy and PyTorch,
  without a physics engine or a reinforcement learning library.
- **Fast enough to learn from a billion decisions.** The simulator also runs on the graphics card, at about 1.1 million decisions
  per second on one RTX 4070.
- **Better than a pilot that cheats.** A path planner that knows the whole map and the exact wind finishes 89% of the hardest
  storm courses. The AI only has its own senses and finishes 97.5% of 1,000 courses in the same setting.
- **Experiments on Kubernetes.** Workers take trainings from a PostgreSQL queue and report to Grafana. In a test, a worker was
  killed in the middle of its work, and no result was lost.

## Results

Finished flights on 400 courses that were kept for this one test. In a storm, the wind blows with 10 m/s on average, with gusts
up to twice as strong, from any direction. The gaps are 3.2 m, 2.5 m and 1.8 m wide, and a drone is about 0.4 m wide.

| Pilot | Calm: easy | medium | tight | Storm: easy | medium | tight |
|---|---:|---:|---:|---:|---:|---:|
| Rules written by hand | 83.0% | 69.5% | 27.3% | 25.8% | 7.0% | 0.2% |
| Evolution, median of 5 trainings | 80.5% | 75.5% | 46.2% | 66.0% | 49.5% | 5.8% |
| First PPO pilot, median of 5 trainings | 78.5% | 80.2% | 40.5% | 67.5% | 49.8% | 10.8% |
| **The champion (PPO)** | **100%** | **100%** | **100%** | **100%** | **100%** | **96.5%** |

The first three pilots get the same 17 lasers. The champion has 93, feels how hard the air pushes, and has a bigger brain and far
more practice, so the table shows how far the project came and not which method is better. The jump started
with [finding the cause of every crash](docs/goals/7.2-why-it-fails.md) and fixing the senses and the reward, not only with
longer training. [The final table](docs/goals/6.4-final-table.md) also shows the spread between trainings.

## How it works

```mermaid
flowchart TB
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

Python calculates everything, and the browser only draws it. Every flight in the viewer is a recording of the simulation, and a
swarm is 500 separate attempts shown at the same time. [The design](docs/DESIGN.md) has the reasons behind the course, the
senses and the learning.

![The 3D viewer: a swarm at a window, with what one drone sees, feels and decides](docs/images/viewer.jpg)

## What is where

| Folder | Content |
|---|---|
| [`simulation/`](simulation) | Everything that is calculated: world, senses, pilots, training, tests (Python) |
| [`viewer/`](viewer) | Everything that is drawn: 3D viewer, film studio, public page (TypeScript, Three.js) |
| [`cluster/`](cluster) | Container, Kubernetes, Prometheus and Grafana |
| [`docs/`](docs/README.md) | The design, the roadmap, and one page with measured results for each goal |
| `runs/` | Generated flights and results. Not in Git, because they are output and not source code |

## Limitations

- **It is a simulation, not a real drone.** The physics is simplified, and the wind blows straight through walls.
- **The drones don't cooperate.** A swarm is 500 separate attempts, and they fly through each other.
- **100% means no crash in 400 flights,** not "always". In a larger test, 30 of 9,000 flights failed.
- **Kubernetes isn't necessary at this size.** It runs on one PC, to learn it and to test what happens when workers die.
- **Drawing was only tested on one graphics card,** an RTX 4070. Real phones and weaker laptops are still untested.

## Start it

You need Python 3.12 or newer and Node 22 or newer. Run this once, in the project folder.

Windows:

```powershell
py -m venv simulation\.venv
simulation\.venv\Scripts\python -m pip install -e "simulation[dev,rival,cluster]"
npm --prefix viewer install
```

macOS and Linux:

```bash
python3 -m venv simulation/.venv
simulation/.venv/bin/python -m pip install -e "simulation[dev,rival,cluster]"
npm --prefix viewer install
```

The commands below are for Windows. On macOS and Linux, write `simulation/.venv/bin/python` instead of
`simulation\.venv\Scripts\python`.

Open the viewer and leave it running. Then open http://localhost:5173.

```powershell
npm --prefix viewer run dev
```

In a second terminal, let the drones learn. It takes a few minutes on a normal processor, and new generations appear in the
browser by themselves.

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
| `train-champion my-champion` | Trains the champion. Needs a graphics card, see below |
| `limit` | How many courses are possible at all? A pilot that knows the map and the wind tries them |
| `race my-first my-rival` | Rules, evolution and deep learning in the same course and the same wind |
| `compare-sights` | Trains blindfolded and seeing drones several times and compares them. Takes long |

To make a video, open http://localhost:5173/film.html?film=learning. It is saved in `runs/videos/`.

The public page at http://localhost:5173/website.html stays empty until `publish <run>` has collected its flights and results.
That needs a training of 150 generations, `compare-sights`, `final`, a flight of the champion called `after` and the video.
`npm --prefix viewer run build` then writes the finished page into `viewer/dist/`.

## The champion needs a graphics card

The normal installation of PyTorch on Windows only uses the processor. This one uses an NVIDIA card. A training takes about
20 minutes on an RTX 4070 that does nothing else.

```powershell
simulation\.venv\Scripts\python -m pip install torch --index-url https://download.pytorch.org/whl/cu132
```

## Many experiments on Kubernetes

This needs Docker Desktop. The cluster runs in one container on your PC, and nobody else can reach it.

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
