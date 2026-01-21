# Quick Start Guide - EXR to IES Converter

## Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- npm (comes with Node.js)

## Installation Steps

### Step 1: Set Up Backend

1. Open a terminal and navigate to the backend directory:
```bash
cd backend
```

2. Create and activate a Python virtual environment:

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Start the Flask backend server:
```bash
python app.py
```

The backend will start on `http://localhost:5000`

**Leave this terminal running!**

### Step 2: Set Up Frontend

1. Open a **new terminal** and navigate to the frontend directory:
```bash
cd frontend
```

2. Install Node.js dependencies:
```bash
npm install
```

3. Start the Vite development server:
```bash
npm run dev
```

The frontend will start on `http://localhost:5173`

**Leave this terminal running!**

### Step 3: Use the Application

1. Open your web browser and go to: `http://localhost:5173`

2. You should see the EXR to IES Converter interface

3. Try converting the test file:
   - Drag and drop `testIES.exr` onto the upload zone
   - OR click to browse and select `testIES.exr`
   - Wait for the conversion to complete
   - Click "Download IES File" to get your converted file

## Troubleshooting

### Backend won't start

**Error: Port 5000 is already in use**
- Solution: Stop any other application using port 5000, or edit `backend/app.py` to change the port

**Error: Module not found**
- Solution: Make sure you activated the virtual environment and ran `pip install -r requirements.txt`

**Error: OpenEXR installation failed**
- Solution: Try installing with `pip install --upgrade pip` first, then retry

### Frontend won't start

**Error: Port 5173 is already in use**
- Solution: Edit `frontend/vite.config.js` to change the port

**Error: npm command not found**
- Solution: Install Node.js from https://nodejs.org/

**Error: Cannot connect to backend**
- Solution: Make sure the backend is running on port 5000

### Conversion fails

**Error: File too large**
- Solution: The maximum file size is 100MB. Try a smaller EXR file

**Error: Invalid file format**
- Solution: Only OpenEXR (.exr) files are supported

## Testing

To test the backend conversion pipeline directly:

```bash
cd backend
venv/Scripts/activate  # On Windows
# source venv/bin/activate  # On macOS/Linux
python test_conversion.py
```

This will convert `testIES.exr` and create `backend/test_output.ies`

## Project Structure

```
IESTEST/
├── backend/              # Python Flask API
│   ├── app.py           # Main Flask application
│   ├── test_conversion.py  # Test script
│   ├── converters/      # Conversion modules
│   └── utils/           # Utility modules
├── frontend/            # React application
│   ├── src/
│   │   ├── App.jsx     # Main component
│   │   ├── components/ # UI components
│   │   └── services/   # API client
│   └── package.json
└── testIES.exr         # Sample test file
```

## What the App Does

1. **Upload**: You upload an EXR file (equirectangular light map)
2. **Read**: The backend reads the EXR pixel data using OpenEXR
3. **Convert**: Converts RGB to grayscale using luminance formula
4. **Sample**: Samples brightness at spherical angles (5° increments)
5. **Generate**: Creates an IESNA LM-63-2002 format IES file
6. **Download**: You download the generated IES file

## Next Steps

- Use the generated IES files in 3D software like Blender, 3ds Max, V-Ray, etc.
- Adjust conversion parameters in `backend/config.py` if needed
- Test with your own EXR light maps

## Need Help?

Check the main `README.md` file for more detailed information.
