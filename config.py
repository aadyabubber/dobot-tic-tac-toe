"""Configuration constants for Tic-Tac-Toe robot system."""

# Grid dimensions
GRID_ROWS = 3
GRID_COLS = 3

# Logical board cell -> (x, y) world placement coordinates (example values; adjust to calibration)
BLOCK_CENTERS = {
    (0, 0): (249.7, -49.6),
    (0, 1): (249.7, -1.9),
    (0, 2): (249.7, 47.2),
    (1, 0): (284.1, -49.6), 
    (1, 1): (284.1, -1.9), 
    (1, 2): (284.1, 47.2),
    (2, 0): (322.4, -49.6),
    (2, 1): (322.4, -1.9),
    (2, 2): (322.4, 47.26),
}

# Placement Z height (safe place) and pickup Z (approach & pick) example values
PLACE_Z = -48.8  # where to release blocks on board

# Color-specific pickup source definitions
# Each color: approach=(x,y,z above pieces), pick=(x,y,z pick depth), x_increment shifts each subsequent pickup
COLOR_PICK_SOURCES = {
    'red': {
        'approach': (256.4, -121.7, -40),  # x,y,z (above pieces)
        'pick': (256.4, -121.7, -44),    # same x,y, deeper z
        
    },
    'blue': {
        'approach': (256.4, -121.7, -40),
        'pick': (256.4, -121.7, -44),
        
    }
}

# Camera settings
DEFAULT_CAMERA_INDEX = 1
CAMERA_ROTATE_180 = True

# Robot serial
DEFAULT_DOBOT_PORT = 'COM14'

# Vision thresholds (example HSV ranges for red & blue blocks; fine-tune as needed)
import numpy as _np

LOWER_RED1 = _np.array([0, 120, 70])
UPPER_RED1 = _np.array([10, 255, 255])
LOWER_RED2 = _np.array([170, 120, 70])
UPPER_RED2 = _np.array([180, 255, 255])
LOWER_BLUE = _np.array([100, 120, 70])
UPPER_BLUE = _np.array([130, 255, 255])

MIN_RECT_SIZE = 50  # minimum width/height of contour bounding box to consider a block

"""
Project configuration constants for Tic-Tac-Toe with Dobot project.

Central place for tunable constants used by detection, game, and robot modules.
"""
import numpy as np

# # HSV color ranges
# # Red requires two ranges because hue wraps around 180 -> 0
# HSV_RED_RANGE1 = (np.array([0, 120, 70]), np.array([10, 255, 255]))
# HSV_RED_RANGE2 = (np.array([170, 120, 70]), np.array([180, 255, 255]))
# HSV_BLUE_RANGE = (np.array([90, 100, 70]), np.array([130, 255, 255]))

# # Minimum bounding rectangle size (pixels) to consider a detected color patch valid
# MIN_RECT_SIZE = 50

# Grid configuration
GRID_ROWS = 3
GRID_COLS = 3

# Default hardware configuration
DEFAULT_DOBOT_PORT = 'COM14'
DEFAULT_CAMERA_INDEX = 1

# Robot safe/home position - where robot returns after each move
DOBOT_SAFE_HOME = {
    'x': 245.0,
    'y': 0.0,
    'z': -0.0,  # Your specified return position
    'r': 0.0,
}

# Default pickup/place heights (these are suggestions, tune them for your setup)
PICK_APPROACH_Z = -35
PICK_Z = -45
PLACE_APPROACH_Z = -35
PLACE_Z = -50
