"""Flies one course and writes down every moment, so the viewer can draw it."""

import numpy as np

from storm_pilot.flights.flight import CRASHED, ENDINGS, FINISHED, FLYING, MOMENTS_PER_SECOND, STEPS_PER_MOMENT, Flight
from storm_pilot.pilots.team import Team
from storm_pilot.senses.inputs import for_people, inputs_of
from storm_pilot.senses.lasers import NORMAL, RANGE, Sight
from storm_pilot.world import corridor
from storm_pilot.world.corridor import ROOM_LENGTH
from storm_pilot.world.course import NO_BOX, Course, boxes_near
from storm_pilot.world.crash import NAMES, OBSTACLE
from storm_pilot.world.wreck import fall, start_tumbling

AFTER_THE_END = 2 * MOMENTS_PER_SECOND  # keep recording until the last wreck lies still
WIND_EVERY = 4  # metres. The wind is saved at places this far apart


def record(
    pilot,
    course: Course,
    count: int = 1,
    sight: Sight = NORMAL,
    names: list[str] | None = None,
    start_at: np.ndarray | None = None,
) -> tuple[dict, dict]:
    """Returns the header and the arrays of the flight. Arrays are sorted as [moment, drone, number].

    If the drones have names, you can look inside all of them.
    """
    flight = Flight(pilot, [course], course_of=np.zeros(count, int), sight=sight, start_at=start_at)
    everyone = flight.drones.copy()  # all drones, also those that are out
    wreck_numbers = np.zeros(0, int)
    wrecks = everyone.pick(wreck_numbers)
    moments = [everyone.copy()]
    inside = {
        "lasers": np.full((count, len(sight.directions)), RANGE, np.float32),
        "feels": for_people(everyone),
        "wish": np.zeros((count, 3), np.float32),
    }
    if sight.feels_air:
        inside["air_push"] = np.zeros((count, 3), np.float32)
    if hasattr(pilot, "count_cells"):
        inside["cells"] = np.zeros((count, pilot.count_cells(inputs_of(sight))), np.float32)
    inside_moments = []

    while len(flight.numbers) or flight.moment < flight.ended_at.max() + AFTER_THE_END:
        if len(flight.numbers):
            inside["feels"][flight.numbers] = for_people(flight.drones)
            if sight.feels_air:
                inside["air_push"][flight.numbers] = flight.air_push  # from the last moment, as the pilot gets it
            flight.next_moment()
            inside["lasers"][flight.numbers] = flight.lasers
            inside["wish"][flight.numbers] = flight.wish
            if "cells" in inside:
                inside["cells"][flight.numbers] = pilot.cells
        else:
            flight.moment += 1
        inside_moments.append({name: array.copy() for name, array in inside.items()})
        for _ in range(STEPS_PER_MOMENT):
            fall(wrecks, boxes_near(flight.boxes, np.zeros(len(wreck_numbers), int), wrecks.position[:, 0]))
        _copy(flight.drones, everyone, flight.numbers)
        _copy(wrecks, everyone, wreck_numbers)

        ending = flight.ending[flight.numbers]
        ended = flight.numbers[ending != FLYING]
        everyone.position[ended] = flight.end_position[ended]  # exactly where it happened
        new_wrecks = flight.numbers[(ending != FLYING) & (ending != FINISHED)]
        if len(new_wrecks):
            broken = everyone.pick(new_wrecks)
            start_tumbling(broken)
            wrecks.add(broken)
            wreck_numbers = np.concatenate([wreck_numbers, new_wrecks])
        flight.remove_ended()
        moments.append(everyone.copy())

    arrays = {
        "position": np.stack([drones.position for drones in moments]),
        "rotation": np.stack([drones.rotation for drones in moments]),
    }
    # A pilot decides at the start of a moment, so the very last picture has no new decision. It repeats the one before.
    inside_moments.append(inside)
    if names:
        watched = [{"number": number, "label": name} for number, name in enumerate(names)]
    else:
        watched = choose_watched(flight)
    if isinstance(pilot, Team):
        watched = [{**drone, "brain": pilot.has_brain(drone["number"])} for drone in watched]
    numbers = [drone["number"] for drone in watched]
    for name in inside:
        arrays[name] = np.stack([moment[name][numbers] for moment in inside_moments])
    if course.wind:
        arrays["wind"] = _wind_everywhere(flight, len(moments))
    return {**_header(flight, course), "watched": watched}, arrays


def _wind_everywhere(flight: Flight, moments: int) -> np.ndarray:
    """The wind along the corridor, sorted as [moment, place, number], so the viewer can draw it."""
    places = np.arange(0, corridor.LENGTH + 1, WIND_EVERY, np.float32)
    course_of = np.zeros(len(places), int)
    return np.stack([flight.winds.at(moment / MOMENTS_PER_SECOND, course_of, places) for moment in range(moments)])


def choose_watched(flight: Flight) -> list[dict]:
    """The drones you can look inside. Saving the inputs of all 500 would make the file far too big."""
    count = len(flight.ending)
    if count == 1:
        return [{"number": 0, "label": "Drone"}]
    ranking = flight.ranking()
    crashed = ranking[flight.ending[ranking] == CRASHED]
    chosen = {"Best": ranking[0], "Average": ranking[count // 2]}
    if len(crashed):
        chosen["Crashed"] = crashed[len(crashed) // 3]
    return [{"number": int(number), "label": label} for label, number in chosen.items()]


def _copy(some, everyone, numbers) -> None:
    """Writes the drones of a small group back into the big group."""
    everyone.position[numbers] = some.position
    everyone.velocity[numbers] = some.velocity
    everyone.rotation[numbers] = some.rotation


def _header(flight: Flight, course: Course) -> dict:
    return {
        "moments_per_second": MOMENTS_PER_SECOND,
        "corridor": {
            "length": corridor.LENGTH,
            "width": corridor.WIDTH,
            "height": corridor.HEIGHT,
            "room_length": corridor.ROOM_LENGTH,
        },
        "course": {
            "seed": course.seed,
            "gap": course.gap,
            "obstacles": course.obstacles,
            "wind": course.wind,
            "boxes": [box.tolist() for box in course.boxes.reshape(-1, 6) if box[0] != NO_BOX[0]],
        },
        "lasers": {
            "range": RANGE,
            "directions": flight.sight.directions.round(4).tolist(),
            "blindfolded": flight.sight.blindfolded,
        },
        "results": [_result(flight, course, number) for number in range(len(flight.ending))],
    }


def _result(flight: Flight, course: Course, number: int) -> dict:
    metres = float(flight.furthest[number])
    result = {
        "ending": ENDINGS[flight.ending[number]],
        "moment": int(flight.ended_at[number]),
        "metres": round(metres, 2),
    }
    if flight.ending[number] == CRASHED:
        room = int(metres // ROOM_LENGTH)
        touched = flight.touched[number]
        result["into"] = course.obstacles[room] if touched == OBSTACLE else NAMES[touched]
        result["room"] = room + 1  # people count from 1
    return result
