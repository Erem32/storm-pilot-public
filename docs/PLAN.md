# Storm Pilot: the plan

500 simulated 3D drones learn to fly through an obstacle course. They see with lasers, crash into walls, and get better
every generation. All of it can be watched in 3D from the first day, and later on a public page.

**Now:** everything is built, except for two goals: 3.5 (show it to three people who don't program) and 5.7 (AWS S3, optional).
The project is online in the portfolio.

**Added on 22 December:** the goal is the best possible drone, one that always gets through. And the project goes into the
portfolio website with two recordings: how it started and what it became.

How the course, the inputs and the learning work is in [DESIGN.md](DESIGN.md). What the finished page should look like:

![Mockup of the project page](website-mockup.svg)

**The one rule for the 3D view: nothing in it is faked.** Every drone, laser and crash comes from the Python simulation.
So if something looks wrong on the screen, it is wrong in the world, and we find mistakes early.

## Where everything is

Two halves that never mix: **Python calculates, the browser draws.** Between them are only files.

```mermaid
flowchart LR
    Sim["simulation/<br/>Python calculates"] -->|"writes flights"| Runs[("runs/<br/>flight files")]
    Runs -->|"reads flights"| View["viewer/<br/>browser draws"]
    View --> Site["Public page"]
    Cluster["cluster/<br/>Kubernetes, Grafana"] -. "runs many simulations" .-> Sim
```

```text
storm-pilot/
├── simulation/              everything that is calculated (Python)
│   ├── storm_pilot/
│   │   ├── world/           the course, how a drone moves, crashes, later the wind
│   │   ├── senses/          the lasers and the other numbers a drone gets
│   │   ├── pilots/          who decides: straight ahead, hand-written, brain
│   │   ├── training/        evolution, the deep learning rival, difficulty
│   │   ├── flights/         the loop that flies, and saving a flight
│   │   └── experiments/     the list of trainings in PostgreSQL, and the workers
│   └── tests/               the same folders
├── viewer/                  everything that is drawn (TypeScript, Three.js)
│   └── src/
│       ├── scene/           corridor, obstacles, drones, lasers, wind
│       ├── panel/           what one drone sees, feels and decides
│       └── playback/        loading flights, time bar, generation buttons
├── cluster/                 Kubernetes and Grafana, from phase 5
├── runs/                    results on this PC, not in Git
└── docs/                    this plan, the design, one page per goal
```

**Where execution starts:** there are two commands for the simulation, and one for the viewer.

| Command | What happens |
|---|---|
| `python -m storm_pilot fly` | One pilot flies one course: world → senses → pilot → world, 60 times per second. Saves a flight |
| `python -m storm_pilot train` | 500 brains fly, the best are copied with small changes, repeat. Saves chosen flights |
| `npm run dev` | Opens the 3D view and plays what is in `runs/` |

## Phase 1: the world you can see

At the end, one drone flies a random course in 3D, with visible lasers and its inputs beside it. No AI yet.

| Goal | What appears | You check |
|---|---|---|
| **1.1 Setup** | Both halves run, and the browser shows a file that Python wrote | Run Python again, reload, and the time on the page changes |
| **1.2 The corridor** | An empty 3D corridor you can look around in | Drag the camera. The size on the page matches the design: 6 m wide, 4 m high |
| **1.3 The drone** | A drone model with four rotors, hanging in the corridor | Look at it from all sides. It is clearly a drone |
| **1.4 It falls** | Gravity, play and pause, a time bar | From the middle of the corridor it lands after about 0.6 seconds |
| **1.5 It flies** | The autopilot. The first pilot only says "straight ahead" | It leans forward **before** it speeds up |
| **1.6 Obstacles and crashes** | All four obstacles, crash and tumble | It hits something, and the page says what and where. The same seed gives the same course |
| **1.7 The lasers** | 17 lasers, green for far and red for near | Pause anywhere: every laser ends exactly on a surface or at 8 m |
| **1.8 The inputs panel** | The grid of distances, speed, lean and decision | Pause in front of a window: the green patch in the grid is where the hole is |
| **1.9 A pilot with rules** | A hand-written pilot dodges using only the panel's numbers | It finishes more than half of 100 easy courses |

## Phase 2: the drones learn

At the end, you can click through the generations and watch clumsy drones become good ones.

| Goal | What appears | You check |
|---|---|---|
| **2.1 One brain** | A random brain flies, and its 8 cells light up in the panel | Three different seeds fly in three different ways, all badly |
| **2.2 Generation 1** | 500 random brains at once, with an "alive" counter | The counter falls as they crash, and the picture stays smooth |
| **2.3 The score** | A ranking, with the best drone highlighted | The drone that got furthest is first in the ranking |
| **2.4 The next generation** | Copy the best, change them a little, repeat. Generation buttons | The middle score of generation 10 beats generation 1 |
| **2.5 Watch it train** | The view shows new generations while training runs | Start training, don't touch the browser, and the generation number climbs |
| **2.6 It learns the easy course** | The first really good pilot | It finishes at least half of 200 easy courses it has never seen |
| **2.7 Smaller gaps** | The difficulty ladder, with easy and hard courses mixed | One pilot handles wide **and** tight gaps. The test version reached 74% and 49% |
| **2.8 Do lasers matter?** | Blindfolded against 17 lasers against more lasers, 5 runs each | One table with a clear answer |
| **2.9 The first video** | Generation 1, a middle one and the best, on the same course | Someone who knows nothing about it understands it |

## Phase 3: the website

At the end, visitors can play with it. **This is a finished project on its own.**

| Goal | What appears | You check |
|---|---|---|
| **3.1 Small files** | A handful of flights, packed for the web | Each one is under about 2 MB and looks the same as before |
| **3.2 The page** | The layout from the mockup, with real numbers | Every number on it comes from a saved result |
| **3.3 Every device** | Phone version, a normal laptop, a video where 3D doesn't work | Open it on a phone and on a laptop without a gaming graphics card |
| **3.4 In the portfolio** | A project like the others, with two recordings: before and after | The rest of the site loads as fast as before |
| **3.5 The 30-second test** | Changes after showing it to 3 people who don't program | They can say what the drones do and what they see |

## Phase 4: the storm

| Goal | What appears | You check |
|---|---|---|
| **4.1 Visible wind** | Streaks and an arrow, from any direction, with gusts | The streaks and the arrow always agree |
| **4.2 Wind that pushes** | The wind moves the drones | A hovering drone drifts the way the streaks go |
| **4.3 Old pilot, new storm** | The pilot from phase 2 in calm, medium and strong wind | A table shows how much worse it gets |
| **4.4 Training in wind** | Wind joins the difficulty ladder | The new pilot beats the old one in the storm |
| **4.5 AI against rules** | AI and hand-written pilot, same courses, same wind | One table, whoever wins |

## Phase 5: Kubernetes and Grafana

One training run takes minutes on several processor cores, and good answers need dozens of runs. So **each worker does one
whole training run**.

| Goal | What appears | You check |
|---|---|---|
| **5.1 In a container** | Training runs in Docker | The same seed gives the same scores as without Docker |
| **5.2 The list of experiments** | A table in PostgreSQL. A worker takes one, locks it and saves the result | Two workers never take the same one |
| **5.3 The cluster** | Five workers on a Kubernetes cluster on this PC (k3s in Docker, so nothing has to be installed) | `kubectl get pods` shows five, and results arrive |
| **5.4 Kill one** | A dead worker's experiment is given to another | Delete a pod in the middle. No result is missing |
| **5.5 Grafana** | Live progress, best score, workers | The numbers match the 3D view |
| **5.6 Real questions** | Brain size and amount of change, 5 runs each | A results table, and the speed with 1, 5, 10 and 15 workers |
| **5.7 AWS S3, optional** | Finished runs are stored in S3 | Delete a run here and load it back |

## Phase 6: the deep learning rival

| Goal | What appears | You check |
|---|---|---|
| **6.1 The same drone in PyTorch** | The same inputs and decisions for PPO, a common reinforcement learning method | One flight gives the same result in both |
| **6.2 Empty corridor** | PPO learns to fly straight | It reaches the end |
| **6.3 Obstacles** | PPO trains on the full course | It beats a random brain clearly |
| **6.4 The final table** | Rules, evolution, PPO and the champion on courses nobody has used before. Comes after phase 7 | One table, whoever wins |
| **6.5 The race** | Rules, evolution and PPO in one flight. On the website, a last button shows the champion | All three fly the same course at the same time |

## Phase 7: the champion

Until here, all pilots had the same small brain and the same eyes, to compare them fairly. Now only the result counts.

| Goal | What appears | You check |
|---|---|---|
| **7.1 What is possible** | A cheating pilot that knows the map and the wind | If even the cheat crashes, no AI can do it |
| **7.2 Why it fails** | A list of every crash, and one fix for each cause | The most common crash is gone afterwards |
| **7.3 The graphics card** | The same world for 32,768 drones at once | A test flies the same drones in both worlds |
| **7.4 The champion** | The best drone, trained with all of it | It comes close to the cheat, on unseen courses |

## Pace

There are 44 goals, and 23 of them lead to the website.

**Left out for now:** flying it yourself with the keyboard. It needs a live connection between Python and the browser, and
nothing else depends on it. It can come after phase 2.

## Videos

From goal 1.4 on, every flight is saved, so anything can be filmed later. The best clips to keep:

- the first fall and the first crash (1.4, 1.6)
- the lasers lighting up (1.7)
- generation 1 hitting the first wall (2.2)
- the first drone through a gap (2.4)
- lasers against blindfold, side by side (2.8)
- a gust hitting the swarm (4.4)
- the final race (6.5)

FFmpeg turns the pictures into a 1080p video. Blender is optional, for a trailer at the very end. We borrow the
many-at-once style of Code Bullet's videos, not his art, jokes or code.

## Tools

| Job | Tool | Where it comes from |
|---|---|---|
| Simulation | Python 3.13, NumPy, pytest | Python was installed. The rest is installed only for this project |
| 3D view | Three.js, TypeScript, Vite | Node 22 was installed. The rest is installed only for this project |
| Video | FFmpeg | Comes with the viewer's packages |
| Website | React portfolio | A separate repository |
| Cluster | Docker Desktop, kubectl, k3s | k3s runs in a Docker container, so nothing has to be installed, phase 5 |
| Deep learning | PyTorch | Installed only for this project, in the version for NVIDIA cards |

**Cost to run:** $0. The website part is static files, S3 would cost cents, and the program calls no outside services.
