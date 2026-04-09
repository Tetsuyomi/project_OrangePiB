from tomato_sorter.distance import estimate_distance_cm


def test_estimate_distance_positive() -> None:
    distance = estimate_distance_cm(100.0, focal_length_px=900.0, object_width_cm=6.5)
    assert round(distance, 2) == 58.5


def test_estimate_distance_zero_width() -> None:
    assert estimate_distance_cm(0.0, 900.0, 6.5) == -1.0

