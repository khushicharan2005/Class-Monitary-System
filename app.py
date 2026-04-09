import os
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import requests
import datetime

app = Flask(__name__)

# Path to the PHP frontend uploads directory
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../frontend/uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Update this URL based on how XAMPP is serving the frontend
PHP_API_URL = 'http://localhost/pyProject/class_monitor/frontend/api/record_violation.php'

@app.route('/api/violation', methods=['POST'])
def record_violation():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    reg_no = request.form.get('reg_no')
    v_type = request.form.get('type') # e.g., 'mobile_phone'
    
    if not reg_no or not v_type:
         return jsonify({'error': 'Missing reg_no or type'}), 400

    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file:
        filename = secure_filename(f"{reg_no}_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.jpg")
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Determine the relative path for the frontend to serve the image
        relative_image_path = f"uploads/{filename}"

        # Forward data to the PHP Backend
        payload = {
            "student_reg_no": reg_no,
            "image_path": relative_image_path,
            "type": v_type
        }
        
        try:
            # We assume the PHP server is running on localhost
            response = requests.post(PHP_API_URL, json=payload)
            if response.status_code == 201:
                return jsonify({'message': 'Violation recorded successfully', 'file': relative_image_path}), 201
            else:
                return jsonify({'error': 'Failed to forward to PHP', 'details': response.text}), 500
        except Exception as e:
            return jsonify({'error': 'PHP API unreachable', 'details': str(e)}), 503

if __name__ == '__main__':
    # Run the Flask app on port 5000
    app.run(host='0.0.0.0', port=5000, debug=True)
