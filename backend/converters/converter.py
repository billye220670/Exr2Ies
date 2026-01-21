"""
Conversion Module
Core logic for converting EXR pixel data to IES photometric data
"""

import numpy as np


def convert_to_grayscale(pixel_data, channels):
    """
    Convert RGB/RGBA pixel data to grayscale using luminance formula

    Args:
        pixel_data: numpy array of pixel data
        channels: number of channels in the pixel data

    Returns:
        numpy array: grayscale pixel data (2D array)
    """
    if channels == 1:
        # Already grayscale
        return pixel_data
    elif channels >= 3:
        # RGB or RGBA - use standard luminance formula
        # Y = 0.2126*R + 0.7152*G + 0.0722*B
        r = pixel_data[:, :, 0]
        g = pixel_data[:, :, 1]
        b = pixel_data[:, :, 2]
        grayscale = 0.2126 * r + 0.7152 * g + 0.0722 * b
        return grayscale
    else:
        raise ValueError(f"Unexpected number of channels: {channels}")


def angle_to_pixel(h_angle, v_angle, width, height):
    """
    Map spherical coordinates (horizontal, vertical angles) to 2D pixel coordinates
    in an equirectangular projection

    Coordinate System:
    - Equirectangular (EXR/HDRI):
        - y=0 (top) = Zenith (up, +90° latitude)
        - y=height/2 (middle) = Horizon (0° latitude)
        - y=height (bottom) = Nadir (down, -90° latitude)

    - IES Type C Photometry:
        - 0° = Nadir (light pointing down)
        - 90° = Horizon (light pointing horizontal)
        - 180° = Zenith (light pointing up)

    Mapping:
        - IES 0° (Nadir) -> EXR bottom (y = height-1)
        - IES 90° (Horizon) -> EXR middle (y = height/2)
        - IES 180° (Zenith) -> EXR top (y = 0)

    Args:
        h_angle: horizontal angle in degrees (0-360)
        v_angle: vertical angle in degrees (0-180)
        width: image width in pixels
        height: image height in pixels

    Returns:
        tuple: (x, y) pixel coordinates
    """
    # Horizontal: 0° -> 0, 360° -> width (linear mapping)
    x = (h_angle / 360.0) * (width - 1)

    # Vertical: INVERTED mapping for correct equirectangular projection
    # IES 0° (Nadir) -> y = height-1 (bottom)
    # IES 180° (Zenith) -> y = 0 (top)
    y = (1.0 - v_angle / 180.0) * (height - 1)

    # Clamp to valid pixel range and convert to integer
    x = int(np.clip(x, 0, width - 1))
    y = int(np.clip(y, 0, height - 1))

    return x, y


def sample_at_angles(grayscale, width, height, vertical_angles, horizontal_angles):
    """
    Sample the grayscale image at specified spherical angles

    Args:
        grayscale: 2D numpy array of grayscale pixel data
        width: image width
        height: image height
        vertical_angles: list of vertical angles in degrees
        horizontal_angles: list of horizontal angles in degrees

    Returns:
        2D numpy array: candela values [num_vertical x num_horizontal]
    """
    num_vertical = len(vertical_angles)
    num_horizontal = len(horizontal_angles)

    # Initialize output array
    candela_values = np.zeros((num_vertical, num_horizontal))

    # Sample at each angle combination
    for i, v_angle in enumerate(vertical_angles):
        for j, h_angle in enumerate(horizontal_angles):
            x, y = angle_to_pixel(h_angle, v_angle, width, height)
            candela_values[i, j] = grayscale[y, x]

    return candela_values


def normalize_and_scale(candela_values, max_candela=1000):
    """
    Normalize candela values to [0, max_candela] range

    Args:
        candela_values: 2D numpy array of raw intensity values
        max_candela: maximum candela value to scale to

    Returns:
        2D numpy array: normalized and scaled candela values
    """
    # Find the maximum value
    max_value = np.max(candela_values)

    if max_value > 0:
        # Normalize to [0, 1] then scale to [0, max_candela]
        normalized = (candela_values / max_value) * max_candela
    else:
        # All zeros - return as is
        normalized = candela_values

    return normalized


def exr_to_ies(pixel_data, width, height, channels, vertical_resolution=37, horizontal_resolution=73, max_candela=1000):
    """
    Convert EXR pixel data to IES photometric data

    Args:
        pixel_data: numpy array of pixel data from EXR file
        width: image width in pixels
        height: image height in pixels
        channels: number of color channels
        vertical_resolution: number of vertical angle samples (default: 37 for 5° increments)
        horizontal_resolution: number of horizontal angle samples (default: 73 for 5° increments)
        max_candela: maximum candela value for normalization

    Returns:
        dict: IES photometric data with keys:
            - vertical_angles: list of vertical angles
            - horizontal_angles: list of horizontal angles
            - candela_values: 2D array of candela values
            - num_vertical: number of vertical angles
            - num_horizontal: number of horizontal angles
    """
    # Step 1: Convert to grayscale
    grayscale = convert_to_grayscale(pixel_data, channels)

    # Step 2: Generate angle arrays
    # Vertical: 0° to 180° (nadir to zenith)
    vertical_angles = np.linspace(0, 180, vertical_resolution).tolist()

    # Horizontal: 0° to 360°
    horizontal_angles = np.linspace(0, 360, horizontal_resolution).tolist()

    # Step 3: Sample at IES angles
    candela_raw = sample_at_angles(grayscale, width, height, vertical_angles, horizontal_angles)

    # Step 4: Normalize and scale to candela
    candela_values = normalize_and_scale(candela_raw, max_candela)

    # Return photometric data
    return {
        'vertical_angles': vertical_angles,
        'horizontal_angles': horizontal_angles,
        'candela_values': candela_values,
        'num_vertical': len(vertical_angles),
        'num_horizontal': len(horizontal_angles)
    }
