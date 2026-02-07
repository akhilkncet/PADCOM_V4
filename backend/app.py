from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications.densenet import preprocess_input
from PIL import Image
import io
import sys
from pathlib import Path
import base64

# Add colorization module to path
sys.path.insert(0, str(Path(__file__).parent / 'colourisation'))

# Initialize pipeline as None to avoid import errors
PADCOMPipeline = None
try:
    from src import PADCOMPipeline
    print("✓ PADCOM Pipeline loaded successfully")
except ImportError as e:
    print(f"⚠️  Warning: Could not import PADCOM Pipeline: {e}")
    print("   Colorization endpoint will not be available")

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
COLORIZED_FOLDER = 'uploads/colorized'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
MODEL_PATH = 'models/densenet_pneumonia_classifier.h5'

# Create upload folders if they don't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
if not os.path.exists(COLORIZED_FOLDER):
    os.makedirs(COLORIZED_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Load the model
print("Loading model...")
model = load_model(MODEL_PATH)
print("Model loaded successfully!")

# Class labels for 2-class pneumonia classification
# Note: Order must match the model's training labels
CLASS_LABELS = ['Normal', 'Pneumonia']

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def preprocess_image(img):
    """Preprocess image for model prediction"""
    # Resize image to model input size
    img = img.resize((224, 224))
    
    # Convert to array
    img_array = image.img_to_array(img)
    
    # Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)
    
    # Apply DenseNet preprocessing (scales pixel values from [0, 255] to [0, 1])
    # This uses the standard ImageNet preprocessing
    img_array = preprocess_input(img_array)
    
    return img_array

@app.route('/')
def home():
    return jsonify({
        'message': 'Pneumonia Detection API',
        'status': 'running',
        'endpoints': {
            '/predict': 'POST - Upload image for pneumonia detection'
        }
    })

@app.route('/predict', methods=['POST'])
def predict():
    try:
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
        
        print(f"Processing image: {file.filename}")
        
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
        
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
            print(f"Converted to RGB")
        
        # Preprocess image
        processed_img = preprocess_image(img)
        print(f"Image preprocessed: {processed_img.shape}")
        
        # Make prediction
        predictions = model.predict(processed_img, verbose=0)
        
        # Debug: Print raw predictions
        print(f"Raw predictions: {predictions}")
        print(f"Prediction shape: {predictions.shape}")
        
        # Handle binary classification (sigmoid output)
        if predictions.shape[1] == 1:
            # Binary classification with sigmoid (output is probability of Pneumonia)
            pneumonia_prob = float(predictions[0][0]) * 100
            normal_prob = 100 - pneumonia_prob
            
            # Determine predicted class
            if pneumonia_prob > 50:
                predicted_class = 'Pneumonia'
                confidence = pneumonia_prob
            else:
                predicted_class = 'Normal'
                confidence = normal_prob
            
            class_probabilities = {
                'Normal': round(normal_prob, 2),
                'Pneumonia': round(pneumonia_prob, 2)
            }
        else:
            # Multi-class classification with softmax
            predicted_class_idx = np.argmax(predictions[0])
            predicted_class = CLASS_LABELS[predicted_class_idx]
            confidence = float(predictions[0][predicted_class_idx]) * 100
            
            class_probabilities = {
                CLASS_LABELS[i]: round(float(predictions[0][i]) * 100, 2)
                for i in range(len(CLASS_LABELS))
            }
        
        print(f"Predicted: {predicted_class} ({confidence:.2f}%)")
        
        # Prepare response
        response = {
            'success': True,
            'prediction': predicted_class,
            'confidence': round(float(confidence), 2),
            'probabilities': class_probabilities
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

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'model_loaded': model is not None})

@app.route('/colorize', methods=['POST'])
def colorize():
    """Colorize a pneumonia X-ray image using PADCOM pipeline."""
    try:
        # Check if PADCOM pipeline is available
        if PADCOMPipeline is None:
            return jsonify({
                'success': False,
                'error': 'Colorization pipeline not available. Please check server logs.'
            }), 503
        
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
        
        print(f"Colorizing image: {file.filename}")
        
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        temp_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(temp_path)
        
        # Create output directory for this image
        output_dir = Path(COLORIZED_FOLDER) / Path(filename).stem
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize PADCOM pipeline
        model_path = Path(MODEL_PATH)
        if not model_path.exists():
            print(f"Warning: DenseNet model not found at {model_path}, using intensity-based detection")
            pipeline = PADCOMPipeline(
                target_size=(512, 512),
                segmentation_method='threshold',
                detection_method='intensity',
                alpha=0.35
            )
        else:
            pipeline = PADCOMPipeline(
                target_size=(512, 512),
                segmentation_method='threshold',
                detection_method='pneumonia',
                alpha=0.35,
                model_path=str(model_path)
            )
        
        # Process image
        print("Processing image through PADCOM pipeline...")
        results = pipeline.process(
            image_path=Path(temp_path),
            output_dir=output_dir,
            save_intermediate=True
        )
        
        # Get all generated image paths
        stem = Path(filename).stem
        image_files = {
            'colorized_full': f"{stem}_colorized_full.png",
            'colorized': f"{stem}_colorized.png",
            'grayscale': f"{stem}_grayscale.png",
            'lung_mask': f"{stem}_lung_mask.png",
            'probability': f"{stem}_probability.png"
        }
        
        # Convert images to base64
        images_base64 = {}
        for key, img_filename in image_files.items():
            img_path = output_dir / img_filename
            if img_path.exists():
                with open(img_path, 'rb') as img_file:
                    img_data = base64.b64encode(img_file.read()).decode('utf-8')
                    images_base64[key] = f"data:image/png;base64,{img_data}"
            else:
                print(f"Warning: {img_path} not found")
        
        # Calculate statistics
        lung_coverage = float((results['lung_mask'].sum() / results['lung_mask'].size) * 100)
        prob_mean = float(results['probability_map'].mean())
        prob_max = float(results['probability_map'].max())
        high_risk_percentage = float((results['probability_map'] > 0.6).sum() / results['probability_map'].size * 100)
        
        print(f"Colorization complete! Generated {len(images_base64)} images")
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return jsonify({
            'success': True,
            'images': images_base64,
            'statistics': {
                'lung_coverage': round(lung_coverage, 2),
                'mean_probability': round(prob_mean, 3),
                'max_probability': round(prob_max, 3),
                'high_risk_percentage': round(high_risk_percentage, 2)
            }
        })
    
    except Exception as e:
        error_msg = f"Error colorizing image: {str(e)}"
        print(f"Error: {error_msg}")
        import traceback
        traceback.print_exc()
        
        # Clean up temp file on error
        try:
            if 'temp_path' in locals() and os.path.exists(temp_path):
                os.remove(temp_path)
        except:
            pass
        
        return jsonify({
            'success': False,
            'error': 'Error colorizing image',
            'details': str(e)
        }), 500

if __name__ == '__main__':
    print("\n" + "="*50)
    print("Starting Pneumonia Detection API Server")
    print("="*50)
    print(f"Server running at: http://localhost:5000")
    print(f"Model loaded: {model is not None}")
    print(f"PADCOM Pipeline: {'Available' if PADCOMPipeline else 'Not Available'}")
    print("="*50 + "\n")
    
    # Run with threaded=True for better concurrency
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
