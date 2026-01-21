"""
Generate a test EXR file with realistic light distribution
This creates an equirectangular light map with a gradient pattern
"""

import numpy as np
import OpenEXR
import Imath
import sys
import os

def generate_realistic_exr(output_path, width=2048, height=1024):
    """
    Generate a realistic EXR light map with varied brightness

    Creates a spotlight-like pattern with:
    - Bright center (simulating a light source)
    - Gradual falloff towards edges
    - Some variation to simulate real-world lighting
    """

    # Create coordinate grids
    y_coords = np.linspace(0, np.pi, height)  # 0 to 180 degrees
    x_coords = np.linspace(0, 2 * np.pi, width)  # 0 to 360 degrees

    # Create meshgrid
    X, Y = np.meshgrid(x_coords, y_coords)

    # Create a spotlight pattern
    # Center spotlight at 90 degrees vertical (equator)
    center_v = np.pi / 2
    center_h = np.pi  # 180 degrees

    # Calculate distance from center
    dist_v = (Y - center_v) ** 2
    dist_h = np.minimum(np.abs(X - center_h), 2 * np.pi - np.abs(X - center_h)) ** 2

    # Combined distance
    dist = np.sqrt(dist_v + dist_h)

    # Create falloff pattern (brighter at center, dimmer at edges)
    # Using a Gaussian-like falloff
    intensity = np.exp(-dist * 2.0)

    # Add some base ambient light (10% of max)
    intensity = intensity * 0.9 + 0.1

    # Add some noise for realism (5% variation)
    noise = np.random.normal(0, 0.05, intensity.shape)
    intensity = np.clip(intensity + noise, 0, 1)

    # Scale to a reasonable range (0-10 for HDR)
    intensity = intensity * 10.0

    # Convert to float32
    pixel_data = intensity.astype(np.float32)

    # Write to EXR file
    print(f"Generating EXR file: {output_path}")
    print(f"  Dimensions: {width} x {height}")
    print(f"  Min value: {pixel_data.min():.4f}")
    print(f"  Max value: {pixel_data.max():.4f}")
    print(f"  Mean value: {pixel_data.mean():.4f}")

    # Create header
    header = OpenEXR.Header(width, height)

    # Set data window
    header['dataWindow'] = Imath.Box2i(Imath.V2i(0, 0), Imath.V2i(width - 1, height - 1))

    # Set display window
    header['displayWindow'] = Imath.Box2i(Imath.V2i(0, 0), Imath.V2i(width - 1, height - 1))

    # Set channels
    header['channels'] = {'Y': Imath.Channel(Imath.PixelType(Imath.PixelType.FLOAT))}

    # Create output file
    exr_file = OpenEXR.OutputFile(output_path, header)

    # Write pixel data
    pixel_string = pixel_data.tobytes()
    exr_file.writePixels({'Y': pixel_string})

    exr_file.close()

    print(f"✓ Successfully generated: {output_path}\n")

    return output_path


if __name__ == '__main__':
    # Generate in the parent directory
    output_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'testIES_realistic.exr')

    generate_realistic_exr(output_path)

    print("You can now use this file for testing:")
    print(f"  1. Test with backend: python backend/test_conversion.py")
    print(f"  2. Upload via web UI: testIES_realistic.exr")
    print(f"  3. Import to Unreal Engine\n")
