# Storm Pilot: the design

How the course, the drone and the learning work, and why. The goals and the repo map are in [PLAN.md](PLAN.md).

## The course

A long corridor, 6 m wide and 4 m high, made of rooms of 8 m. The first room is empty. Every other room gets one random
obstacle:

| Obstacle | What the drone must do |
|---|---|
| **Wall with a window** | Find the hole and aim for it |
| **Pillars** | Slip between them. The hardest one in our tests |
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

Drones fly through each other. They are 500 separate attempts shown together, not a real swarm, and the website says so.

## What the drone knows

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

**Two simplifications to be honest about:** the lasers stay level when the drone leans, like a camera on a stabiliser, and
there are no lasers to the back.

**What it decides:** 3 numbers: how fast to go forward, sideways and up. A small fixed autopilot turns that into leaning
and motor power. So the AI is the pilot, and the autopilot is the drone's own stabiliser. Real drones split the work in a
similar way.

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

### What the tests taught us

Measured on 2026-12-22 with throwaway code on this PC (i5-14600KF, RTX 4070). Each line is one training run, scored on
200 courses it had never seen. **These are early test numbers, not final results.**

| Drone | Training | Wide gaps (3.2 m) | Medium (2.5 m) | Tight (1.8 m) | Medium, wind 8 m/s |
|---|---|---:|---:|---:|---:|
| **Blindfolded** (lasers off) | 50 s | 12% | 0% | 0% | 0% |
| With lasers | 50 s | 73% | 14% | 0% | 8% |
| With lasers, second try | 50 s | 62% | 15% | 0% | 3% |
| With lasers, longer | 4.5 min | 40% | 82% | 42% | 62% |
| With lasers, longer, easy and hard courses mixed | 4 min | 74% | 62% | 49% | 62% |

What that means for the design:

1. **The lasers really matter.** The same drone without them fails. This is our best simple result for the website.
2. **Drones forget.** The longer run became good at medium gaps and worse at wide ones, because it stopped practising
   them. With easy and hard courses mixed, the result was more even, but worse at medium gaps (62% against 82%). Finding a
   better mix is part of goal 2.7.
3. **Pillars are the weak spot.** The mixed pilot failed at about 15% of the pillar rooms, even with wide gaps, and at almost
   no bars or half walls. Pillars are only 0.5 m wide, so they probably slip between two of our lasers. Goal 7.2 later
   proved it.
4. **Never average brains.** One test averaged the ten best brains and got one that couldn't fly. We pick one real brain,
   using separate checking courses.
5. **Learning now takes minutes, not seconds.** Lasers and walls make the simulation several times slower than open air.
6. **The hand-written pilot needs real work.** A quick one finished 49% of the wide courses and none of the tight ones.
   Beating a bad opponent proves nothing, so goal 1.9 builds a proper one.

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

- **Three sets of courses:** training, checking while we work, and a final set used only once at the end.
- **The hand-written pilot gets the same 25 inputs** and is tuned on the training courses.
- **At least 5 training runs per setting,** because one lucky run proves nothing. We show the spread, not only the best.
- **The website shows typical flights too,** not only the most beautiful one.

## Performance

| Measured | Result |
|---|---|
| Training with walls and lasers, 8 processes | About 2 million drone-steps per second |
| Open air without lasers, 15 processes | About 9.5 million |
| Drawing 500 drones and 2,000 wind lines at 1080p | About 1.6 ms per frame. 60 frames per second allows 16.7 ms |

- **The lasers are the slow part.** Rewriting that one calculation made it 3 times faster with the same answers.
- **Move all drones together with NumPy,** never one by one, and drop crashed drones from the calculation.
- **Never draw while training.** Training saves flights and the viewer plays them.
- **Use at most 15 processes,** so the PC stays usable.
- **If it gets too slow,** try Numba, which compiles Python. It isn't installed or tested yet.
- **Only the RTX 4070 was tested for drawing.** A weaker laptop must be tried before publishing.

## What could go wrong

| Risk | What we do |
|---|---|
| Visitors don't understand the page | Goal 3.5: test it on 3 people who don't program, and cut what confuses them |
| The panel is too much information | Start with the grid and the decision. Speed and brain open on a click |
| Learning gets stuck | Go back to the settings that worked, then change one thing at a time |
| Drones forget easy courses | Mix easy and hard courses in every generation |
| Thin things hide between two lasers | Compare 17 lasers with more in goal 2.8, and look at failed flights in the viewer |
| The hand-written pilot wins | Report it. Both get the same inputs, so the result is fair |
| 3D rotation is confusing | Goal 1.5 explains it on one drone first, with a drawing |
| Graphics eat all the time | Boxes and simple colours until the website is live |
| The project grows forever | Phase 3 is a valid place to stop |
