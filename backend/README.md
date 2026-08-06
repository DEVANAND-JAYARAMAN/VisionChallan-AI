# VisionChallan AI Backend

Backend API for VisionChallan AI - Traffic Violation Detection System

## Tech Stack

- Python 3.9+
- FastAPI
- Uvicorn
- YOLOv8 ( Ultralytics )
- PyTorch
- OpenCV

## Features

- RESTful API endpoints for image detection
- Helmet detection using YOLOv8
- Real-time inference processing
- API response formatting
- Health check endpoint

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Virtual environment support

## Setting Up the Environment

### Option 1: Using Virtual Environment (Recommended)

1. **Create a virtual environment:**
   ```bash
   # On Windows
   python -m venv .venv
   
   # On macOS/Linux
   python3 -m venv .venv
   ```

2. **Activate the virtual environment:**
   ```bash
   # On Windows
   .venv\Scripts\activate
   
   # On macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Option 2: Using Conda (Alternative)

1. **Create a conda environment:**
   ```bash
   conda create -n visionchallan python=3.9
   conda activate visionchallan
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Backend Server

### Development Mode

1. Activate your virtual environment (if using one):
   ```bash
   # On Windows
   .venv\Scripts\activate
   
   # On macOS/Linux
   source .venv/bin/activate
   ```

2. Start the development server:
   ```bash
   uvicorn main:app --reload
   ```

   The server will be available at `http://127.0.0.1:8000`

### Production Mode

1. Activate your virtual environment:
   ```bash
   # On Windows
   .venv\Scripts\activate
   
   # On macOS/Linux
   source .venv/bin/activate
   ```

2. Start the production server:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

## API Endpoints

- `GET /` - Root endpoint
- `GET /api/v1/health` - Health check
- `POST /api/v1/detect` - Image detection endpoint

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── routes/
│   │       └── detection.py
│   ├── core/
│   │   └── config.py
│   ├── models/
│   │   └── helmet_detector.py
│   ├── schemas/
│   │   └── detection.py
│   ├── services/
│   │   └── inference.py
│   └── utils/
│       └── image.py
├── uploads/
├── requirements.txt
└── main.py
```

## Requirements

The backend requires the following packages:
- fastapi
- uvicorn
- ultralytics
- pydantic
- pillow
- opencv-python
- numpy

## Troubleshooting

### Common Issues

1. **Virtual Environment Activation Issues (Windows)**:
   If you get "The module '.venv' could not be loaded" error, try:
   ```bash
   # Instead of .venv\Scripts\activate, use:
   .venv\Scripts\Activate.ps1
   ```

2. **Permission Issues**:
   If you encounter permission errors, try running PowerShell as Administrator.

3. **Missing Dependencies**:
   If you see import errors, make sure all dependencies are installed:
   ```bash
   pip install -r requirements.txt
   ```

4. **Port Already in Use**:
   If port 8000 is busy, change the port:
   ```bash
   uvicorn main:app --reload --port 8001
   ```

## Testing the API

You can test the API using curl or any HTTP client:

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Image detection (replace with actual image path)
curl -X POST "http://localhost:8000/api/v1/detect" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "image=@/path/to/image.jpg"
```

## Environment Variables

The backend uses the following environment variables (defined in `app/core/config.py`):

- `MODEL_PATH`: Path to the YOLOv8 model file
- `UPLOAD_DIR`: Directory for uploaded images
- `DEBUG`: Debug mode flag

## Deployment

To deploy this application in production:

1. Set up a production WSGI server (like Gunicorn or Uvicorn with nginx)
2. Configure environment variables
3. Set up proper logging
4. Secure the API with authentication if needed

## License

This project is licensed under the MIT License.