import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { brainTumorService, BrainTumorPredictionResult, BrainTumorColorizationResult } from '../services/brainTumorService';

const BrainTumorAnalysis: React.FC = () => {
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isColorizing, setIsColorizing] = useState(false);
  const [result, setResult] = useState<BrainTumorPredictionResult | null>(null);
  const [colorizationResult, setColorizationResult] = useState<BrainTumorColorizationResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file) {
      setSelectedImage(URL.createObjectURL(file));
      setSelectedFile(file);
      setResult(null);
      setColorizationResult(null);
      setError(null);
      
      // Validate file size
      if (file.size > 16 * 1024 * 1024) {
        setError('File size must be less than 16MB');
        return;
      }
      
      try {
        setIsAnalyzing(true);
        const prediction = await brainTumorService.predictBrainTumor(file);
        setResult(prediction);
      } catch (err: any) {
        const errorMessage = err.message || 'Error analyzing image. Please try again.';
        setError(errorMessage);
        console.error('Analysis error:', err);
      } finally {
        setIsAnalyzing(false);
      }
    }
  }, []);

  const handleColorize = async () => {
    if (!selectedFile) {
      setError('No image file available for colorization');
      return;
    }

    try {
      setIsColorizing(true);
      setError(null);
      const colorizationData = await brainTumorService.colorizeBrainScan(selectedFile);
      setColorizationResult(colorizationData);
    } catch (err: any) {
      const errorMessage = err.message || 'Error colorizing image. Please try again.';
      setError(errorMessage);
      console.error('Colorization error:', err);
    } finally {
      setIsColorizing(false);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg'],
    },
    multiple: false,
  });

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-medical-primary">Brain Tumor Analysis</h1>
      </div>

      <div className="bg-white shadow sm:rounded-lg transform transition-all hover:shadow-lg">
        <div className="px-4 py-5 sm:p-6">
          <div
            {...getRootProps()}
            className={`mt-2 flex justify-center px-6 pt-5 pb-6 border-2 border-dashed rounded-md transition-colors duration-200 ${
              isDragActive
                ? 'border-medical-primary bg-medical-light scale-105'
                : 'border-gray-300 hover:border-medical-primary hover:bg-medical-light/50'
            }`}
          >
            <div className="space-y-1 text-center">
              <input {...getInputProps()} />
              <svg
                className="mx-auto h-12 w-12 text-gray-400"
                stroke="currentColor"
                fill="none"
                viewBox="0 0 48 48"
              >
                <path
                  d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
                  strokeWidth={2}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
              <div className="flex text-sm text-gray-600">
                <label className="relative cursor-pointer rounded-md font-medium text-medical-primary hover:text-medical-dark">
                  <span>Upload a file</span>
                </label>
                <p className="pl-1">or drag and drop</p>
              </div>
              <p className="text-xs text-gray-500">PNG, JPG, JPEG up to 10MB</p>
            </div>
          </div>

          {selectedImage && (
            <div className="mt-6 animate-scale-in">
              <img
                src={selectedImage}
                alt="Selected MRI scan"
                className="max-h-96 w-full object-contain rounded-lg shadow-md transition-transform hover:scale-[1.02]"
              />
            </div>
          )}

          {isAnalyzing && (
            <div className="mt-4 animate-fade-in">
              <div className="flex items-center justify-center">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-medical-primary" />
                <span className="ml-2 text-medical-primary animate-pulse">
                  Analyzing image...
                </span>
              </div>
            </div>
          )}

          {error && (
            <div className="mt-4 bg-red-50 p-4 rounded-md animate-slide-in">
              <div className="flex">
                <div className="flex-shrink-0">
                  <svg
                    className="h-5 w-5 text-red-400"
                    viewBox="0 0 20 20"
                    fill="currentColor"
                  >
                    <path
                      fillRule="evenodd"
                      d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                      clipRule="evenodd"
                    />
                  </svg>
                </div>
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-red-800">Error</h3>
                  <div className="mt-2 text-sm text-red-700">
                    <p>{error}</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {result && (
            <div className="mt-6 animate-scale-in">
              <div
                className={`rounded-md p-4 transform transition-all hover:scale-[1.01] ${
                  result.prediction === 'No Tumor'
                    ? 'bg-green-50 hover:bg-green-100'
                    : 'bg-red-50 hover:bg-red-100'
                }`}
              >
                <div className="flex">
                  <div className="flex-shrink-0">
                    {result.prediction !== 'No Tumor' ? (
                      <svg
                        className="h-5 w-5 text-red-400"
                        viewBox="0 0 20 20"
                        fill="currentColor"
                      >
                        <path
                          fillRule="evenodd"
                          d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                          clipRule="evenodd"
                        />
                      </svg>
                    ) : (
                      <svg
                        className="h-5 w-5 text-green-400"
                        viewBox="0 0 20 20"
                        fill="currentColor"
                      >
                        <path
                          fillRule="evenodd"
                          d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                          clipRule="evenodd"
                        />
                      </svg>
                    )}
                  </div>
                  <div className="ml-3 w-full">
                    <h3
                      className={`text-lg font-bold ${
                        result.prediction !== 'No Tumor'
                          ? 'text-red-800'
                          : 'text-green-800'
                      }`}
                    >
                      {result.prediction === 'No Tumor' 
                        ? 'No Brain Tumor Detected' 
                        : 'Brain Tumor Detected'}
                    </h3>
                    <div className="mt-2 text-sm">
                      <p
                        className={`text-base font-medium ${
                          result.prediction !== 'No Tumor'
                            ? 'text-red-700'
                            : 'text-green-700'
                        }`}
                      >
                        Confidence: {result.confidence.toFixed(2)}%
                      </p>
                      {result.probabilities && (
                        <div className="mt-4 animate-slide-in">
                          <p className="text-gray-700 font-medium mb-3">
                            Classification Probabilities:
                          </p>
                          <div className="space-y-3">
                            {Object.entries(result.probabilities)
                              .sort(([, a], [, b]) => b - a)
                              .map(([className, probability]) => (
                              <div key={className} className="flex items-center">
                                <span className="text-gray-700 font-medium w-32">{className}:</span>
                                <div className="flex-1 bg-gray-200 rounded-full h-5 overflow-hidden">
                                  <div
                                    className={`h-full rounded-full transition-all ${
                                      className === result.prediction
                                        ? className === 'No Tumor' ? 'bg-green-500' : 'bg-red-500'
                                        : 'bg-gray-400'
                                    }`}
                                    style={{ width: `${probability}%` }}
                                  />
                                </div>
                                <span className="ml-3 text-gray-700 font-semibold w-20 text-right">
                                  {probability.toFixed(2)}%
                                </span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>

              {/* Colorization Button */}
              <div className="mt-6">
                <button
                  onClick={handleColorize}
                  disabled={isColorizing}
                  className="w-full flex justify-center items-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-medical-primary hover:bg-medical-dark focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-medical-primary disabled:bg-gray-400 disabled:cursor-not-allowed transition-all transform hover:scale-[1.02]"
                >
                  {isColorizing ? (
                    <>
                      <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2" />
                      Colorizing Brain Scan...
                    </>
                  ) : (
                    <>
                      <svg className="h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343M11 7.343l1.657-1.657a2 2 0 012.828 0l2.829 2.829a2 2 0 010 2.828l-8.486 8.485M7 17h.01" />
                      </svg>
                      Colorize Brain Scan
                    </>
                  )}
                </button>
              </div>
            </div>
          )}

          {/* Colorization Results */}
          {colorizationResult && colorizationResult.images && (
            <div className="mt-8 animate-fade-in">
              <h2 className="text-xl font-bold text-medical-primary mb-4">
                Colorization Results
              </h2>

              {/* Statistics */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                <div className="bg-blue-50 rounded-lg p-4 transform transition-all hover:scale-105">
                  <p className="text-sm text-gray-600">Region Coverage</p>
                  <p className="text-2xl font-bold text-blue-700">
                    {colorizationResult.statistics.region_coverage.toFixed(1)}%
                  </p>
                </div>
                <div className="bg-green-50 rounded-lg p-4 transform transition-all hover:scale-105">
                  <p className="text-sm text-gray-600">Mean Intensity</p>
                  <p className="text-2xl font-bold text-green-700">
                    {colorizationResult.statistics.mean_intensity.toFixed(3)}
                  </p>
                </div>
                <div className="bg-yellow-50 rounded-lg p-4 transform transition-all hover:scale-105">
                  <p className="text-sm text-gray-600">Max Intensity</p>
                  <p className="text-2xl font-bold text-yellow-700">
                    {colorizationResult.statistics.max_intensity.toFixed(3)}
                  </p>
                </div>
                <div className="bg-red-50 rounded-lg p-4 transform transition-all hover:scale-105">
                  <p className="text-sm text-gray-600">High Intensity Areas</p>
                  <p className="text-2xl font-bold text-red-700">
                    {colorizationResult.statistics.high_intensity_percentage.toFixed(1)}%
                  </p>
                </div>
              </div>

              {/* Image Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {/* Colorized Full */}
                {colorizationResult.images.colorized_full && (
                  <div className="bg-white rounded-lg shadow-md overflow-hidden transform transition-all hover:scale-[1.02]">
                    <div className="bg-medical-primary text-white px-4 py-2">
                      <h3 className="font-semibold">Full Visualization</h3>
                    </div>
                    <img
                      src={colorizationResult.images.colorized_full}
                      alt="Full Colorized Visualization"
                      className="w-full h-64 object-contain bg-gray-100 p-2"
                    />
                  </div>
                )}

                {/* Colorized */}
                {colorizationResult.images.colorized && (
                  <div className="bg-white rounded-lg shadow-md overflow-hidden transform transition-all hover:scale-[1.02]">
                    <div className="bg-medical-primary text-white px-4 py-2">
                      <h3 className="font-semibold">Colorized Brain Scan</h3>
                    </div>
                    <img
                      src={colorizationResult.images.colorized}
                      alt="Colorized Brain Scan"
                      className="w-full h-64 object-contain bg-gray-100 p-2"
                    />
                  </div>
                )}

                {/* Grayscale */}
                {colorizationResult.images.grayscale && (
                  <div className="bg-white rounded-lg shadow-md overflow-hidden transform transition-all hover:scale-[1.02]">
                    <div className="bg-gray-700 text-white px-4 py-2">
                      <h3 className="font-semibold">Preprocessed Grayscale</h3>
                    </div>
                    <img
                      src={colorizationResult.images.grayscale}
                      alt="Grayscale Brain Scan"
                      className="w-full h-64 object-contain bg-gray-100 p-2"
                    />
                  </div>
                )}

                {/* Brain Mask */}
                {colorizationResult.images.brain_mask && (
                  <div className="bg-white rounded-lg shadow-md overflow-hidden transform transition-all hover:scale-[1.02]">
                    <div className="bg-blue-600 text-white px-4 py-2">
                      <h3 className="font-semibold">Brain Region Mask</h3>
                    </div>
                    <img
                      src={colorizationResult.images.brain_mask}
                      alt="Brain Region Mask"
                      className="w-full h-64 object-contain bg-gray-100 p-2"
                    />
                  </div>
                )}

                {/* Intensity Map */}
                {colorizationResult.images.probability && (
                  <div className="bg-white rounded-lg shadow-md overflow-hidden transform transition-all hover:scale-[1.02]">
                    <div className="bg-purple-600 text-white px-4 py-2">
                      <h3 className="font-semibold">Intensity Map</h3>
                    </div>
                    <img
                      src={colorizationResult.images.probability}
                      alt="Intensity Map"
                      className="w-full h-64 object-contain bg-gray-100 p-2"
                    />
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default BrainTumorAnalysis; 