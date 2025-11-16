import React, { useEffect, useRef, useState } from 'react';
import ForceGraph3D from 'react-force-graph-3d';
import axios from 'axios';

const Graph3D = ({ refreshTrigger }) => {
  const [graphData, setGraphData] = useState({ nodes: [], links: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedNode, setSelectedNode] = useState(null);
  const graphRef = useRef();

  const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

  const fetchGraph = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await axios.get(`${backendUrl}/api/graph`);
      
      // Transform data for react-force-graph-3d
      const transformedData = {
        nodes: response.data.nodes.map(node => ({
          id: node.id,
          name: node.label,
          thumbnail: node.thumbnail,
          metadata: node.metadata,
        })),
        links: response.data.edges.map(edge => ({
          source: edge.source,
          target: edge.target,
          value: edge.similarity,
        })),
      };
      
      setGraphData(transformedData);
      setLoading(false);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGraph();
  }, [refreshTrigger]);

  const handleNodeClick = async (node) => {
    try {
      const response = await axios.get(`${backendUrl}/api/node/${node.id}`);
      setSelectedNode(response.data);
    } catch (err) {
      console.error('Failed to fetch node details:', err);
    }
  };

  const closeModal = () => {
    setSelectedNode(null);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96 bg-gray-100 rounded-lg" data-testid="graph-loading">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Building graph visualization...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg" data-testid="graph-error">
        <strong>Error:</strong> {error}
        <button 
          onClick={fetchGraph}
          className="ml-4 bg-red-600 text-white px-3 py-1 rounded hover:bg-red-700"
        >
          Retry
        </button>
      </div>
    );
  }

  if (graphData.nodes.length === 0) {
    return (
      <div className="bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-3 rounded-lg" data-testid="graph-empty">
        <p>No images in the database yet. Upload some images to see the graph!</p>
      </div>
    );
  }

  return (
    <div className="relative" data-testid="graph-3d">
      <div className="bg-white p-4 rounded-lg shadow-md mb-4">
        <h2 className="text-2xl font-bold text-gray-800">Image Similarity Graph</h2>
        <p className="text-gray-600 mt-2">
          {graphData.nodes.length} images, {graphData.links.length} connections
        </p>
        <button 
          onClick={fetchGraph}
          className="mt-2 bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
          data-testid="refresh-graph-button"
        >
          Refresh Graph
        </button>
      </div>

      <div className="bg-black rounded-lg overflow-hidden" style={{ height: '600px' }}>
        <ForceGraph3D
          ref={graphRef}
          graphData={graphData}
          nodeLabel="name"
          nodeAutoColorBy="id"
          linkWidth={link => link.value * 2}
          linkOpacity={0.6}
          onNodeClick={handleNodeClick}
          nodeThreeObject={node => {
            // Create a sprite for the node with text
            const sprite = new window.THREE.Sprite(
              new window.THREE.SpriteMaterial({
                map: new window.THREE.CanvasTexture(
                  (() => {
                    const canvas = document.createElement('canvas');
                    const context = canvas.getContext('2d');
                    canvas.width = 128;
                    canvas.height = 128;
                    
                    context.beginPath();
                    context.arc(64, 64, 60, 0, 2 * Math.PI);
                    context.fillStyle = `hsl(${Math.random() * 360}, 70%, 60%)`;
                    context.fill();
                    context.strokeStyle = 'white';
                    context.lineWidth = 3;
                    context.stroke();
                    
                    context.fillStyle = 'white';
                    context.font = 'bold 24px Arial';
                    context.textAlign = 'center';
                    context.textBaseline = 'middle';
                    const initials = node.name.substring(0, 2).toUpperCase();
                    context.fillText(initials, 64, 64);
                    
                    return canvas;
                  })()
                ),
              })
            );
            sprite.scale.set(12, 12);
            return sprite;
          }}
        />
      </div>

      {/* Node Details Modal */}
      {selectedNode && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50" onClick={closeModal}>
          <div className="bg-white rounded-lg p-6 max-w-2xl max-h-[80vh] overflow-y-auto" onClick={(e) => e.stopPropagation()} data-testid="node-details-modal">
            <div className="flex justify-between items-start mb-4">
              <h3 className="text-xl font-bold text-gray-800">{selectedNode.filename}</h3>
              <button 
                onClick={closeModal}
                className="text-gray-500 hover:text-gray-700 text-2xl"
                data-testid="close-modal-button"
              >
                ×
              </button>
            </div>

            <img 
              src={`${backendUrl}/api/thumbnail/${selectedNode.id}`}
              alt={selectedNode.filename}
              className="w-full max-h-64 object-contain mb-4 rounded"
            />

            <div className="space-y-2 text-sm">
              <p><strong>ID:</strong> {selectedNode.id}</p>
              <p><strong>Dimensions:</strong> {selectedNode.width} × {selectedNode.height}</p>
              <p><strong>Format:</strong> {selectedNode.format}</p>
              <p><strong>Size:</strong> {(selectedNode.size_bytes / 1024).toFixed(2)} KB</p>
              
              {selectedNode.ocr_text && (
                <div>
                  <strong>OCR Text:</strong>
                  <p className="bg-gray-100 p-2 rounded mt-1 max-h-32 overflow-y-auto">
                    {selectedNode.ocr_text}
                  </p>
                </div>
              )}
              
              {selectedNode.entities && selectedNode.entities.length > 0 && (
                <div>
                  <strong>Entities:</strong>
                  <div className="flex flex-wrap gap-2 mt-1">
                    {selectedNode.entities.map((entity, idx) => (
                      <span 
                        key={idx}
                        className="bg-blue-100 text-blue-800 px-2 py-1 rounded text-xs"
                      >
                        {entity.text} ({entity.label})
                      </span>
                    ))}
                  </div>
                </div>
              )}
              
              {selectedNode.similar_images && selectedNode.similar_images.length > 0 && (
                <div>
                  <strong>Similar Images:</strong> {selectedNode.similar_images.length}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Graph3D;
