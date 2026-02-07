import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { boneFractureService, BoneFracturePredictionResult } from '../services/boneFractureService';

const BoneFractureDetection: React.FC = () => {
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<BoneFracturePredictionResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file) {
      setSelectedImage(URL.createObjectURL(file));
      setSelectedFile(file);
      setResult(null);
      setError(null);
      
      // Validate file size
      if (file.size > 16 * 1024 * 1024) {
        setError('File size must be less than 16MB');
        return;
      }
      
      try {
        setIsAnalyzing(true);
        const prediction = await boneFractureService.predictBoneFracture(file);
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

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.webp', '.jfif'],
    },
    multiple: false,
  });

  const getBodyPartIcon = (bodyPart: string) => {
    switch (bodyPart.toLowerCase()) {
      case 'elbow':
        return '💪';
      case 'hand':
        return '✋';
      case 'shoulder':
        return '🦾';
      default:
        return '🦴';
    }
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-medical-primary">Bone Fracture Detection</h1>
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
              <p className="text-xs text-gray-500">X-ray images: PNG, JPG, JPEG, WEBP up to 16MB</p>
            </div>
          </div>

          {selectedImage && (
            <div className="mt-6 animate-scale-in">
              <img
                src={selectedImage}
                alt="Selected X-ray"
                className="max-h-96 w-full object-contain rounded-lg shadow-md transition-transform hover:scale-[1.02]"
              />
            </div>
          )}

          {isAnalyzing && (
            <div className="mt-4 animate-fade-in">
              <div className="flex items-center justify-center">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-medical-primary" />
                <span className="ml-2 text-medical-primary animate-pulse">
                  Analyzing X-ray image...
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
            <div className="mt-6 space-y-6 animate-scale-in">
              {/* Main Diagnosis Card */}
              <div
                className={`rounded-md p-6 transform transition-all hover:scale-[1.01] ${
                  result.fracture_status === 'normal'
                    ? 'bg-green-50 hover:bg-green-100'
                    : 'bg-red-50 hover:bg-red-100'
                }`}
              >
                <div className="flex items-start">
                  <div className="flex-shrink-0">
                    {result.fracture_status === 'fractured' ? (
                      <svg
                        className="h-8 w-8 text-red-400"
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
                        className="h-8 w-8 text-green-400"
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
                  <div className="ml-4 w-full">
                    <div className="flex items-center justify-between">
                      <h3
                        className={`text-2xl font-bold ${
                          result.fracture_status === 'fractured'
                            ? 'text-red-800'
                            : 'text-green-800'
                        }`}
                      >
                        {result.diagnosis}
                      </h3>
                      <span className="text-4xl">{getBodyPartIcon(result.body_part)}</span>
                    </div>
                    <div className="mt-3 space-y-2">
                      <p className="text-lg">
                        <span className="font-semibold text-gray-700">Body Part:</span>{' '}
                        <span
                          className={`font-bold ${
                            result.fracture_status === 'fractured' ? 'text-red-700' : 'text-green-700'
                          }`}
                        >
                          {result.body_part}
                        </span>
                        <span className="text-gray-600 ml-2">
                          ({result.body_part_confidence.toFixed(1)}% confidence)
                        </span>
                      </p>
                      <p className="text-lg">
                        <span className="font-semibold text-gray-700">Status:</span>{' '}
                        <span
                          className={`font-bold ${
                            result.fracture_status === 'fractured' ? 'text-red-700' : 'text-green-700'
                          }`}
                        >
                          {result.fracture_status.charAt(0).toUpperCase() + result.fracture_status.slice(1)}
                        </span>
                        <span className="text-gray-600 ml-2">
                          ({result.fracture_confidence.toFixed(1)}% confidence)
                        </span>
                      </p>
                      <p className="text-lg">
                        <span className="font-semibold text-gray-700">Overall Confidence:</span>{' '}
                        <span
                          className={`font-bold text-xl ${
                            result.fracture_status === 'fractured' ? 'text-red-700' : 'text-green-700'
                          }`}
                        >
                          {result.overall_confidence.toFixed(1)}%
                        </span>
                      </p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Body Part Probabilities */}
              <div className="bg-white rounded-lg shadow-md p-6 transform transition-all hover:shadow-lg">
                <h4 className="text-lg font-bold text-gray-800 mb-4">Body Part Classification</h4>
                <div className="space-y-3">
                  {Object.entries(result.body_part_probabilities)
                    .sort(([, a], [, b]) => b - a)
                    .map(([bodyPart, probability]) => (
                      <div key={bodyPart} className="flex items-center">
                        <span className="text-gray-700 font-medium w-24">
                          {getBodyPartIcon(bodyPart)} {bodyPart}:
                        </span>
                        <div className="flex-1 bg-gray-200 rounded-full h-6 overflow-hidden ml-3">
                          <div
                            className={`h-full rounded-full transition-all ${
                              bodyPart === result.body_part ? 'bg-blue-500' : 'bg-gray-400'
                            }`}
                            style={{ width: `${probability}%` }}
                          />
                        </div>
                        <span className="ml-3 text-gray-700 font-semibold w-20 text-right">
                          {probability.toFixed(1)}%
                        </span>
                      </div>
                    ))}
                </div>
              </div>

              {/* Fracture Status Probabilities */}
              <div className="bg-white rounded-lg shadow-md p-6 transform transition-all hover:shadow-lg">
                <h4 className="text-lg font-bold text-gray-800 mb-4">Fracture Detection</h4>
                <div className="space-y-3">
                  {Object.entries(result.fracture_probabilities)
                    .sort(([, a], [, b]) => b - a)
                    .map(([status, probability]) => (
                      <div key={status} className="flex items-center">
                        <span className="text-gray-700 font-medium w-24 capitalize">
                          {status === 'fractured' ? '⚠️' : '✅'} {status}:
                        </span>
                        <div className="flex-1 bg-gray-200 rounded-full h-6 overflow-hidden ml-3">
                          <div
                            className={`h-full rounded-full transition-all ${
                              status === result.fracture_status
                                ? status === 'fractured'
                                  ? 'bg-red-500'
                                  : 'bg-green-500'
                                : 'bg-gray-400'
                            }`}
                            style={{ width: `${probability}%` }}
                          />
                        </div>
                        <span className="ml-3 text-gray-700 font-semibold w-20 text-right">
                          {probability.toFixed(1)}%
                        </span>
                      </div>
                    ))}
                </div>
              </div>

              {/* Clinical Note */}
              <div className="bg-blue-50 border-l-4 border-blue-400 p-4 rounded">
                <div className="flex">
                  <div className="flex-shrink-0">
                    <svg
                      className="h-5 w-5 text-blue-400"
                      viewBox="0 0 20 20"
                      fill="currentColor"
                    >
                      <path
                        fillRule="evenodd"
                        d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
                        clipRule="evenodd"
                      />
                    </svg>
                  </div>
                  <div className="ml-3">
                    <p className="text-sm text-blue-700">
                      <strong>Note:</strong> This is an AI-assisted analysis tool. All results should be
                      verified by a qualified medical professional. This system is not a substitute for
                      professional medical diagnosis.
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default BoneFractureDetection;
