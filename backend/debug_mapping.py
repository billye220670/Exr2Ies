"""
Debug script to verify the coordinate mapping fix
Creates a vertical gradient EXR and tests the IES conversion
"""

import sys
import os

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.dirname(__file__))

import numpy as np
import OpenEXR
import Imath

from converters.exr_reader import read_exr
from converters.converter import angle_to_pixel, exr_to_ies


def create_vertical_gradient(output_path, width=2048, height=1024):
    """
    Create a vertical gradient EXR:
    - Top (y=0) = Black (0.0)
    - Bottom (y=height) = White (1.0)
    """
    print("=" * 60)
    print("Creating Vertical Gradient Test Image")
    print("=" * 60)

    # Create linear gradient: top=0, bottom=1
    gradient = np.linspace(0, 1, height).reshape(-1, 1)
    pixel_data = np.tile(gradient, (1, width)).astype(np.float32)

    print(f"  Image size: {width} x {height}")
    print(f"  Top row (y=0): {pixel_data[0, 0]:.4f} (should be 0.0 = Black)")
    print(f"  Middle row (y={height//2}): {pixel_data[height//2, 0]:.4f} (should be 0.5 = Gray)")
    print(f"  Bottom row (y={height-1}): {pixel_data[height-1, 0]:.4f} (should be 1.0 = White)")

    # Write EXR
    header = OpenEXR.Header(width, height)
    header['channels'] = {'Y': Imath.Channel(Imath.PixelType(Imath.PixelType.FLOAT))}

    exr_file = OpenEXR.OutputFile(output_path, header)
    exr_file.writePixels({'Y': pixel_data.tobytes()})
    exr_file.close()

    print(f"\n  Saved to: {output_path}")
    return pixel_data


def test_coordinate_mapping(width=2048, height=1024):
    """Test the angle_to_pixel mapping function"""
    print("\n" + "=" * 60)
    print("Testing Coordinate Mapping: angle_to_pixel()")
    print("=" * 60)

    test_angles = [0, 45, 90, 135, 180]

    print(f"\n  {'V_Angle':>8} | {'Expected Y':>12} | {'Actual Y':>10} | {'Status':>8}")
    print(f"  {'-'*8} | {'-'*12} | {'-'*10} | {'-'*8}")

    all_correct = True
    for v_angle in test_angles:
        x, y = angle_to_pixel(0, v_angle, width, height)

        # Expected mapping:
        # v_angle 0 (Nadir) -> y = height-1 (bottom)
        # v_angle 90 (Horizon) -> y = height/2 (middle)
        # v_angle 180 (Zenith) -> y = 0 (top)
        expected_y = int((1.0 - v_angle / 180.0) * (height - 1))

        status = "OK" if y == expected_y else "WRONG"
        if y != expected_y:
            all_correct = False

        print(f"  {v_angle:>8} | {expected_y:>12} | {y:>10} | {status:>8}")

    print(f"\n  Mapping test: {'PASSED' if all_correct else 'FAILED'}")
    return all_correct


def test_conversion_with_gradient(gradient_path):
    """Test the full conversion pipeline with vertical gradient"""
    print("\n" + "=" * 60)
    print("Testing Full Conversion Pipeline")
    print("=" * 60)

    # Read the gradient EXR
    pixel_data, width, height, channels = read_exr(gradient_path)

    print(f"\n  Input image:")
    print(f"    Size: {width} x {height}")
    print(f"    Top (y=0): {pixel_data[0, 0]:.4f}")
    print(f"    Middle (y={height//2}): {pixel_data[height//2, 0]:.4f}")
    print(f"    Bottom (y={height-1}): {pixel_data[height-1, 0]:.4f}")

    # Convert to IES
    photometric_data = exr_to_ies(pixel_data, width, height, channels,
                                   vertical_resolution=37, max_candela=1000)

    candela = photometric_data['candela_values']
    v_angles = photometric_data['vertical_angles']

    # Check specific angles (using first horizontal angle, index 0)
    print(f"\n  IES Output (first horizontal plane):")
    print(f"    {'V_Angle':>8} | {'Candela':>10} | {'Expected':>10} | {'Status':>8}")
    print(f"    {'-'*8} | {'-'*10} | {'-'*10} | {'-'*8}")

    # For vertical gradient (top=black=0, bottom=white=1):
    # - IES 0 (Nadir) samples bottom -> white -> HIGH candela
    # - IES 90 (Horizon) samples middle -> gray -> MEDIUM candela
    # - IES 180 (Zenith) samples top -> black -> LOW candela

    test_indices = [0, 18, 36]  # 0, 90, 180 degrees
    expected_pattern = ["HIGH (1000)", "MEDIUM (~500)", "LOW (0)"]

    all_correct = True
    for idx, expected in zip(test_indices, expected_pattern):
        v_angle = v_angles[idx]
        c = candela[idx, 0]

        # Check if the pattern matches expectation
        if idx == 0 and c < 900:  # Should be HIGH
            all_correct = False
            status = "WRONG"
        elif idx == 18 and (c < 400 or c > 600):  # Should be MEDIUM
            all_correct = False
            status = "WRONG"
        elif idx == 36 and c > 100:  # Should be LOW
            all_correct = False
            status = "WRONG"
        else:
            status = "OK"

        print(f"    {v_angle:>8.1f} | {c:>10.2f} | {expected:>10} | {status:>8}")

    print(f"\n  Conversion test: {'PASSED' if all_correct else 'FAILED'}")

    # Print full vertical profile
    print(f"\n  Full Vertical Profile (Candela at h_angle=0):")
    print(f"    Angle 0 (Nadir): {candela[0, 0]:.2f} cd")
    print(f"    Angle 45: {candela[9, 0]:.2f} cd")
    print(f"    Angle 90 (Horizon): {candela[18, 0]:.2f} cd")
    print(f"    Angle 135: {candela[27, 0]:.2f} cd")
    print(f"    Angle 180 (Zenith): {candela[36, 0]:.2f} cd")

    # Verify linear distribution
    print(f"\n  Pattern Analysis:")
    print(f"    The candela should decrease linearly from 0 to 180 degrees.")
    print(f"    0 -> 90 -> 180 should be: HIGH -> MEDIUM -> LOW")
    print(f"    Actual: {candela[0,0]:.0f} -> {candela[18,0]:.0f} -> {candela[36,0]:.0f}")

    is_linear = candela[0, 0] > candela[18, 0] > candela[36, 0]
    print(f"    Linear decreasing: {'YES' if is_linear else 'NO (V-shape bug!)'}")

    return all_correct and is_linear


if __name__ == '__main__':
    # Create test gradient
    gradient_path = os.path.join(os.path.dirname(__file__), 'test_gradient.exr')
    create_vertical_gradient(gradient_path)

    # Test coordinate mapping
    mapping_ok = test_coordinate_mapping()

    # Test full conversion
    conversion_ok = test_conversion_with_gradient(gradient_path)

    print("\n" + "=" * 60)
    if mapping_ok and conversion_ok:
        print("ALL TESTS PASSED!")
        print("The V-shape bug has been fixed.")
    else:
        print("TESTS FAILED - There may still be issues.")
    print("=" * 60)

    # Cleanup
    if os.path.exists(gradient_path):
        os.remove(gradient_path)
        print(f"\nCleaned up: {gradient_path}")
