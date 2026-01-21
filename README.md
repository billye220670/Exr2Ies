# EXR to IES Converter

A web application that converts OpenEXR (EXR) image files to IES (Illuminating Engineering Society) photometric data files for use in 3D lighting applications.

## Features

- **Drag & Drop Upload**: Easy file upload with drag-and-drop interface
- **Automatic Conversion**: Converts EXR equirectangular light maps to IES format
- **Browser-Based**: No installation required, works directly in your browser
- **Fast Processing**: Efficient conversion using Python backend
- **IESNA Compliant**: Generates IESNA LM-63-1995 format files
- **Unreal Engine Optimized**: IES files are tested and optimized for Unreal Engine import

## Project Structure

```
IESTEST/
├── backend/              # Python Flask API
│   ├── app.py           # Main Flask application
│   ├── config.py        # Configuration settings
│   ├── requirements.txt # Python dependencies
│   ├── converters/      # Conversion logic
│   │   ├── exr_reader.py
│   │   ├── converter.py
│   │   └── ies_writer.py
│   └── utils/           # Utilities
│       └── file_handler.py
├── frontend/            # Vite + React UI
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   └── services/
│   └── package.json
└── testIES.exr         # Test file
```

## Installation & Setup

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a Python virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
```bash
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

4. Install Python dependencies:
```bash
pip install -r requirements.txt
```

5. Start the Flask server:
```bash
python app.py
```

The backend will start on `http://localhost:5000`

### Frontend Setup

1. Open a new terminal and navigate to the frontend directory:
```bash
cd frontend
```

2. Install Node.js dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will start on `http://localhost:5173`

## Usage

1. Open your browser and navigate to `http://localhost:5173`
2. Drag and drop an EXR file or click to browse
3. Wait for the conversion to complete
4. Click "Download IES File" to get your converted file
5. Use the IES file in your 3D lighting software (Blender, 3ds Max, etc.)

## Technical Details

### Conversion Process

1. **EXR Reading**: Reads OpenEXR file using imageio library
2. **Grayscale Conversion**: Converts RGB to grayscale using luminance formula
   - `Y = 0.2126*R + 0.7152*G + 0.0722*B`
3. **Coordinate Mapping**: Maps equirectangular 2D coordinates to spherical angles
4. **Sampling**: Samples brightness at 5° increments (37 vertical × 73 horizontal)
5. **IES Generation**: Creates IESNA LM-63-2002 compliant file

### Supported Formats

- **Input**: OpenEXR (.exr) files up to 100MB
- **Output**: IES (IESNA LM-63-2002) photometric data files

### API Endpoints

- `POST /api/upload` - Upload and convert EXR file
- `GET /api/download/<job_id>` - Download converted IES file
- `GET /api/health` - Health check

## Testing

### Option 1: Basic format test
```bash
cd backend
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On macOS/Linux
python test_conversion.py
```
Uses `testIES.exr` (uniform brightness - for basic format testing)

### Option 2: Realistic test (Recommended for Unreal Engine)
```bash
cd backend
venv\Scripts\activate  # On Windows

# Generate realistic EXR with light variation
python generate_test_exr.py

# Test conversion
python test_realistic_conversion.py
```
Generates `testIES_realistic.exr` with realistic light distribution.

**Generated IES files are optimized for Unreal Engine import.**

For detailed Unreal Engine import instructions, see `UNREAL_ENGINE_FIX.md`.

## Requirements

### Backend
- Python 3.8+
- Flask 3.0.0
- imageio 2.33.1
- imageio-openexr 0.1.3
- numpy 1.26.3

### Frontend
- Node.js 16+
- React 18.2.0
- Vite 5.0.11
- Axios 1.6.5

## Troubleshooting

### Backend Issues

**OpenImageIO installation fails on Windows:**
- The project uses `imageio` + `imageio-openexr` as a fallback, which works on all platforms

**Port 5000 already in use:**
- Change the port in `backend/app.py` (last line)

### Frontend Issues

**Port 5173 already in use:**
- Change the port in `frontend/vite.config.js`

**Cannot connect to backend:**
- Ensure the backend server is running on port 5000
- Check the proxy configuration in `vite.config.js`

## License

MIT License

## Author

EXR to IES Converter - Built with Flask and React
