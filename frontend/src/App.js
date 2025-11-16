import { useState } from "react";
import "@/App.css";
import ImageUpload from './components/ImageUpload';
import Graph3D from './components/Graph3D';

function App() {
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleUploadSuccess = () => {
    // Trigger graph refresh after successful upload
    setRefreshTrigger(prev => prev + 1);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-gradient-to-r from-blue-600 to-purple-600 text-white py-6 shadow-lg">
        <div className="container mx-auto px-4">
          <h1 className="text-4xl font-bold mb-2">EYE - Image Ingestion & Graph System</h1>
          <p className="text-blue-100">
            Upload images to build an intelligent knowledge graph with OCR, embeddings, and visual similarity
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column - Upload */}
          <div className="lg:col-span-1">
            <ImageUpload onUploadSuccess={handleUploadSuccess} />
            
            {/* Info Panel */}
            <div className="mt-6 bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-bold text-gray-800 mb-3">Features</h3>
              <ul className="space-y-2 text-sm text-gray-600">
                <li className="flex items-start">
                  <span className="mr-2">🔍</span>
                  <span>Automatic OCR text extraction</span>
                </li>
                <li className="flex items-start">
                  <span className="mr-2">🧠</span>
                  <span>AI-powered embeddings (CLIP + SentenceTransformers)</span>
                </li>
                <li className="flex items-start">
                  <span className="mr-2">🔗</span>
                  <span>Similarity-based graph connections</span>
                </li>
                <li className="flex items-start">
                  <span className="mr-2">⚡</span>
                  <span>Duplicate detection via SHA256 + pHash</span>
                </li>
                <li className="flex items-start">
                  <span className="mr-2">🎯</span>
                  <span>Named entity recognition</span>
                </li>
                <li className="flex items-start">
                  <span className="mr-2">💾</span>
                  <span>SQLite storage + FAISS vector search</span>
                </li>
              </ul>
            </div>
          </div>

          {/* Right Column - Graph Visualization */}
          <div className="lg:col-span-2">
            <Graph3D refreshTrigger={refreshTrigger} />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-gray-800 text-gray-300 py-6 mt-12">
        <div className="container mx-auto px-4 text-center">
          <p className="text-sm">
            Part of the <strong>BRAIN</strong> project • Built with FastAPI, React, CLIP, and FAISS
          </p>
          <p className="text-xs mt-2 text-gray-500">
            Free-tier, CPU-only image ingestion system
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
