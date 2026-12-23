# Design

How the course, the drones and the learning work, and why they were built this way. What was built when, and how it was
checked, is in the [roadmap](ROADMAP.md).

- [Architecture](#architecture)
- [The course](#the-course)
- [What a drone knows](#what-a-drone-knows)
- [How the drones learn](#how-the-drones-learn)
- [The champion](#the-champion)
- [A fair comparison](#a-fair-comparison)
- [Performance](#performance)
- [Risks](#risks)

## Architecture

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
│   │   ├── world/           the course, how a drone moves, crashes, the wind
│   │   ├── senses/          the lasers and the other numbers a drone gets
│   │   ├── pilots/          who decides: straight ahead, rules, brain, cheat
│   │   ├── training/        evolution, PPO, the difficulty ladder, the champion
│   │   ├── flights/         the loop that flies, measuring, and saving a flight
│   │   └── experiments/     the list of trainings in PostgreSQL, and the workers
│   └── tests/               the same folders
├── viewer/                  everything that is drawn (TypeScript, Three.js)
│   └── src/
│       ├── scene/           corridor, obstacles, drones, lasers, wind
│       ├── panel/           what one drone sees, feels and decides
│       ├── playback/        loading flights, time bar, generation buttons
│       ├── film/            turns flights into videos
│       └── website/         the public page
├── cluster/                 container, Kubernetes, Prometheus and Grafana
├── runs/                    generated results, not in Git
└── docs/                    this design, the roadmap, one page per goal
```

**Where execution starts:**

| Command | What happens |
|---|---|
| `python -m storm_pilot fly` | One pilot flies one course: world → senses → pilot → world, 60 times per second. Saves a flight |
| `python -m storm_pilot train` | 500 brains fly, the best are copied with small changes, repeat. Saves chosen flights |
| `npm run dev` | Opens the 3D view and plays what is in `runs/` |

**Nothing in the 3D view is faked.** Every drone, laser and crash comes from the simulation, and the viewer never calculates
physics. So if something looks wrong on the screen, it is wrong in the simulation, and mistakes show up early.

**Every flight can be repeated.** All random choices come from a saved seed.

| Job | Tool |
|---|---|
| Simulation | Python, NumPy, pytest |
| Deep learning | PyTorch, on the processor or an NVIDIA card |
| 3D view and page | TypeScript, Three.js, Vite |
| Videos | FFmpeg, installed with the viewer's packages |
| Cluster | Docker, k3s, PostgreSQL, Prometheus, Grafana |

## The course

A long corridor, 6 m wide and 4 m high, made of rooms of 8 m. The first room is empty. Every other room gets one random
obstacle:

| Obstacle | What the drone must do |
|---|---|
| **Wall with a window** | Find the hole and aim for it |
| **Pillars** | Slip between them. The hardest one in the first tests |
| **Bar** | Fly over it or under it |
| **Half wall** | Go left or right |

- **Everything is made of boxes.** That keeps crashes and lasers simple to calculate and easy to draw.
- **Difficulty is one number:** the size of the gaps, from 3.6 m down to 1.8 m. The drone is about 0.4 m wide.
- **Every course comes from a seed,** so any course can be repeated exactly.
- **No obstacle is thinner than 0.4 m,** so a drone can't jump through it between two time steps.

### Crashing

Touching a wall, the floor, the ceiling or an obstacle is a crash. The score stops at that moment. Then the motors switch
off and the drone tumbles to the floor for about 2 seconds. That part doesn't matter for learning, but it makes crashes
easy to see. A drone that gets no further for 2 seconds is out as well.

Drones fly through each other. They are 500 separate attempts shown together, not a real swarm, and the public page says so.

## What a drone knows

Each input exists because the drone needs it to answer a question:

| Question | Input | Numbers | On a real drone |
|---|---|---:|---|
| Is something in my way? | 15 lasers to the front and sides, 3 rows of 5, up to 8 m | 15 | Distance sensors or lidar |
| How close are the floor and ceiling? | 1 laser up, 1 laser down | 2 | Height sensors |
| How fast am I moving, and where to? | Speed in 3 directions | 3 | Motion sensors and a camera |
| Am I leaning? | Which way is up | 3 | Gyroscope and accelerometer |
| Where am I in the corridor? | Distance from the middle, sideways and in height | 2 | Position tracking |
| | **Total** | **25** | |

**What it is not told:** the wind, the map, the type of obstacle or where the gap is. It has to find the gap with its lasers.

**Two simplifications:** the lasers stay level when the drone leans, like a camera on a stabiliser, and
there are no lasers to the back.

**What it decides:** 3 numbers: how fast to go forward, sideways and up. A small fixed autopilot turns that into leaning
and motor power. So the learned brain is the pilot, and the autopilot is the drone's own stabiliser. Real drones
split the work in a similar way.

**Its brain:** 25 numbers in, 8 cells in the middle, 3 out. That is 235 adjustable weights. It decides 15 times per
second, while the physics runs 60 times per second.

## How the drones learn

1. Create 500 random brains.
2. All of them fly the same 6 courses.
3. Score each one by how many rooms it got through.
4. Copy the best 10 unchanged. Make the other 490 from the best 40, with small random changes.
5. Repeat with new courses, so nobody learns one course by heart.

This is the first way to learn. The second one, PPO, came in phase 6, and the best drone was trained with it.

**The difficulty ladder:** the course starts easy. When the best 40 drones finish more than 60% of their flights, the gaps
get a little smaller. Every generation still mixes easy and hard courses, for the reason below.

### What the prototype showed

Measured on 2026-12-22 with throwaway code on one PC (i5-14600KF, RTX 4070). Each line is one training run, scored on
200 courses it had never seen. **These are early test numbers. The final results are in [goal 6.4](goals/6.4-final-table.md).**

| Drone | Training | Easy (3.2 m) | Medium (2.5 m) | Tight (1.8 m) | Medium, wind 8 m/s |
|---|---|---:|---:|---:|---:|
| **Blindfolded** (lasers off) | 50 s | 12% | 0% | 0% | 0% |
| With lasers | 50 s | 73% | 14% | 0% | 8% |
| With lasers, second try | 50 s | 62% | 15% | 0% | 3% |
| With lasers, longer | 4.5 min | 40% | 82% | 42% | 62% |
| With lasers, longer, easy and hard courses mixed | 4 min | 74% | 62% | 49% | 62% |

What that means for the design:

1. **The lasers really matter.** The same drone without them fails.
2. **Drones forget.** The longer run became good at medium gaps and worse at easy ones, because it stopped practising
   them. With easy and hard courses mixed, the result was more even, but worse at medium gaps (62% against 82%). Finding a
   better mix is part of [goal 2.7](goals/2.7-ladder.md).
3. **Pillars are the weak spot.** The mixed pilot failed at about 15% of the pillar rooms, even with easy gaps, and at almost
   no bars or half walls. Pillars are only 0.5 m wide, so they probably slip between two lasers.
   [Goal 7.2](goals/7.2-why-it-fails.md) later proved it.
4. **Never average brains.** One test averaged the ten best brains and got one that couldn't fly. The winner is always one
   real brain, chosen on separate checking courses.
5. **Learning now takes minutes, not seconds.** Lasers and walls make the simulation several times slower than open air.
6. **The hand-written pilot needs real work.** A quick one finished 49% of the easy courses and none of the tight ones.
   Beating a bad opponent proves nothing, so [goal 1.9](goals/1.9-rules.md) builds a proper one.

## The champion

Everything above is kept simple and equal, so that evolution, PPO and the rules can be compared. The champion has only one
job: to get through. So it is different in five ways, and each one has a measured reason in
[7.1](goals/7.1-what-is-possible.md) and [7.2](goals/7.2-why-it-fails.md):

| | The others | The champion |
|---|---|---|
| **Lasers** | 17 | 93, close together in the middle |
| **The wind** | It only notices that it drifts | It feels how hard the air pushes, but still isn't told the wind |
| **Brain** | 8 cells | 512 cells in two layers |
| **Reward** | Rooms | Rooms, and a crash costs two rooms |
| **Practice** | On the processor | On the graphics card, 32,768 drones at once |

That is why it isn't fair to say "the champion's method is better than evolution". It has better eyes, a bigger brain and far
more practice.

## A fair comparison

- **Three sets of courses:** training, checking during the work, and a final set used only once at the end.
- **The hand-written pilot gets the same 25 inputs** and is tuned on the training courses.
- **Five training runs for every setting that is compared,** because one lucky run proves nothing. The goal pages show the
  spread, not only the best. The champion is the exception: it was trained twice for the final table.

## Performance

| Measured | Result |
|---|---|
| Training with walls and lasers, 8 processes | About 2 million drone-steps per second |
| Open air without lasers, 15 processes | About 9.5 million |
| Drawing 500 drones and 2,000 wind lines at 1080p | About 1.6 ms per frame. 60 frames per second allows 16.7 ms |

- **The lasers are the slow part.** Rewriting that one calculation made it 3 times faster with the same answers.
- **Move all drones together with NumPy,** never one by one, and drop crashed drones from the calculation.
- **Never draw while training.** Training saves flights and the viewer plays them.
- **The graphics card came later.** [Goal 7.3](goals/7.3-graphics-card.md) moves the whole world there, with a test
  that both worlds agree.
- **Only an RTX 4070 was tested for drawing.** Weaker laptops and real phones are still untested.

## Risks

What could have gone wrong, and what was done about it:

| Risk | Answer |
|---|---|
| The page confuses visitors | Goal 3.5, still open: test it on three people who don't program |
| The panel shows too much | Four numbered parts, in the order in which a drone works: sees, feels, brain, decides |
| Learning gets stuck | Go back to the settings that worked, then change one thing at a time |
| Drones forget easy courses | Every generation mixes easy and hard courses |
| Thin things hide between two lasers | [Goal 2.8](goals/2.8-sight.md) compares more lasers, and [goal 7.2](goals/7.2-why-it-fails.md) looks at every failed flight |
| The rules beat the learned pilots | Report it. All get the same inputs, so the result is fair |
| Tuning on the test courses | The final courses are separate, and `final` refuses to run twice |
