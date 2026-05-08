# Microscope Specimen Calculator

**Simple, all-in-one application to calculate real specimen sizes from microscope measurements**

## Quick Start

### 1. Install Dependencies
```
pip install -r requirements.txt
```

### 2. Run the App
```
python app.py
```

### 3. Open in Browser
```
http://localhost:5000
```

## Features
✅ **Calculate** - Real specimen size from microscope measurements  
✅ **Upload Images** - Upload specimen photos  
✅ **Database** - Save all calculations  
✅ **History** - View and manage calculations  
✅ **Multiple Users** - Track calculations by username  

## How to Use

### Calculate
1. Enter your username
2. Upload specimen image (optional)
3. Enter measured size in mm
4. Select microscope type
5. Select output unit
6. Click Calculate
7. View results and saved to database!

### View History
- Click "History" tab
- View your calculations or all calculations
- Delete individual or all records

### Microscope Types & Magnifications
- Light Microscope: 10x, 40x, 100x
- Electron Microscope: 1000x, 10000x, 5000x
- Confocal Microscope: 63x, 100x
- Scanning Electron Microscope: 5000x

### Units
nm, µm, mm, cm, m

## Formula
```
Real Size = Measured Size ÷ Magnification Factor
```

## Database
- **File**: `calculations.db`
- **Auto-created** on first run
- **Stores**: Username, measured size, microscope type, results, timestamp, image filename

## Project Structure
```
microscope_calc/
├── app.py              # Flask application
├── requirements.txt    # Python packages
├── templates/
│   └── index.html      # Web interface
├── static/
│   ├── style.css       # Styling
│   └── script.js       # JavaScript
├── uploads/            # Uploaded images
└── calculations.db     # Database (auto-created)
```

## Notes
- All data is saved to SQLite database
- Images stored in `uploads/` folder
- Works on Windows, Mac, Linux
- Fully responsive design
