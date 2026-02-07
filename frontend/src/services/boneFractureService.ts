const API_BASE_URL = 'http://localhost:5002';

export interface BoneFracturePredictionResult {
  success: boolean;
  body_part: string;
  body_part_confidence: number;
  fracture_status: string;
  fracture_confidence: number;
  overall_confidence: number;
  body_part_probabilities: {
    [key: string]: number;
  };
  fracture_probabilities: {
    [key: string]: number;
  };
  diagnosis: string;
}

export interface ApiError {
  error: string;
  details?: string;
}

export const boneFractureService = {
  async predictBoneFracture(imageFile: File): Promise<BoneFracturePredictionResult> {
    const formData = new FormData();
    formData.append('image', imageFile);

    try {
      const response = await fetch(`${API_BASE_URL}/predict/bone-fracture`, {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error || result.details || 'Failed to process image');
      }

      if (!result.success) {
        throw new Error(result.error || 'Failed to process image');
      }

      return result;
    } catch (error: any) {
      console.error('Error calling bone fracture prediction API:', error);
      
      // Provide more specific error messages
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        throw new Error('Cannot connect to backend server. Please ensure the server is running on http://localhost:5002');
      }
      
      throw error;
    }
  },

  async checkHealth(): Promise<{ status: string; models_loaded: any; total_models: number }> {
    try {
      const response = await fetch(`${API_BASE_URL}/health/bone-fracture`, {
        method: 'GET',
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error('Health check failed');
      }

      return result;
    } catch (error: any) {
      console.error('Error checking bone fracture service health:', error);
      
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        throw new Error('Cannot connect to backend server. Please ensure the server is running on http://localhost:5002');
      }
      
      throw error;
    }
  },
};
