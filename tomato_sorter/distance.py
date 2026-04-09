def estimate_distance_cm(bbox_width_px: float, focal_length_px: float, object_width_cm: float) -> float:
    if bbox_width_px <= 0:
        return -1.0
    return (focal_length_px * object_width_cm) / bbox_width_px

