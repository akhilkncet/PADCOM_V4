from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
import numpy as np
import torch
import torch.nn as nn
from torchvision import models, transforms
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
COLORIZED_FOLDER = 'uploads/colorized_brain'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
BRAIN_TUMOR_MODEL_PATH = 'models/tumor_classification_resnet18.pth'

# Create upload folders if they don't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
if not os.path.exists(COLORIZED_FOLDER):
    os.makedirs(COLORIZED_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Set device
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"Using device: {device}")

# Load the brain tumor model
print("Loading brain tumor model...")
brain_tumor_model = None
try:
    # Check if the file is a Git LFS pointer
    with open(BRAIN_TUMOR_MODEL_PATH, 'rb') as f:
        header = f.read(50)
        if b'git-lfs' in header:
            print("WARNING: Model file is a Git LFS pointer, not the actual model!")
            print("Please download the actual model file.")
            raise Exception("Git LFS file detected")
    
    print("Loading ResNet18 architecture...")
    from torchvision.models import resnet18
    brain_tumor_model = resnet18(weights=None)
    # Binary classification (No Tumor/Tumor) - matching the downloaded model
    brain_tumor_model.fc = nn.Linear(brain_tumor_model.fc.in_features, 1)
    
    # Load the state dict
    print("Loading model weights...")
    state_dict = torch.load(BRAIN_TUMOR_MODEL_PATH, map_location=device, weights_only=False)
    brain_tumor_model.load_state_dict(state_dict)
    
    brain_tumor_model.to(device)
    brain_tumor_model.eval()
    print("✓ Brain tumor model loaded successfully!")
    print(f"  Model: ResNet18 with binary classification")
    print(f"  Device: {device}")
    
except FileNotFoundError:
    print(f"ERROR: Model file not found at {BRAIN_TUMOR_MODEL_PATH}")
    brain_tumor_model = None
except Exception as e:
    print(f"ERROR loading model: {e}")
    brain_tumor_model = None
except Exception as e:
    print(f"Error loading model: {e}")
    brain_tumor_model = None

# Brain tumor class labels (Binary classification from downloaded model)
BRAIN_TUMOR_LABELS = ['No Tumor', 'Tumor']

# Image preprocessing for PyTorch model
brain_tumor_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def home():
    return jsonify({
        'message': 'Brain Tumor Detection API',
        'status': 'running',
        'endpoints': {
            '/predict/brain-tumor': 'POST - Upload image for brain tumor detection',
            '/health/brain-tumor': 'GET - Check brain tumor model health'
        }
    })

@app.route('/predict/brain-tumor', methods=['POST'])
def predict_brain_tumor():
    try:
        # Check if model is loaded
        if brain_tumor_model is None:
            return jsonify({
                'success': False,
                'error': 'Model not loaded'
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
        
        print(f"Processing brain tumor image: {file.filename}")
        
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
        img_tensor = brain_tumor_transform(img).unsqueeze(0).to(device)
        print(f"Image preprocessed: {img_tensor.shape}")
        
        # Make prediction
        with torch.no_grad():
            outputs = brain_tumor_model(img_tensor)
            
            # Binary classification with sigmoid
            probability = torch.sigmoid(outputs).cpu().numpy()[0][0]
            tumor_prob = float(probability) * 100
            no_tumor_prob = 100 - tumor_prob
            
            if tumor_prob > 50:
                predicted_class = 'Tumor'
                confidence = tumor_prob
            else:
                predicted_class = 'No Tumor'
                confidence = no_tumor_prob
            
            class_probabilities = {
                'No Tumor': round(no_tumor_prob, 2),
                'Tumor': round(tumor_prob, 2)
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

@app.route('/health/brain-tumor', methods=['GET'])
def health_brain_tumor():
    return jsonify({
        'status': 'healthy',
        'model_loaded': brain_tumor_model is not None,
        'device': str(device)
    })

@app.route('/colorize/brain-tumor', methods=['POST'])
def colorize_brain_tumor():
    """Colorize a brain MRI scan using PADCOM-style pipeline."""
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
        
        print(f"Colorizing brain MRI: {file.filename}")
        
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        temp_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(temp_path)
        
        # Create output directory for this image
        output_dir = Path(COLORIZED_FOLDER) / Path(filename).stem
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Process brain MRI with custom brain-specific approach
        print("Processing brain MRI with brain-specific colorization...")
        
        import cv2
        from colourisation.src.preprocessing import XRayPreprocessor
        from colourisation.src.colorization import ColorMapper, XRayColorizer
        from colourisation.src.utils import XRayVisualizer
        
        # Step 1: Preprocess
        preprocessor = XRayPreprocessor(target_size=(512, 512))
        grayscale = preprocessor.preprocess(Path(temp_path))
        
        # Step 2: Create brain mask (detect bright regions, opposite of lung segmentation)
        print("Creating brain mask...")
        # Use Otsu's thresholding on the grayscale image
        _, binary_mask = cv2.threshold(grayscale.astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        brain_mask = (binary_mask > 0).astype(np.float32)
        
        # Clean up the mask with morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        brain_mask = cv2.morphologyEx(brain_mask, cv2.MORPH_CLOSE, kernel)
        brain_mask = cv2.morphologyEx(brain_mask, cv2.MORPH_OPEN, kernel)
        
        # Step 3: Generate probability map (use intensity within brain region)
        print("Generating intensity probability map...")
        probability_map = np.zeros_like(grayscale, dtype=np.float32)
        
        # Normalize intensities within brain region to [0, 1]
        brain_pixels = grayscale[brain_mask > 0]
        if len(brain_pixels) > 0:
            min_val, max_val = brain_pixels.min(), brain_pixels.max()
            if max_val > min_val:
                probability_map[brain_mask > 0] = (grayscale[brain_mask > 0] - min_val) / (max_val - min_val)
        
        # Step 4: Apply colorization
        print("Applying colorization to brain region...")
        color_mapper = ColorMapper(alpha=0.35)
        colorizer = XRayColorizer(color_mapper=color_mapper)
        
        colorized = colorizer.colorize(
            grayscale_image=grayscale,
            probability_map=probability_map,
            lung_mask=brain_mask,
            preserve_outside_lungs=True
        )
        
        # Step 5: Save all images
        stem = Path(filename).stem
        
        # Save grayscale
        cv2.imwrite(str(output_dir / f"{stem}_grayscale.png"), grayscale.astype(np.uint8))
        
        # Save brain mask
        cv2.imwrite(str(output_dir / f"{stem}_lung_mask.png"), (brain_mask * 255).astype(np.uint8))
        
        # Save probability map (colorized for visualization)
        import matplotlib.pyplot as plt
        prob_colored = (plt.cm.jet(probability_map)[:, :, :3] * 255).astype(np.uint8)
        cv2.imwrite(str(output_dir / f"{stem}_probability.png"), cv2.cvtColor(prob_colored, cv2.COLOR_RGB2BGR))
        
        # Save colorized image
        cv2.imwrite(str(output_dir / f"{stem}_colorized.png"), cv2.cvtColor(colorized, cv2.COLOR_RGB2BGR))
        
        # Save full visualization
        visualizer = XRayVisualizer()
        viz_path = output_dir / f"{stem}_colorized_full.png"
        visualizer.create_full_visualization(
            original_image=grayscale,
            colorized_image=colorized,
            probability_map=probability_map,
            lung_mask=brain_mask,
            output_path=viz_path,
            title=f"Brain MRI Analysis: {filename}"
        )
        
        print(f"Brain colorization complete!")
        
        # Get all generated image paths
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
                    # Rename lung_mask to brain_mask for clarity
                    display_key = 'brain_mask' if key == 'lung_mask' else key
                    images_base64[display_key] = f"data:image/png;base64,{img_data}"
            else:
                print(f"Warning: {img_path} not found")
        
        # Calculate statistics
        region_coverage = float((brain_mask.sum() / brain_mask.size) * 100)
        prob_mean = float(probability_map[brain_mask > 0].mean() if brain_mask.sum() > 0 else 0)
        prob_max = float(probability_map.max())
        high_intensity_percentage = float((probability_map > 0.6).sum() / probability_map.size * 100)
        
        print(f"Colorization complete! Generated {len(images_base64)} images")
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return jsonify({
            'success': True,
            'images': images_base64,
            'statistics': {
                'region_coverage': round(region_coverage, 2),
                'mean_intensity': round(prob_mean, 3),
                'max_intensity': round(prob_max, 3),
                'high_intensity_percentage': round(high_intensity_percentage, 2)
            }
        })
    
    except Exception as e:
        error_msg = f"Error colorizing brain MRI: {str(e)}"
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
            'error': 'Error colorizing brain MRI',
            'details': str(e)
        }), 500

if __name__ == '__main__':
    print("\n" + "="*50)
    print("Starting Brain Tumor Detection API Server")
    print("="*50)
    print(f"Server running at: http://localhost:5001")
    print(f"Model loaded: {brain_tumor_model is not None}")
    print(f"Device: {device}")
    print(f"PADCOM Pipeline: {'Available' if PADCOMPipeline else 'Not Available'}")
    print("="*50 + "\n")
    
    # Run with threaded=True for better concurrency
    app.run(debug=True, host='0.0.0.0', port=5001, threaded=True)
