from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
import numpy as np
import tensorflow as tf
from keras.preprocessing import image
from keras.models import load_model
from PIL import Image
import io

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'jfif'}
MODEL_PATHS = {
    'parts': 'models/ResNet50_BodyParts.h5',
    'elbow': 'models/ResNet50_Elbow_frac.h5',
    'hand': 'models/ResNet50_Hand_frac.h5',
    'shoulder': 'models/ResNet50_Shoulder_frac.h5'
}

# Create upload folders if they don't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Load the models
print("Loading bone fracture detection models...")
models = {}
try:
    for model_name, model_path in MODEL_PATHS.items():
        print(f"Loading {model_name} model from {model_path}...")
        models[model_name] = load_model(model_path)
        print(f"✓ {model_name.capitalize()} model loaded successfully!")
    print("All models loaded successfully!")
except Exception as e:
    print(f"ERROR loading models: {e}")

# Categories for classification
CATEGORIES_PARTS = ["Elbow", "Hand", "Shoulder"]
CATEGORIES_FRACTURE = ['fractured', 'normal']

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def predict_body_part(img_array):
    """Predict the body part type (Elbow, Hand, or Shoulder)"""
    prediction = np.argmax(models['parts'].predict(img_array, verbose=0), axis=1)
    return CATEGORIES_PARTS[prediction.item()]

def predict_fracture(img_array, body_part):
    """Predict if the bone is fractured or normal"""
    model_name = body_part.lower()
    if model_name not in models:
        raise ValueError(f"Unknown body part: {body_part}")
    
    prediction = np.argmax(models[model_name].predict(img_array, verbose=0), axis=1)
    return CATEGORIES_FRACTURE[prediction.item()]

def preprocess_image_for_model(img):
    """Preprocess image for model prediction"""
    # Resize to 224x224 (model input size)
    img = img.resize((224, 224))
    
    # Convert to RGB if necessary
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Convert to array and normalize
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array

@app.route('/')
def home():
    return jsonify({
        'message': 'Bone Fracture Detection API',
        'status': 'running',
        'endpoints': {
            '/predict/bone-fracture': 'POST - Upload X-ray image for bone fracture detection',
            '/health/bone-fracture': 'GET - Check model health'
        }
    })

@app.route('/predict/bone-fracture', methods=['POST'])
def predict_bone_fracture():
    try:
        # Check if models are loaded
        if not models or len(models) != 4:
            return jsonify({
                'success': False,
                'error': 'Models not loaded properly'
            }), 500

        # Check if image file is present
        if 'image' not in request.files:
            print("Error: No image file in request")
            return jsonify({
                'success': False,
                'error': 'No image file provided'
            }), 400
        
        file = request.files['image']
        
        # Check if file is selected
        if file.filename == '':
            print("Error: Empty filename")
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Check if file type is allowed
        if not allowed_file(file.filename):
            print(f"Error: Invalid file type - {file.filename}")
            return jsonify({
                'success': False,
                'error': f'Invalid file type. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        print(f"Processing bone fracture X-ray: {file.filename}")
        
        # Read and preprocess image
        img_bytes = file.read()
        
        if not img_bytes:
            print("Error: Empty file")
            return jsonify({
                'success': False,
                'error': 'Empty file uploaded'
            }), 400
            
        img = Image.open(io.BytesIO(img_bytes))
        print(f"Image loaded: {img.size}, mode: {img.mode}")
        
        # Preprocess image
        img_array = preprocess_image_for_model(img)
        print(f"Image preprocessed: {img_array.shape}")
        
        # Step 1: Predict body part
        body_part = predict_body_part(img_array)
        print(f"Body part detected: {body_part}")
        
        # Step 2: Predict fracture status
        fracture_status = predict_fracture(img_array, body_part)
        print(f"Fracture status: {fracture_status}")
        
        # Calculate confidence based on model predictions
        # Get probability distributions
        body_part_probs = models['parts'].predict(img_array, verbose=0)[0]
        fracture_probs = models[body_part.lower()].predict(img_array, verbose=0)[0]
        
        # Get confidence for predicted classes
        body_part_confidence = float(np.max(body_part_probs)) * 100
        fracture_confidence = float(np.max(fracture_probs)) * 100
        
        # Overall confidence is the average of both predictions
        overall_confidence = (body_part_confidence + fracture_confidence) / 2
        
        # Prepare detailed probabilities
        body_part_probabilities = {
            part: round(float(prob) * 100, 2) 
            for part, prob in zip(CATEGORIES_PARTS, body_part_probs)
        }
        
        fracture_probabilities = {
            status: round(float(prob) * 100, 2) 
            for status, prob in zip(CATEGORIES_FRACTURE, fracture_probs)
        }
        
        print(f"Predicted: {body_part} - {fracture_status} ({overall_confidence:.2f}%)")
        
        # Prepare response
        response = {
            'success': True,
            'body_part': body_part,
            'body_part_confidence': round(body_part_confidence, 2),
            'fracture_status': fracture_status,
            'fracture_confidence': round(fracture_confidence, 2),
            'overall_confidence': round(overall_confidence, 2),
            'body_part_probabilities': body_part_probabilities,
            'fracture_probabilities': fracture_probabilities,
            'diagnosis': f"{body_part} - {fracture_status.capitalize()}"
        }
        
        print(f"Response sent successfully\n")
        return jsonify(response)
    
    except ValueError as e:
        error_msg = f"Invalid image format: {str(e)}"
        print(f"Error: {error_msg}")
        return jsonify({
            'success': False,
            'error': 'Invalid image format',
            'details': str(e)
        }), 400
    
    except Exception as e:
        error_msg = f"Error processing image: {str(e)}"
        print(f"Error: {error_msg}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': 'Error processing image',
            'details': str(e)
        }), 500

@app.route('/health/bone-fracture', methods=['GET'])
def health_bone_fracture():
    return jsonify({
        'status': 'healthy',
        'models_loaded': {
            'parts': 'parts' in models,
            'elbow': 'elbow' in models,
            'hand': 'hand' in models,
            'shoulder': 'shoulder' in models
        },
        'total_models': len(models)
    })

if __name__ == '__main__':
    print("\n" + "="*50)
    print("Starting Bone Fracture Detection API Server")
    print("="*50)
    print(f"Server running at: http://localhost:5002")
    print(f"Models loaded: {len(models)}/4")
    print(f"Supported body parts: {', '.join(CATEGORIES_PARTS)}")
    print(f"Detection types: {', '.join(CATEGORIES_FRACTURE)}")
    print("="*50 + "\n")
    
    # Run with threaded=True for better concurrency
    app.run(debug=True, host='0.0.0.0', port=5002, threaded=True)
