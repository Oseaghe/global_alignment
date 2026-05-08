"""
Microscope Magnification Calculator - All-in-One Application
Simple, complete solution with GUI, database, and image upload
"""

from flask import Flask, render_template, request, jsonify
from pathlib import Path
import sqlite3
from datetime import datetime
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = Path(__file__).parent / 'uploads'
app.config['UPLOAD_FOLDER'].mkdir(exist_ok=True)
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'bmp', 'gif'}

# Microscope data
MICROSCOPE_TYPES = {
    "Light Microscope (10x)": 10,
    "Light Microscope (40x)": 40,
    "Light Microscope (100x)": 100,
    "Electron Microscope (1000x)": 1000,
    "Electron Microscope (10000x)": 10000,
    "Confocal Microscope (63x)": 63,
    "Confocal Microscope (100x)": 100,
    "Scanning Electron Microscope (5000x)": 5000,
}

UNIT_CONVERSIONS = {
    "nm": 1e6,
    "µm": 1e3,
    "mm": 1,
    "cm": 0.1,
    "m": 1e-3,
}

# Database initialization
def init_db():
    conn = sqlite3.connect('calculations.db')
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            measured_size REAL NOT NULL,
            microscope_type TEXT NOT NULL,
            magnification INTEGER NOT NULL,
            real_size REAL NOT NULL,
            output_unit TEXT NOT NULL,
            image_filename TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# Routes
@app.route('/')
def index():
    return render_template('index.html', 
                         microscope_types=list(MICROSCOPE_TYPES.keys()),
                         microscope_types_dict=MICROSCOPE_TYPES,
                         units=list(UNIT_CONVERSIONS.keys()))

@app.route('/api/calculate', methods=['POST'])
def calculate():
    try:
        username = request.form.get('username', '').strip()
        measured_size_str = request.form.get('measured_size', '').strip()
        microscope_type = request.form.get('microscope_type', '').strip()
        output_unit = request.form.get('output_unit', '').strip()
        
        if not username:
            return jsonify({'error': 'Username required'}), 400
        if not measured_size_str:
            return jsonify({'error': 'Measured size required'}), 400
        if not microscope_type:
            return jsonify({'error': 'Microscope type required'}), 400
        if not output_unit:
            return jsonify({'error': 'Output unit required'}), 400
        
        try:
            measured_size = float(measured_size_str)
            if measured_size <= 0:
                return jsonify({'error': 'Size must be positive'}), 400
        except ValueError:
            return jsonify({'error': 'Invalid size format'}), 400
        
        # Handle image
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                unique_filename = f"{username}_{datetime.now().timestamp()}_{filename}"
                file.save(app.config['UPLOAD_FOLDER'] / unique_filename)
                image_filename = unique_filename
        
        # Calculate
        magnification = MICROSCOPE_TYPES[microscope_type]
        real_size_mm = measured_size / magnification
        conversion_factor = UNIT_CONVERSIONS[output_unit]
        real_size = real_size_mm / conversion_factor
        
        # Save to database
        conn = sqlite3.connect('calculations.db')
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO calculations (username, measured_size, microscope_type, magnification, real_size, output_unit, image_filename)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (username, measured_size, microscope_type, magnification, real_size, output_unit, image_filename))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'real_size': real_size,
            'unit': output_unit,
            'measured_size': measured_size,
            'magnification': magnification,
            'real_size_mm': real_size_mm
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    try:
        username = request.args.get('username', '').strip()
        view_type = request.args.get('type', 'user')
        
        conn = sqlite3.connect('calculations.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if view_type == 'user':
            if not username:
                return jsonify({'error': 'Username required'}), 400
            cursor.execute("SELECT * FROM calculations WHERE username = ? ORDER BY timestamp DESC", (username,))
        else:
            cursor.execute("SELECT * FROM calculations ORDER BY timestamp DESC")
        
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({'calculations': results})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/delete', methods=['POST'])
def delete_calc():
    try:
        data = request.get_json()
        calc_id = data.get('id')
        
        conn = sqlite3.connect('calculations.db')
        cursor = conn.cursor()
        cursor.execute("DELETE FROM calculations WHERE id = ?", (calc_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/clear-all', methods=['POST'])
def clear_all():
    try:
        conn = sqlite3.connect('calculations.db')
        cursor = conn.cursor()
        cursor.execute("DELETE FROM calculations")
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
