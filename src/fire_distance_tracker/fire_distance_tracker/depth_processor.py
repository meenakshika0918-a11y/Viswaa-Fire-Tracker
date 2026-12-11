
import numpy as np


class DepthProcessor:

    def __init__(self, depth_scale=0.001, min_depth=0.15, max_depth=8.0):
        self.depth_scale = depth_scale
        self.min_depth = min_depth
        self.max_depth = max_depth

    def get_distance(self, depth_image, x1, y1, x2, y2):
        height, width = depth_image.shape[:2]

        x1 = max(0, min(width - 1, int(x1)))
        x2 = max(0, min(width, int(x2)))
        y1 = max(0, min(height - 1, int(y1)))
        y2 = max(0, min(height, int(y2)))

        if x2 <= x1 or y2 <= y1:
            return None

        # Use the central part of the bounding box to reduce
        # background measurements near the edges.
        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2

        roi_width = max(3, int((x2 - x1) * 0.3))
        roi_height = max(3, int((y2 - y1) * 0.3))

        rx1 = max(x1, cx - roi_width // 2)
        rx2 = min(x2, cx + roi_width // 2)
        ry1 = max(y1, cy - roi_height // 2)
        ry2 = min(y2, cy + roi_height // 2)

        roi = depth_image[ry1:ry2, rx1:rx2]

        if roi.size == 0:
            return None

        if depth_image.dtype == np.uint16:
            distances = roi.astype(np.float32) * self.depth_scale
        else:
            distances = roi.astype(np.float32)

        valid = distances[
            np.isfinite(distances) &
            (distances >= self.min_depth) &
            (distances <= self.max_depth)
        ]

        if len(valid) == 0:
            return None

        return float(np.median(valid))

