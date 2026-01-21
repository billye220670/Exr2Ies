"""
EXR Reader Module
Reads OpenEXR files and extracts pixel data using OpenEXR
"""

import numpy as np
import OpenEXR
import Imath


class EXRReadError(Exception):
    """Custom exception for EXR reading errors"""
    pass


def read_exr(filepath):
    """
    Read an OpenEXR file and return pixel data as numpy array

    Args:
        filepath (str): Path to the EXR file

    Returns:
        tuple: (pixel_data, width, height, channels)
            - pixel_data: numpy array of shape (height, width, channels) or (height, width)
            - width: image width in pixels
            - height: image height in pixels
            - channels: number of color channels

    Raises:
        EXRReadError: If the file cannot be read or is invalid
    """
    try:
        # Open the EXR file
        exr_file = OpenEXR.InputFile(filepath)

        # Get the header
        header = exr_file.header()

        # Get image dimensions
        dw = header['dataWindow']
        width = dw.max.x - dw.min.x + 1
        height = dw.max.y - dw.min.y + 1

        # Get available channels
        channels_dict = header['channels']
        available_channels = list(channels_dict.keys())

        # Determine pixel type (FLOAT by default)
        FLOAT = Imath.PixelType(Imath.PixelType.FLOAT)

        # Try to read RGB or RGBA channels
        if 'R' in available_channels and 'G' in available_channels and 'B' in available_channels:
            # RGB or RGBA image
            r_str = exr_file.channel('R', FLOAT)
            g_str = exr_file.channel('G', FLOAT)
            b_str = exr_file.channel('B', FLOAT)

            r = np.frombuffer(r_str, dtype=np.float32).reshape((height, width))
            g = np.frombuffer(g_str, dtype=np.float32).reshape((height, width))
            b = np.frombuffer(b_str, dtype=np.float32).reshape((height, width))

            if 'A' in available_channels:
                # RGBA
                a_str = exr_file.channel('A', FLOAT)
                a = np.frombuffer(a_str, dtype=np.float32).reshape((height, width))
                pixel_data = np.stack([r, g, b, a], axis=-1)
                channels = 4
            else:
                # RGB
                pixel_data = np.stack([r, g, b], axis=-1)
                channels = 3

        elif 'Y' in available_channels:
            # Grayscale (luminance)
            y_str = exr_file.channel('Y', FLOAT)
            pixel_data = np.frombuffer(y_str, dtype=np.float32).reshape((height, width))
            channels = 1

        else:
            # Use first available channel as grayscale
            channel_name = available_channels[0]
            channel_str = exr_file.channel(channel_name, FLOAT)
            pixel_data = np.frombuffer(channel_str, dtype=np.float32).reshape((height, width))
            channels = 1

        return pixel_data, width, height, channels

    except FileNotFoundError:
        raise EXRReadError(f"File not found: {filepath}")
    except Exception as e:
        raise EXRReadError(f"Failed to read EXR file: {str(e)}")


def get_exr_info(filepath):
    """
    Get basic information about an EXR file without loading all pixel data

    Args:
        filepath (str): Path to the EXR file

    Returns:
        dict: Information about the EXR file (width, height, channels)
    """
    try:
        exr_file = OpenEXR.InputFile(filepath)
        header = exr_file.header()

        # Get image dimensions
        dw = header['dataWindow']
        width = dw.max.x - dw.min.x + 1
        height = dw.max.y - dw.min.y + 1

        # Get available channels
        channels_dict = header['channels']
        available_channels = list(channels_dict.keys())

        # Determine number of channels
        if 'R' in available_channels and 'G' in available_channels and 'B' in available_channels:
            if 'A' in available_channels:
                channels = 4
            else:
                channels = 3
        else:
            channels = 1

        return {
            'width': width,
            'height': height,
            'channels': channels,
            'available_channels': available_channels
        }
    except Exception as e:
        raise EXRReadError(f"Failed to get EXR info: {str(e)}")
