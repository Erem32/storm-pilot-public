# Documentation

| Document | What it answers |
|---|---|
| [Design](DESIGN.md) | How does it work, and why was it built this way? |
| [Roadmap](ROADMAP.md) | What was built in which order, how was it checked, and what is still open? |
| [Goal pages](#goal-pages) | What did each step add, and what did its check really show? |

**With ten minutes,** read [what is possible](goals/7.1-what-is-possible.md), [why it fails](goals/7.2-why-it-fails.md) and
[the final table](goals/6.4-final-table.md). They tell how the best pilot went from 10.8% to 96.5% on the hardest courses.

## The code in five files

Everything else helps these five.

| File | Job |
|---|---|
| [`flights/flight.py`](../simulation/storm_pilot/flights/flight.py) | The loop: look, decide, move, check |
| [`world/drone.py`](../simulation/storm_pilot/world/drone.py) | The physics of a drone |
| [`senses/lasers.py`](../simulation/storm_pilot/senses/lasers.py) | How it sees |
| [`pilots/brain.py`](../simulation/storm_pilot/pilots/brain.py) | How it decides |
| [`training/evolution.py`](../simulation/storm_pilot/training/evolution.py) | How it learns |

## The pilots

| Name | What it is |
|---|---|
| **Straight ahead** | Always says "forward". The lowest bar |
| **Rules** | Three fixed rules, no learning. The opponent that the learned pilots have to beat |
| **Evolution** | A small neural network. The best of 500 are copied with small changes, again and again |
| **PPO** | The same small network, trained with deep reinforcement learning. Also called the rival |
| **Champion** | PPO with better senses, a bigger network and training on the graphics card |
| **Cheat** | Knows the whole map and the exact wind. Shows what is possible, and never competes |

## Goal pages

Courses come in three sizes: **easy** (gaps of 3.2 m), **medium** (2.5 m) and **tight** (1.8 m). A storm is wind of 10 m/s on average.

### 1. The world

| Goal | Main result |
|---|---|
| [1.1 Setup](goals/1.1-setup.md) | Python writes a file, and the browser shows it |
| [1.2 The corridor](goals/1.2-corridor.md) | The size lives in one place, and the viewer draws what the file says |
| [1.3 The drone](goals/1.3-drone.md) | A test reads back exactly the numbers that were saved |
| [1.4 It falls](goals/1.4-falling.md) | 2 m in 0.60 s. The formula says 0.61 s |
| [1.5 It flies](goals/1.5-flying.md) | It leans up to 40° first and gets fast afterwards |
| [1.6 Obstacles and crashes](goals/1.6-obstacles.md) | Any course can be rebuilt from two numbers |
| [1.7 The lasers](goals/1.7-lasers.md) | The fast calculation agrees with a slow, simple one within 3 cm |
| [1.8 The inputs panel](goals/1.8-inputs.md) | All 25 inputs of a drone are visible next to the 3D view |
| [1.9 A pilot with rules](goals/1.9-rules.md) | Finishes 80% of easy and 26% of tight courses |

### 2. Learning

| Goal | Main result |
|---|---|
| [2.1 One brain](goals/2.1-brain.md) | A neural network of 235 numbers flies the drone |
| [2.2 Generation 1](goals/2.2-swarm.md) | The best of 500 random brains gets 52 m far, by pure luck |
| [2.3 The score](goals/2.3-score.md) | One simple score: the average number of rooms |
| [2.4 The next generation](goals/2.4-evolution.md) | The middle score climbs from 0.26 to 4.89 rooms in 20 generations |
| [2.5 Watch it train](goals/2.5-live.md) | New generations appear in the viewer by themselves |
| [2.6 It learns the easy course](goals/2.6-easy.md) | 89% of easy courses, but 0% of tight ones |
| [2.7 Smaller gaps](goals/2.7-ladder.md) | One pilot for all gaps: 98.5% easy, 93% medium, 83% tight |
| [2.8 Do the lasers matter?](goals/2.8-sight.md) | Medium courses: 1% blindfolded, 67% with 17 lasers, 97% with 29 |
| [2.9 The first video](goals/2.9-video.md) | Four generations on one course: 0, 3, 208 and 440 of 500 finish |

### 3. The public page

| Goal | Main result |
|---|---|
| [3.1 Small files](goals/3.1-small-files.md) | 112 MB of flights become 8.1 MB |
| [3.2 The page](goals/3.2-page.md) | Every number on the page comes from a file |
| [3.3 Every device](goals/3.3-devices.md) | About 350 KB for the first view, and a video where 3D doesn't work |
| [3.4 In the portfolio](goals/3.4-portfolio.md) | Before and after, in two recordings on https://mateusz-majos.dev |

### 4. The storm

| Goal | Main result |
|---|---|
| [4.1 and 4.2 Wind](goals/4.1-visible-wind.md) | Without wind, a flight is still identical byte by byte |
| [4.3 The old pilot in a new storm](goals/4.3-old-pilot.md) | The best calm-air pilot drops from 83% to 0% on tight courses |
| [4.4 and 4.5 Training in the storm](goals/4.4-storm-training.md) | Better in the storm (medium: 13% to 50%), but worse in calm air |

### 5. Kubernetes and Grafana

| Goal | Main result |
|---|---|
| [5.1 In a container](goals/5.1-container.md) | The same brain on Windows and in the container, down to the last bit |
| [5.2 The list of experiments](goals/5.2-experiments.md) | 8 workers take 60 experiments, each exactly once |
| [5.3 The cluster](goals/5.3-cluster.md) | Five workers start with one command. Includes three mistakes and their fixes |
| [5.4 Kill a worker](goals/5.4-kill-a-worker.md) | A killed worker's experiment is taken over, and 10 of 10 results arrive |
| [5.5 Grafana](goals/5.5-grafana.md) | The dashboard matches the workers' own logs |
| [5.6 Real questions](goals/5.6-real-questions.md) | No clear winner after 25 trainings. 15 workers are 5.6 times as fast as one |

### 6. Deep learning

| Goal | Main result |
|---|---|
| [6.1 to 6.3 The deep learning rival](goals/6.1-rival.md) | PPO in PyTorch flies the same world, to the centimetre |
| [6.4 The final table](goals/6.4-final-table.md) | The champion finishes 96.5% of tight storm courses. The next best pilot finishes 10.8% |
| [6.5 The race](goals/6.5-race.md) | The rules win one race against evolution, which shows that one race proves nothing |

### 7. The champion

| Goal | Main result |
|---|---|
| [7.1 What is possible?](goals/7.1-what-is-possible.md) | The cheat finishes 89% of tight storm courses, so they can be solved |
| [7.2 Why it fails](goals/7.2-why-it-fails.md) | Four clear causes, none of them fixed by longer training |
| [7.3 32,768 drones at once](goals/7.3-graphics-card.md) | About 1.1 million decisions per second on one graphics card |
| [7.4 The champion](goals/7.4-champion.md) | 30 failures in 9,000 flights, 25 of them in the hardest setting |
