# Medical Image Analysis Platform

A comprehensive AI-powered medical image analysis platform for detecting and diagnosing bone fractures, brain tumors, and pneumonia from medical imaging data. The platform provides colorization capabilities for enhanced X-ray visualization using the PADCOM (Pneumonia Analysis, Detection, and Colorization using MONAI) pipeline.

## 🏥 Features

### 1. **Bone Fracture Detection**
- Multi-stage classification system
- Body part identification (Elbow, Hand, Shoulder)
- Fracture detection with binary classification (Fractured/Normal)
- ResNet50-based deep learning models
- Support for multiple X-ray image formats

### 2. **Brain Tumor Analysis**
- Binary tumor classification (Tumor/No Tumor)
- ResNet18-based PyTorch model
- Advanced image preprocessing and colorization
- MRI scan analysis capabilities

### 3. **Pneumonia Detection & Colorization**
- DenseNet-based pneumonia classifier
- PADCOM colorization pipeline for enhanced visualization
- Lung segmentation using MONAI framework
- Medical-safe color mapping for pathological regions
- Probability-based heatmap generation

## 🏗️ Architecture

```
medical-image-analysis/
├── backend/                   # Flask API servers
│   ├── app.py                # Main pneumonia detection API
│   ├── app_bone_fracture.py  # Bone fracture detection API
│   ├── app_brain_tumor.py    # Brain tumor analysis API
│   ├── models/               # Pre-trained model files (tracked with Git LFS)
│   │   ├── densenet_pneumonia_classifier.h5
│   │   ├── ResNet50_BodyParts.h5
│   │   ├── ResNet50_Elbow_frac.h5
│   │   ├── ResNet50_Hand_frac.h5
│   │   ├── ResNet50_Shoulder_frac.h5
│   │   └── tumor_classification_resnet18.pth
│   ├── bone/                 # Bone fracture training datasets
│   │   ├── Dataset/
│   │   │   ├── test/
│   │   │   └── train_valid/
│   │   └── weights/          # Additional model weights
│   └── colourisation/        # PADCOM colorization module
│       ├── src/
│       │   ├── colorization/ # Color mapping and visualization
│       │   ├── detection/    # Probability generation
│       │   ├── preprocessing/# Image preprocessing
│       │   ├── segmentation/ # Lung segmentation (MONAI)
│       │   └── utils/        # Utilities and model loaders
│       ├── config/           # Pipeline configuration
│       ├── run_pipeline.py   # Main colorization pipeline
│       └── pneumonia_colorize.py
├── frontend/                 # React TypeScript UI
│   ├── src/
│   │   ├── components/       # Reusable UI components
│   │   ├── pages/            # Application pages
│   │   │   ├── Dashboard.tsx
│   │   │   ├── BoneFractureDetection.tsx
│   │   │   ├── BrainTumorAnalysis.tsx
│   │   │   └── PneumoniaAnalysis.tsx
│   │   ├── services/         # API service layers
│   │   └── types/            # TypeScript type definitions
│   └── public/
└── requirements.txt          # Python dependencies

```

## 🚀 Installation

### Prerequisites
- Python 3.9 or higher
- Node.js 16+ and npm
- Git LFS (for model files)
- CUDA-capable GPU (optional, for faster inference)

### Backend Setup

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd medical-image-analysis
```

2. **Install Git LFS and pull model files:**
```bash
git lfs install
git lfs pull
```

3. **Create and activate a virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

5. **Verify model files:**
Ensure all model files are downloaded in `backend/models/` directory:
- densenet_pneumonia_classifier.h5
- ResNet50_BodyParts.h5
- ResNet50_Elbow_frac.h5
- ResNet50_Hand_frac.h5
- ResNet50_Shoulder_frac.h5
- tumor_classification_resnet18.pth

### Frontend Setup

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

## 🎯 Usage

### Starting the Backend Services

Each medical analysis module runs as a separate Flask API:

1. **Pneumonia Detection API** (Port 5000):
```bash
cd backend
python app.py
```

2. **Bone Fracture Detection API** (Port 5001):
```bash
cd backend
python app_bone_fracture.py
```

3. **Brain Tumor Analysis API** (Port 5002):
```bash
cd backend
python app_brain_tumor.py
```

### Starting the Frontend

```bash
cd frontend
npm start
```

The application will be available at `http://localhost:3000`

## 📡 API Endpoints

### Pneumonia Detection
- `POST /predict` - Upload chest X-ray for pneumonia detection
- `POST /predict-colorized` - Detection with PADCOM colorization

### Bone Fracture Detection
- `POST /predict/bone-fracture` - Upload X-ray for fracture detection
- `GET /health/bone-fracture` - Check model health status

### Brain Tumor Analysis
- `POST /predict/brain-tumor` - Upload MRI for tumor detection
- `POST /predict/brain-tumor-colorized` - Detection with colorization
- `GET /health/brain-tumor` - Check model health status

## 🧠 Models

### Bone Fracture Detection
- **Architecture:** ResNet50
- **Task:** Multi-stage classification
  - Stage 1: Body part identification (3 classes)
  - Stage 2: Fracture detection (2 classes per body part)
- **Input:** 224×224 RGB images
- **Framework:** TensorFlow/Keras

### Brain Tumor Classification
- **Architecture:** ResNet18
- **Task:** Binary classification (Tumor/No Tumor)
- **Input:** 224×224 RGB images
- **Framework:** PyTorch

### Pneumonia Detection
- **Architecture:** DenseNet
- **Task:** Binary classification (Normal/Pneumonia)
- **Input:** 224×224 RGB images
- **Framework:** TensorFlow/Keras

## 🎨 PADCOM Colorization Pipeline

The PADCOM (Pneumonia Analysis, Detection, and Colorization using MONAI) pipeline enhances medical X-ray visualization:

1. **Preprocessing:** Image normalization and enhancement
2. **Segmentation:** Lung region extraction using MONAI
3. **Detection:** Probability map generation
4. **Colorization:** Medical-safe color mapping
   - Blue: Normal tissue (low probability)
   - Green-Yellow: Moderate risk areas
   - Red: High-risk pathological regions

## 📊 Dataset Structure

### Bone Fracture Dataset
```
bone/Dataset/
├── test/
│   ├── Elbow/
│   ├── Hand/
│   └── Shoulder/
└── train_valid/
    ├── Elbow/
    ├── Hand/
    └── Shoulder/
```

Each body part folder contains `fractured/` and `normal/` subdirectories.

## 🛠️ Technology Stack

### Backend
- **Framework:** Flask 3.0
- **Deep Learning:** TensorFlow 2.15, PyTorch 2.0
- **Medical Imaging:** MONAI 1.3, PyDICOM, SimpleITK
- **Image Processing:** OpenCV, Pillow, scikit-image
- **API:** Flask-CORS for cross-origin requests

### Frontend
- **Framework:** React 18 with TypeScript
- **UI Components:** Headless UI, Heroicons
- **Styling:** Tailwind CSS
- **Routing:** React Router v6
- **State Management:** Zustand
- **HTTP Client:** Axios

## 📝 Configuration

### Backend Configuration
- Model paths: `backend/models/`
- Upload directory: `backend/uploads/`
- Max file size: 16MB
- Supported formats: PNG, JPG, JPEG

### PADCOM Configuration
Edit `backend/colourisation/config/config.yaml` for pipeline settings.

## 🔐 Security Considerations

- File upload validation and sanitization
- Maximum file size limits enforced
- CORS configuration for frontend-backend communication
- Model integrity verification recommended

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is intended for educational and research purposes.

## ⚠️ Disclaimer

This software is for research and educational purposes only. It is not intended for clinical use or medical diagnosis. Always consult with qualified healthcare professionals for medical advice and diagnosis.

## 🙏 Acknowledgments

- MONAI framework for medical imaging
- TensorFlow and PyTorch communities
- Medical imaging datasets and research community

## 📧 Contact

For questions or issues, please open an issue on GitHub.

---

**Note:** Ensure Git LFS is installed and configured before cloning to properly download model files.
