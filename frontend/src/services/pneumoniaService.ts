const API_BASE_URL = 'http://localhost:5000';

export interface PredictionResult {
  success: boolean;
  prediction: string;
  confidence: number;
  probabilities: {
    [key: string]: number;
  };
}

export interface ColorizationResult {
  success: boolean;
  images: {
    colorized_full: string;
    colorized: string;
    grayscale: string;
    lung_mask: string;
    probability: string;
  };
  statistics: {
    lung_coverage: number;
    mean_probability: number;
    max_probability: number;
    high_risk_percentage: number;
  };
}

export interface ApiError {
  error: string;
  details?: string;
}

export const pneumoniaService = {
  async predictPneumonia(imageFile: File): Promise<PredictionResult> {
    const formData = new FormData();
    formData.append('image', imageFile);

    try {
      const response = await fetch(`${API_BASE_URL}/predict`, {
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
      console.error('Error calling prediction API:', error);
      
      // Provide more specific error messages
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        throw new Error('Cannot connect to backend server. Please ensure the server is running on http://localhost:5000');
      }
      
      throw error;
    }
  },

  async colorizeXray(imageFile: File): Promise<ColorizationResult> {
    const formData = new FormData();
    formData.append('image', imageFile);

    try {
      const response = await fetch(`${API_BASE_URL}/colorize`, {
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
      console.error('Error calling colorization API:', error);
      
      // Provide more specific error messages
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        throw new Error('Cannot connect to backend server. Please ensure the server is running on http://localhost:5000');
      }
      
      throw error;
    }
  },

  async checkHealth(): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/health`);
      const data = await response.json();
      return data.status === 'healthy' && data.model_loaded;
    } catch (error) {
      console.error('Health check failed:', error);
      return false;
    }
  }
};
