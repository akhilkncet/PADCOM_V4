const API_BASE_URL = 'http://localhost:5001';

export interface BrainTumorPredictionResult {
  success: boolean;
  prediction: string;
  confidence: number;
  probabilities: {
    [key: string]: number;
  };
}

export interface BrainTumorColorizationResult {
  success: boolean;
  images: {
    colorized_full: string;
    colorized: string;
    grayscale: string;
    brain_mask: string;
    probability: string;
  };
  statistics: {
    region_coverage: number;
    mean_intensity: number;
    max_intensity: number;
    high_intensity_percentage: number;
  };
}

export interface ApiError {
  error: string;
  details?: string;
}

export const brainTumorService = {
  async predictBrainTumor(imageFile: File): Promise<BrainTumorPredictionResult> {
    const formData = new FormData();
    formData.append('image', imageFile);

    try {
      const response = await fetch(`${API_BASE_URL}/predict/brain-tumor`, {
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
      console.error('Error calling brain tumor prediction API:', error);
      
      // Provide more specific error messages
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        throw new Error('Cannot connect to backend server. Please ensure the server is running on http://localhost:5001');
      }
      
      throw error;
    }
  },

  async colorizeBrainScan(imageFile: File): Promise<BrainTumorColorizationResult> {
    const formData = new FormData();
    formData.append('image', imageFile);

    try {
      const response = await fetch(`${API_BASE_URL}/colorize/brain-tumor`, {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error || result.details || 'Failed to colorize image');
      }

      if (!result.success) {
        throw new Error(result.error || 'Failed to colorize image');
      }

      return result;
    } catch (error: any) {
      console.error('Error calling brain scan colorization API:', error);
      
      // Provide more specific error messages
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        throw new Error('Cannot connect to backend server. Please ensure the server is running on http://localhost:5001');
      }
      
      throw error;
    }
  },

  async checkHealth(): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/health/brain-tumor`);
      const data = await response.json();
      return data.status === 'healthy' && data.model_loaded;
    } catch (error) {
      console.error('Health check failed:', error);
      return false;
    }
  }
};
