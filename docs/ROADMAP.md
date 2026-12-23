# Roadmap

The project was planned as 44 small goals in 7 phases. Each goal adds one thing that can be seen or measured, and comes with
a check. The linked pages show what the check really gave, including the results that were worse than hoped.

**Status:** 42 of 44 goals are done. Two are open:

- **3.5:** show the page to three people who don't program, and change what confuses them.
- **5.7:** store finished runs in AWS S3. This one is optional.

| Phase | Result | Done |
|---|---|---:|
| [1. The world](#phase-1-the-world) | One drone flies a random course, and everything it senses is visible | 9 of 9 |
| [2. Learning](#phase-2-learning) | 500 drones learn to fly by evolution | 9 of 9 |
| [3. The public page](#phase-3-the-public-page) | Recorded flights and results for visitors | 4 of 5 |
| [4. The storm](#phase-4-the-storm) | Wind, and training in it | 5 of 5 |
| [5. Kubernetes and Grafana](#phase-5-kubernetes-and-grafana) | Many trainings at once, with monitoring | 6 of 7 |
| [6. Deep learning](#phase-6-deep-learning) | A second way to learn, and a fair comparison | 5 of 5 |
| [7. The champion](#phase-7-the-champion) | The best drone that the project could train | 4 of 4 |

## Phase 1: the world

One drone flies a random course in 3D, with visible lasers and its inputs beside it. Nothing learns yet.

| Goal | What it adds | Check |
|---|---|---|
| [1.1 Setup](goals/1.1-setup.md) | Both halves run, and the browser shows a file that Python wrote | Run Python again, reload, and the time on the page changes |
| [1.2 The corridor](goals/1.2-corridor.md) | An empty 3D corridor to look around in | The size on the page matches the design: 6 m wide, 4 m high |
| [1.3 The drone](goals/1.3-drone.md) | A drone model with four rotors | It is clearly a drone from every side |
| [1.4 It falls](goals/1.4-falling.md) | Gravity, play and pause, a time bar | From the middle of the corridor it lands after about 0.6 seconds |
| [1.5 It flies](goals/1.5-flying.md) | The autopilot, and a pilot that only says "straight ahead" | It leans forward **before** it speeds up |
| [1.6 Obstacles and crashes](goals/1.6-obstacles.md) | Four kinds of obstacles, crashes and wrecks | The page says what it hit and where. The same seed gives the same course |
| [1.7 The lasers](goals/1.7-lasers.md) | 17 lasers, green for far and red for near | Every laser ends exactly on a surface or at 8 m |
| [1.8 The inputs panel](goals/1.8-inputs.md) | The grid of distances, speed, lean and decision | In front of a window, the green patch in the grid is where the hole is |
| [1.9 A pilot with rules](goals/1.9-rules.md) | A pilot made of fixed rules dodges with the same inputs | It finishes more than half of the easy courses |

## Phase 2: learning

Click through the generations and watch clumsy drones become good ones.

| Goal | What it adds | Check |
|---|---|---|
| [2.1 One brain](goals/2.1-brain.md) | A random brain flies, and its 8 cells light up in the panel | Three seeds fly in three different ways, all badly |
| [2.2 Generation 1](goals/2.2-swarm.md) | 500 random brains at once, with an "alive" counter | The counter falls as they crash, and the picture stays smooth |
| [2.3 The score](goals/2.3-score.md) | A live ranking | The drone that got furthest is first |
| [2.4 The next generation](goals/2.4-evolution.md) | Copy the best, change them a little, repeat | The middle score of generation 10 beats generation 1 |
| [2.5 Watch it train](goals/2.5-live.md) | New generations appear while the training runs | The generation number climbs without touching the browser |
| [2.6 It learns the easy course](goals/2.6-easy.md) | The first really good pilot | It finishes at least half of 200 easy courses it has never seen |
| [2.7 Smaller gaps](goals/2.7-ladder.md) | The difficulty ladder, with easy and hard courses mixed | One pilot handles easy **and** tight gaps, better than the prototype's 74% and 49% |
| [2.8 Do the lasers matter?](goals/2.8-sight.md) | Blindfolded against 17 and 29 lasers, 5 runs each | One table with a clear answer |
| [2.9 The first video](goals/2.9-video.md) | Several generations on the same course | Someone who knows nothing about it understands it (**not tested yet**) |

## Phase 3: the public page

| Goal | What it adds | Check |
|---|---|---|
| [3.1 Small files](goals/3.1-small-files.md) | A handful of flights, packed for the web | Each one is under about 2 MB and looks the same as before |
| [3.2 The page](goals/3.2-page.md) | Replay, results and limits for visitors | Every number on it comes from a saved result |
| [3.3 Every device](goals/3.3-devices.md) | A phone layout, and a video where 3D doesn't work | Open it on a phone and on a laptop without a gaming graphics card (**not tested on real devices yet**) |
| [3.4 In the portfolio](goals/3.4-portfolio.md) | Two recordings on https://mateusz-majos.dev: before and after | The rest of the site loads as fast as before |
| 3.5 The 30-second test (**open**) | Changes after showing it to three people who don't program | They can say what the drones do and what they see |

## Phase 4: the storm

| Goal | What it adds | Check |
|---|---|---|
| [4.1 Visible wind](goals/4.1-visible-wind.md) | Streaks and an arrow, from any direction, with gusts | The streaks and the arrow always agree |
| [4.2 Wind that pushes](goals/4.1-visible-wind.md) | The wind moves the drones | A hovering drone drifts the way the streaks go |
| [4.3 Old pilot, new storm](goals/4.3-old-pilot.md) | The pilot from phase 2 in calm, medium and strong wind | A table shows how much worse it gets |
| [4.4 Training in wind](goals/4.4-storm-training.md) | Wind joins the difficulty ladder | The new pilot beats the old one in the storm |
| [4.5 Learning against rules](goals/4.4-storm-training.md) | Both pilots on the same courses in the same wind | One table, whoever wins |

## Phase 5: Kubernetes and Grafana

One training takes minutes on several processor cores, and good answers need dozens of them. So **each worker does one whole
training**.

| Goal | What it adds | Check |
|---|---|---|
| [5.1 In a container](goals/5.1-container.md) | Training runs in Docker | The same seed gives the same scores as without Docker |
| [5.2 The list of experiments](goals/5.2-experiments.md) | A table in PostgreSQL. A worker takes a row, locks it and saves the result | Two workers never take the same one |
| [5.3 The cluster](goals/5.3-cluster.md) | Five workers on a local Kubernetes cluster (k3s in Docker) | `kubectl get pods` shows five, and results arrive |
| [5.4 Kill a worker](goals/5.4-kill-a-worker.md) | A dead worker's experiment goes to another one | Delete a pod in the middle. No result is missing |
| [5.5 Grafana](goals/5.5-grafana.md) | Live progress, best score, workers | The numbers match the workers' logs |
| [5.6 Real questions](goals/5.6-real-questions.md) | Brain size and amount of change, 5 runs each | A results table, and the speed with 1, 5, 10 and 15 workers |
| 5.7 AWS S3 (**open**, optional) | Finished runs are stored in S3 | Delete a run locally and load it back |

## Phase 6: deep learning

| Goal | What it adds | Check |
|---|---|---|
| [6.1 The same drone in PyTorch](goals/6.1-rival.md) | The same inputs and decisions for PPO, a common reinforcement learning method | One flight gives the same result in NumPy and PyTorch |
| [6.2 Empty corridor](goals/6.1-rival.md) | PPO learns to fly straight | It reaches the end |
| [6.3 Obstacles](goals/6.1-rival.md) | PPO trains on the full course | It beats a random brain clearly |
| [6.4 The final table](goals/6.4-final-table.md) | All pilots on courses that nobody has used before. Made after phase 7 | One table, whoever wins |
| [6.5 The race](goals/6.5-race.md) | Rules, evolution and PPO in one flight | All three fly the same course at the same time |

## Phase 7: the champion

Until here, all pilots had the same small brain and the same eyes, to compare them fairly. Now only the result counts.

| Goal | What it adds | Check |
|---|---|---|
| [7.1 What is possible?](goals/7.1-what-is-possible.md) | A cheating pilot that knows the map and the wind | If even the cheat crashes, more training would be wasted |
| [7.2 Why it fails](goals/7.2-why-it-fails.md) | The cause of every crash, and one fix for each | The most common crash is gone afterwards |
| [7.3 The graphics card](goals/7.3-graphics-card.md) | The same world for 32,768 drones at once | A test flies the same drones in both worlds |
| [7.4 The champion](goals/7.4-champion.md) | The best drone, trained with all of it | It comes close to the cheat on unseen courses |

## Left out on purpose

- **Flying it with the keyboard.** It needs a live connection between Python and the browser, and nothing else depends on it.
- **An exact model of air.** The wind blows straight through walls. It tests the pilots and doesn't predict real air flow.
