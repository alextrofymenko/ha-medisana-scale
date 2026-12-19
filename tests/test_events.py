from custom_components.medisana.events import readings_event
from custom_components.medisana.parser import UserMeasurement

NOW = 1_760_000_000
ADDRESS = "A4:C1:38:00:00:00"


def reading(user_id: int, timestamp: int, **values) -> UserMeasurement:
    return UserMeasurement(user_id=user_id, timestamp=timestamp, **{"weight_kg": 70.0, **values})


def stamps(event: dict) -> list[tuple[int, int]]:
    return [(r["user_id"], r["timestamp"]) for r in event["readings"]]


def test_every_reading_of_the_sync_is_passed_on_oldest_first():
    sync = [reading(2, 300), reading(1, 100), reading(2, 200)]
    assert stamps(readings_event(ADDRESS, sync, NOW)) == [(1, 100), (2, 200), (2, 300)]


def test_a_reading_carries_its_own_time_and_values():
    sync = [reading(2, 100, height_m=1.8, fat_pct=25.5, water_pct=52.2, muscle_pct=35.5, bone_pct=3.3)]
    assert readings_event(ADDRESS, sync, NOW) == {
        "address": ADDRESS,
        "readings": [{
            "user_id": 2,
            "timestamp": 100,
            "weight_kg": 70.0,
            "bmi": 21.6,
            "fat_pct": 25.5,
            "water_pct": 52.2,
            "muscle_pct": 35.5,
            "bone_pct": 3.3,
        }],
    }


def test_values_the_sync_lacks_stay_empty():
    (only,) = readings_event(ADDRESS, [reading(2, 100)], NOW)["readings"]
    assert [only[k] for k in ("bmi", "fat_pct", "water_pct", "muscle_pct", "bone_pct")] == [None] * 5


def test_readings_that_cannot_be_placed_in_time_are_left_out():
    sync = [reading(2, 0), reading(2, NOW + 1), reading(2, NOW)]
    assert stamps(readings_event(ADDRESS, sync, NOW)) == [(2, NOW)]


def test_a_reading_without_weight_is_left_out():
    assert readings_event(ADDRESS, [reading(2, 100, weight_kg=None)], NOW)["readings"] == []


def test_a_reading_sent_twice_appears_once():
    assert stamps(readings_event(ADDRESS, [reading(2, 100), reading(2, 100)], NOW)) == [(2, 100)]
