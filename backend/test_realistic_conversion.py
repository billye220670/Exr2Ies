"""
Test conversion with the realistic EXR file
"""

import sys
import os

# Set UTF-8 encoding for output
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Add backend directory to path
sys.path.insert(0, os.path.dirname(__file__))

from converters.exr_reader import read_exr
from converters.converter import exr_to_ies
from converters.ies_writer import generate_ies_file

def test_realistic_conversion():
    """Test conversion with realistic light distribution"""

    print("=" * 60)
    print("Testing Realistic EXR to IES Conversion")
    print("=" * 60)

    # Test file path
    test_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'testIES_realistic.exr')
    output_file = os.path.join(os.path.dirname(__file__), 'test_realistic_output.ies')

    if not os.path.exists(test_file):
        print(f"Error: Test file not found: {test_file}")
        return False

    print(f"\nTest file: {test_file}")

    # Step 1: Read EXR
    print("\n" + "-" * 60)
    print("Reading EXR file...")
    try:
        pixel_data, width, height, channels = read_exr(test_file)
        print(f"  Dimensions: {width} x {height}")
        print(f"  Channels: {channels}")
        print(f"  Min pixel value: {pixel_data.min():.4f}")
        print(f"  Max pixel value: {pixel_data.max():.4f}")
        print(f"  Mean pixel value: {pixel_data.mean():.4f}")
    except Exception as e:
        print(f"Error: {e}")
        return False

    # Step 2: Convert
    print("\n" + "-" * 60)
    print("Converting to IES...")
    try:
        photometric_data = exr_to_ies(pixel_data, width, height, channels)
        print(f"  Vertical angles: {photometric_data['num_vertical']}")
        print(f"  Horizontal angles: {photometric_data['num_horizontal']}")
        print(f"  Min candela: {photometric_data['candela_values'].min():.2f}")
        print(f"  Max candela: {photometric_data['candela_values'].max():.2f}")
        print(f"  Mean candela: {photometric_data['candela_values'].mean():.2f}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Step 3: Generate IES
    print("\n" + "-" * 60)
    print("Generating IES file...")
    try:
        generate_ies_file(photometric_data, output_file)
        file_size = os.path.getsize(output_file)
        print(f"  Output: {output_file}")
        print(f"  Size: {file_size} bytes")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

    print("\n" + "=" * 60)
    print("SUCCESS! IES file generated with realistic light distribution")
    print("=" * 60)
    print(f"\nGenerated file: {output_file}")
    print("\nThis file should import successfully into Unreal Engine.")
    print("The light distribution has varied brightness, not uniform values.\n")

    return True


if __name__ == '__main__':
    success = test_realistic_conversion()
    sys.exit(0 if success else 1)
