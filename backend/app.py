"""
Flask API Application
Main server for EXR to IES conversion service
"""

from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import os
import traceback

from config import Config
from converters.exr_reader import read_exr, EXRReadError
from converters.converter import exr_to_ies
from converters.ies_writer import generate_ies_file
from utils.file_handler import handle_upload, cleanup_files, FileValidationError

app = Flask(__name__)
app.config.from_object(Config)

# Enable CORS for all routes
CORS(app)


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'EXR to IES Converter',
        'version': '1.0.0'
    })


@app.route('/api/upload', methods=['POST'])
def upload_and_convert():
    """
    Handle file upload and conversion

    Accepts: multipart/form-data with 'file' field containing .exr file
    Returns: JSON with download URL or error message
    """
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']

        # Handle upload and validation
        try:
            upload_info = handle_upload(file, app.config['UPLOAD_FOLDER'])
        except FileValidationError as e:
            return jsonify({'error': str(e)}), 400

        job_id = upload_info['job_id']
        input_path = upload_info['input_path']
        output_path = upload_info['output_path']
        output_filename = upload_info['output_filename']

        # Read EXR file
        try:
            pixel_data, width, height, channels = read_exr(input_path)
        except EXRReadError as e:
            cleanup_files(job_id, app.config['UPLOAD_FOLDER'])
            return jsonify({'error': f'Failed to read EXR file: {str(e)}'}), 400

        # Convert to IES photometric data
        try:
            photometric_data = exr_to_ies(
                pixel_data,
                width,
                height,
                channels,
                vertical_resolution=app.config['VERTICAL_RESOLUTION'],
                horizontal_resolution=app.config['HORIZONTAL_RESOLUTION'],
                max_candela=app.config['MAX_CANDELA']
            )
        except Exception as e:
            cleanup_files(job_id, app.config['UPLOAD_FOLDER'])
            return jsonify({'error': f'Conversion failed: {str(e)}'}), 500

        # Generate IES file
        try:
            generate_ies_file(
                photometric_data,
                output_path,
                manufacturer=app.config['MANUFACTURER'],
                test_label=app.config['TEST_LABEL']
            )
        except Exception as e:
            cleanup_files(job_id, app.config['UPLOAD_FOLDER'])
            return jsonify({'error': f'Failed to generate IES file: {str(e)}'}), 500

        # Return success response with download info
        return jsonify({
            'success': True,
            'job_id': job_id,
            'output_filename': output_filename,
            'message': 'Conversion completed successfully'
        }), 200

    except Exception as e:
        # Log the full traceback for debugging
        print("Unexpected error during conversion:")
        traceback.print_exc()
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/api/download/<job_id>', methods=['GET'])
def download_ies(job_id):
    """
    Download the generated IES file

    Args:
        job_id: unique job identifier

    Returns: IES file as attachment
    """
    try:
        # Construct file path
        ies_filename = f"{job_id}.ies"
        ies_path = os.path.join(app.config['UPLOAD_FOLDER'], ies_filename)

        # Check if file exists
        if not os.path.exists(ies_path):
            return jsonify({'error': 'File not found'}), 404

        # Get the original filename from query params or use default
        download_filename = request.args.get('filename', 'converted.ies')

        # Send file as attachment
        response = send_file(
            ies_path,
            as_attachment=True,
            download_name=download_filename,
            mimetype='application/octet-stream'
        )

        # Schedule cleanup after download
        # Note: In production, you might want to use a background task or scheduled cleanup
        @response.call_on_close
        def cleanup():
            try:
                cleanup_files(job_id, app.config['UPLOAD_FOLDER'])
            except Exception as e:
                print(f"Cleanup error for job {job_id}: {str(e)}")

        return response

    except Exception as e:
        print("Error during download:")
        traceback.print_exc()
        return jsonify({'error': f'Download failed: {str(e)}'}), 500


@app.route('/api/cleanup/<job_id>', methods=['DELETE'])
def cleanup_job(job_id):
    """
    Manually cleanup files for a job

    Args:
        job_id: unique job identifier

    Returns: JSON with cleanup status
    """
    try:
        result = cleanup_files(job_id, app.config['UPLOAD_FOLDER'])
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Run the Flask development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
