ALLOWED_EXTENSIONS = {'csv'}
from flask import current_app
import os

# checks if the file is of an allowed extension type
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Cleans up the temporary file from the uploads folder
def cleanup_temp_file(filename):
    if not filename:
        return
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except OSError as e:
        print(f"Error deleting file {filepath}: {e}")

# This function is responsible for sanitizing and uploading the data from the csv into the database. 
# Calls on other functions to sanitize and getting the proper formatting
def parse_csv_and_insert(filename):
    return