"""
File Handler Module
Utilities for file upload, validation, and cleanup
"""

import os
import uuid
from werkzeug.utils import secure_filename


class FileValidationError(Exception):
    """Custom exception for file validation errors"""
    pass


def validate_exr_file(file, max_size=100 * 1024 * 1024):
    """
    Validate an uploaded EXR file

    Args:
        file: FileStorage object from Flask request
        max_size: Maximum file size in bytes (default: 100MB)

    Returns:
        bool: True if valid

    Raises:
        FileValidationError: If file is invalid
    """
    # Check if file exists
    if not file:
        raise FileValidationError("No file provided")

    # Check if filename exists
    if file.filename == '':
        raise FileValidationError("No file selected")

    # Check file extension
    filename = file.filename.lower()
    if not filename.endswith('.exr'):
        raise FileValidationError("File must be an EXR file (.exr extension)")

    # Check file size (seek to end, get position, seek back to start)
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    if file_size > max_size:
        max_mb = max_size / (1024 * 1024)
        raise FileValidationError(f"File size exceeds {max_mb}MB limit")

    if file_size == 0:
        raise FileValidationError("File is empty")

    return True


def handle_upload(file, upload_folder):
    """
    Handle file upload and save to temporary directory

    Args:
        file: FileStorage object from Flask request
        upload_folder: Directory to save uploaded files

    Returns:
        dict: Information about the uploaded file
            - job_id: unique identifier for this upload
            - input_path: path to saved EXR file
            - output_path: path where IES file will be saved
            - filename: original filename

    Raises:
        FileValidationError: If file validation fails
    """
    # Validate the file
    validate_exr_file(file)

    # Generate unique job ID
    job_id = str(uuid.uuid4())

    # Create secure filename
    original_filename = secure_filename(file.filename)
    base_name = os.path.splitext(original_filename)[0]

    # Define paths
    input_filename = f"{job_id}.exr"
    output_filename = f"{job_id}.ies"

    input_path = os.path.join(upload_folder, input_filename)
    output_path = os.path.join(upload_folder, output_filename)

    # Save the uploaded file
    file.save(input_path)

    return {
        'job_id': job_id,
        'input_path': input_path,
        'output_path': output_path,
        'original_filename': original_filename,
        'output_filename': f"{base_name}.ies"
    }


def cleanup_files(job_id, upload_folder):
    """
    Remove temporary files associated with a job

    Args:
        job_id: unique job identifier
        upload_folder: directory containing the files

    Returns:
        dict: Cleanup results with 'success' boolean and 'removed' list
    """
    removed = []
    errors = []

    # Define file patterns to clean up
    files_to_remove = [
        os.path.join(upload_folder, f"{job_id}.exr"),
        os.path.join(upload_folder, f"{job_id}.ies")
    ]

    for filepath in files_to_remove:
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                removed.append(filepath)
        except Exception as e:
            errors.append(f"Failed to remove {filepath}: {str(e)}")

    return {
        'success': len(errors) == 0,
        'removed': removed,
        'errors': errors
    }


def get_file_info(filepath):
    """
    Get information about a file

    Args:
        filepath: path to the file

    Returns:
        dict: File information (exists, size, extension)
    """
    exists = os.path.exists(filepath)

    if exists:
        size = os.path.getsize(filepath)
        extension = os.path.splitext(filepath)[1]
    else:
        size = 0
        extension = None

    return {
        'exists': exists,
        'size': size,
        'extension': extension,
        'path': filepath
    }
