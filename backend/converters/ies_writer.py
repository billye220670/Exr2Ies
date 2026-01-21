"""
IES Writer Module
Generates IESNA LM-63-2002 format photometric data files
"""

import numpy as np
from datetime import datetime


def generate_ies_file(photometric_data, output_path, manufacturer="EXR to IES Converter", test_label="Converted from EXR"):
    """
    Generate an IES format file from photometric data optimized for Unreal Engine

    Args:
        photometric_data (dict): Dictionary containing:
            - vertical_angles: list of vertical angles in degrees
            - horizontal_angles: list of horizontal angles in degrees
            - candela_values: 2D numpy array of candela values
            - num_vertical: number of vertical angles
            - num_horizontal: number of horizontal angles
        output_path (str): Path where the IES file will be saved
        manufacturer (str): Manufacturer name for IES header
        test_label (str): Test label for IES header

    Returns:
        str: Path to the generated IES file
    """
    vertical_angles = photometric_data['vertical_angles']
    horizontal_angles = photometric_data['horizontal_angles']
    candela_values = photometric_data['candela_values']
    num_vertical = photometric_data['num_vertical']
    num_horizontal = photometric_data['num_horizontal']

    # Calculate total lumens using proper spherical integration
    # For each zone, calculate the solid angle and multiply by candela
    total_lumens = 0.0

    for i in range(num_vertical - 1):
        for j in range(num_horizontal - 1):
            # Get angles in radians
            v1 = np.radians(vertical_angles[i])
            v2 = np.radians(vertical_angles[i + 1])
            h1 = np.radians(horizontal_angles[j])
            h2 = np.radians(horizontal_angles[j + 1])

            # Calculate solid angle for this zone
            solid_angle = (h2 - h1) * (np.cos(v1) - np.cos(v2))

            # Average candela for this zone
            avg_candela = (candela_values[i, j] + candela_values[i+1, j] +
                          candela_values[i, j+1] + candela_values[i+1, j+1]) / 4.0

            # Add contribution to total lumens
            total_lumens += avg_candela * solid_angle

    # Ensure minimum lumens value for Unreal Engine
    if total_lumens < 100:
        total_lumens = 1000

    lumens_per_lamp = int(total_lumens)

    # Write IES file with Windows line endings (CRLF) for better compatibility
    with open(output_path, 'w', newline='\r\n') as f:
        # Write IESNA header - use LM-63-1995 for maximum compatibility
        f.write("IESNA:LM-63-1995\n")

        # Write keywords (required for Unreal Engine)
        f.write(f"[TEST] {test_label}\n")
        f.write(f"[MANUFAC] {manufacturer}\n")
        f.write(f"[DATE] {datetime.now().strftime('%Y-%m-%d')}\n")
        f.write(f"[LUMCAT] EXR_LIGHT\n")
        f.write(f"[LUMINAIRE] EXR_BASED_LIGHT\n")

        # Write TILT line (required - no tilt data)
        f.write("TILT=NONE\n")

        # Write lamp and photometric data header line
        # Format: <num_lamps> <lumens_per_lamp> <multiplier> <num_vertical> <num_horizontal> <photometric_type> <units_type> <width> <length> <height>
        num_lamps = 1
        multiplier = 1.0
        photometric_type = 1  # Type C photometry (required for Unreal)
        units_type = 2  # 2 = meters (Unreal Engine default)
        width = 0.0
        length = 0.0
        height = 0.0

        f.write(f"{num_lamps} {lumens_per_lamp} {multiplier:.1f} {num_vertical} {num_horizontal} {photometric_type} {units_type} {width:.1f} {length:.1f} {height:.1f}\n")

        # Write ballast factor, ballast-lamp photometric factor, and input watts
        ballast_factor = 1.0
        ballast_lamp_factor = 1.0
        input_watts = 100.0

        f.write(f"{ballast_factor:.2f} {ballast_lamp_factor:.2f} {input_watts:.1f}\n")

        # Write vertical angles (one per line)
        for angle in vertical_angles:
            f.write(f"{angle:.1f}\n")

        # Write horizontal angles (one per line)
        for angle in horizontal_angles:
            f.write(f"{angle:.1f}\n")

        # Write candela values
        # IMPORTANT: For each horizontal angle, write all vertical angle values
        # Unreal Engine expects candela values in this specific order
        for j in range(num_horizontal):
            for i in range(num_vertical):
                candela = candela_values[i, j]
                # Ensure non-negative values
                candela = max(0.0, candela)
                f.write(f"{candela:.1f}\n")

    return output_path


def validate_ies_file(filepath):
    """
    Perform basic validation on an IES file

    Args:
        filepath (str): Path to the IES file

    Returns:
        dict: Validation results with 'valid' boolean and 'errors' list
    """
    errors = []

    try:
        with open(filepath, 'r') as f:
            lines = f.readlines()

        # Check if file starts with IESNA header
        if not lines[0].strip().startswith("IESNA"):
            errors.append("File does not start with IESNA header")

        # Check for TILT line
        tilt_found = False
        for line in lines:
            if line.strip().startswith("TILT="):
                tilt_found = True
                break

        if not tilt_found:
            errors.append("TILT line not found")

        # Basic structure validation
        if len(lines) < 10:
            errors.append("File appears to be too short to be valid")

    except Exception as e:
        errors.append(f"Error reading file: {str(e)}")

    return {
        'valid': len(errors) == 0,
        'errors': errors
    }
