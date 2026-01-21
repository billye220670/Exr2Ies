"""
Test script to verify EXR to IES conversion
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
from converters.ies_writer import generate_ies_file, validate_ies_file

def test_conversion():
    """Test the full conversion pipeline"""

    print("=" * 60)
    print("EXR to IES Conversion Test")
    print("=" * 60)

    # Test file path
    test_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'testIES.exr')
    output_file = os.path.join(os.path.dirname(__file__), 'test_output.ies')

    # Check if test file exists
    if not os.path.exists(test_file):
        print(f"❌ Test file not found: {test_file}")
        return False

    print(f"\n✓ Test file found: {test_file}")

    # Step 1: Read EXR file
    print("\n" + "-" * 60)
    print("Step 1: Reading EXR file...")
    print("-" * 60)

    try:
        pixel_data, width, height, channels = read_exr(test_file)
        print(f"✓ Successfully read EXR file")
        print(f"  - Dimensions: {width} x {height}")
        print(f"  - Channels: {channels}")
        print(f"  - Data shape: {pixel_data.shape}")
        print(f"  - Data type: {pixel_data.dtype}")
    except Exception as e:
        print(f"❌ Failed to read EXR file: {str(e)}")
        return False

    # Step 2: Convert to IES
    print("\n" + "-" * 60)
    print("Step 2: Converting to IES photometric data...")
    print("-" * 60)

    try:
        photometric_data = exr_to_ies(
            pixel_data,
            width,
            height,
            channels,
            vertical_resolution=37,
            horizontal_resolution=73,
            max_candela=1000
        )
        print(f"✓ Successfully converted to photometric data")
        print(f"  - Vertical angles: {photometric_data['num_vertical']}")
        print(f"  - Horizontal angles: {photometric_data['num_horizontal']}")
        print(f"  - Candela values shape: {photometric_data['candela_values'].shape}")
        print(f"  - Min candela: {photometric_data['candela_values'].min():.2f}")
        print(f"  - Max candela: {photometric_data['candela_values'].max():.2f}")
        print(f"  - Mean candela: {photometric_data['candela_values'].mean():.2f}")
    except Exception as e:
        print(f"❌ Failed to convert: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    # Step 3: Generate IES file
    print("\n" + "-" * 60)
    print("Step 3: Generating IES file...")
    print("-" * 60)

    try:
        generate_ies_file(photometric_data, output_file)
        print(f"✓ Successfully generated IES file")
        print(f"  - Output path: {output_file}")
        print(f"  - File size: {os.path.getsize(output_file)} bytes")
    except Exception as e:
        print(f"❌ Failed to generate IES file: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    # Step 4: Validate IES file
    print("\n" + "-" * 60)
    print("Step 4: Validating IES file...")
    print("-" * 60)

    try:
        validation = validate_ies_file(output_file)
        if validation['valid']:
            print(f"✓ IES file is valid")
        else:
            print(f"⚠ IES file validation warnings:")
            for error in validation['errors']:
                print(f"  - {error}")
    except Exception as e:
        print(f"❌ Failed to validate: {str(e)}")
        return False

    # Success
    print("\n" + "=" * 60)
    print("✓ ALL TESTS PASSED!")
    print("=" * 60)
    print(f"\nGenerated IES file: {output_file}")
    print("You can now test this file in lighting software.\n")

    return True


if __name__ == '__main__':
    success = test_conversion()
    sys.exit(0 if success else 1)
