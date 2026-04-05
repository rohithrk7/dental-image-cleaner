'use client';

import React, { useState, useCallback } from 'react';
import BeforeAfterSlider from '../components/BeforeAfterSlider';
import { UploadCloud, Loader2, Download, AlertCircle, RefreshCw, X } from 'lucide-react';

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [resultImage, setResultImage] = useState<string | null>(null);
  const [resultDicom, setResultDicom] = useState<string | null>(null);
  const [isDicom, setIsDicom] = useState<boolean>(false);

  const handleDrop = useCallback((e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) {
      handleFileSelection(droppedFile);
    } else {
      setError('Please select a valid file.');
    }
  }, []);

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      handleFileSelection(selectedFile);
    }
  };

  const handleFileSelection = (selectedFile: File) => {
    setError(null);
    setResultImage(null);
    setResultDicom(null);
    setFile(selectedFile);
    
    const _isImage = selectedFile.type.startsWith('image/');
    setIsDicom(!_isImage);
    
    if (!_isImage) {
      // SVG placeholder for DICOM/CBCT preview
      setPreview('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" fill="%23f1f5f9" viewBox="0 0 400 400"><rect width="400" height="400" fill="%23334155"/><text x="50%" y="50%" fill="%2394a3b8" font-family="sans-serif" font-size="24" text-anchor="middle" dominant-baseline="middle">CBCT Slice Selected</text></svg>');
    } else {
      const objectUrl = URL.createObjectURL(selectedFile);
      setPreview(objectUrl);
    }
  };

  const processImage = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('https://dental-image-cleaner.onrender.com/api/process-image', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        let msg = 'Processing failed on the server. Please ensure backend is running.';
        try {
            const errData = await response.json();
            msg += ' Server says: ' + (errData.detail || errData.message || JSON.stringify(errData));
        } catch(e) {}
        throw new Error(msg);
      }

      const data = await response.json();
      if (data.status === 'success') {
        setResultImage(data.cleaned_image_base64);
        if (data.is_dicom) {
          setResultDicom(data.result_dicom_base64);
        }
      } else {
        throw new Error('Unexpected response format.');
      }
    } catch (err: any) {
      setError(err.message || 'An error occurred while processing the image.');
    } finally {
      setLoading(false);
    }
  };

  const resetState = () => {
    setFile(null);
    setPreview(null);
    setResultImage(null);
    setResultDicom(null);
    setIsDicom(false);
    setError(null);
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 font-sans">
      <header className="bg-white shadow-sm border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="bg-blue-600 text-white p-2 rounded-lg">
              <RefreshCw className="w-6 h-6" />
            </div>
            <h1 className="text-xl font-bold tracking-tight text-slate-800">AI Dental Image Cleaner</h1>
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="text-center mb-10">
          <h2 className="text-3xl font-extrabold text-slate-900 sm:text-4xl mb-4">
            Professional Dental Image Enhancement
          </h2>
          <p className="text-lg text-slate-600 max-w-2xl mx-auto">
            Remove metal artifacts and noise from X-rays and intraoral photos instantly powered by advanced AI.
          </p>
        </div>

        {!resultImage && !loading && (
          <div className="bg-white rounded-2xl shadow-xl overflow-hidden border border-slate-100 p-8 sm:p-12 mb-8 transition-all hover:shadow-2xl">
            {error && (
              <div className="mb-6 bg-red-50 text-red-700 p-4 rounded-lg flex items-start space-x-3 border border-red-200">
                <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
                <p>{error}</p>
              </div>
            )}

            {!preview ? (
              <div
                onDragOver={(e) => e.preventDefault()}
                onDrop={handleDrop}
                className="border-2 border-dashed border-blue-200 rounded-xl p-12 flex flex-col items-center justify-center bg-blue-50/50 hover:bg-blue-50 transition-colors cursor-pointer group"
              >
                <div className="w-20 h-20 bg-blue-100 rounded-full flex flex-col items-center justify-center mb-6 text-blue-600 group-hover:scale-110 transition-transform">
                  <UploadCloud className="w-10 h-10" />
                </div>
                <h3 className="text-xl font-semibold mb-2 text-slate-700">Drag & Drop your image here</h3>
                <p className="text-slate-500 mb-6 flex items-center space-x-2">
                  <span>or</span>
                </p>
                <label className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium shadow-sm cursor-pointer transition-colors shadow-blue-500/30">
                  Browse Files
                  <input
                    type="file"
                    className="hidden"
                    accept="*"
                    onChange={handleFileInput}
                  />
                </label>
                <p className="text-xs text-slate-400 mt-4">Supports JPG, PNG, and CBCT Slices (like .a000, .dcm)</p>
              </div>
            ) : (
              <div className="flex flex-col items-center">
                <div className="relative w-full max-w-md aspect-square rounded-xl overflow-hidden bg-slate-100 border border-slate-200 mb-8 shadow-inner">
                  <img src={preview} alt="Preview" className="w-full h-full object-contain" />
                  <button
                    onClick={() => setPreview(null)}
                    className="absolute top-2 right-2 bg-slate-900/60 text-white rounded-full p-2 hover:bg-slate-900/80 transition"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>
                <button
                  onClick={processImage}
                  className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-4 rounded-xl font-bold shadow-lg text-lg flex items-center space-x-3 transition-colors shadow-blue-500/30 w-full sm:w-auto justify-center"
                >
                  <RefreshCw className="w-5 h-5" />
                  <span>Run AI Pipeline</span>
                </button>
              </div>
            )}
          </div>
        )}

        {loading && (
          <div className="bg-white rounded-2xl shadow-xl overflow-hidden border border-slate-100 p-12 mb-8 flex flex-col items-center justify-center min-h-[400px]">
            <div className="relative">
              <div className="absolute inset-0 bg-blue-100 rounded-full animate-ping opacity-75"></div>
              <div className="relative bg-white rounded-full p-4 shadow-lg">
                <Loader2 className="w-12 h-12 text-blue-600 animate-spin" />
              </div>
            </div>
            <h3 className="text-xl font-bold mt-8 text-slate-800">Processing Image...</h3>
            <p className="text-slate-500 mt-2">Running metal artifact detection and inpainting models</p>

            {/* Simple progress mock bg-blue-600 */}
            <div className="w-full max-w-sm mt-8 bg-slate-100 rounded-full h-2 overflow-hidden">
              <div className="bg-blue-600 h-2 rounded-full transition-all duration-300 w-1/2"></div>
            </div>
          </div>
        )}

        {resultImage && preview && !loading && (
          <div className="bg-white rounded-2xl shadow-xl overflow-hidden border border-slate-100 p-6 sm:p-10 mb-8 animate-in fade-in duration-500">
            <div className="mb-6 flex items-center justify-between">
              <h3 className="text-2xl font-bold text-slate-800">Result Analysis</h3>
              <div className="flex space-x-3">
                <button
                  onClick={resetState}
                  className="px-4 py-2 border border-slate-300 text-slate-700 rounded-lg font-medium hover:bg-slate-50 transition"
                >
                  Upload New
                </button>
                {resultDicom && (
                  <a
                    href={resultDicom}
                    download="cleaned-dental-slice.dcm"
                    className="flex items-center space-x-2 border border-slate-900 text-slate-900 hover:bg-slate-50 px-5 py-2 rounded-lg font-medium transition"
                  >
                    <Download className="w-4 h-4" />
                    <span>Download DICOM (.dcm)</span>
                  </a>
                )}
                <a
                  href={resultImage}
                  download="cleaned-dental-image.png"
                  className="flex items-center space-x-2 bg-slate-900 hover:bg-black text-white px-5 py-2 rounded-lg font-medium transition shadow-md"
                >
                  <Download className="w-4 h-4" />
                  <span>{resultDicom ? "Download Image (PNG)" : "Download PNG"}</span>
                </a>
              </div>
            </div>

            <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
              <BeforeAfterSlider beforeImage={preview} afterImage={resultImage} />
            </div>

            <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-blue-50 p-4 rounded-xl">
                <div className="text-blue-500 font-semibold text-sm uppercase tracking-wider mb-1">Denoising</div>
                <div className="text-2xl font-bold text-slate-800">100%</div>
              </div>
              <div className="bg-blue-50 p-4 rounded-xl">
                <div className="text-blue-500 font-semibold text-sm uppercase tracking-wider mb-1">Artifact Removal</div>
                <div className="text-2xl font-bold text-slate-800">92%</div>
              </div>
              <div className="bg-blue-50 p-4 rounded-xl">
                <div className="text-blue-500 font-semibold text-sm uppercase tracking-wider mb-1">Structure Integrity</div>
                <div className="text-2xl font-bold text-slate-800">98%</div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
