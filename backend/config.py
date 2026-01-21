import os

class Config:
    """Configuration settings for the EXR to IES converter"""

    # File upload settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
    ALLOWED_EXTENSIONS = {'.exr'}

    # Conversion settings
    VERTICAL_RESOLUTION = 37  # 5-degree increments from 0 to 180
    HORIZONTAL_RESOLUTION = 73  # 5-degree increments from 0 to 360
    MAX_CANDELA = 1000  # Maximum candela value for normalization

    # IES format settings
    IES_VERSION = "IESNA:LM-63-2002"
    MANUFACTURER = "EXR to IES Converter"
    TEST_LABEL = "Converted from EXR"

    # Ensure upload folder exists
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
