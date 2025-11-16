import logging
from typing import List, Dict, Any
from backend.models.image_metadata import GraphNode, GraphEdge, Graph

logger = logging.getLogger(__name__)


class GraphBuilder:
    """Build graph structure from image similarities"""
    
    def __init__(self, similarity_threshold: float = 0.3):
        """
        Args:
            similarity_threshold: Minimum similarity score to create an edge (0-1)
        """
        self.similarity_threshold = similarity_threshold
        logger.info(f"Graph builder initialized (threshold={similarity_threshold})")
    
    def build_graph(self, db, vector_search, max_edges_per_node: int = 5) -> Graph:
        """
        Build complete graph from database and vector search
        
        Args:
            db: ImageDatabase instance
            vector_search: VectorSearchEngine instance
            max_edges_per_node: Maximum number of edges per node
        
        Returns:
            Graph object with nodes and edges
        """
        logger.info("Building graph...")
        
        # Get all images from database
        images = db.get_all_images()
        
        if not images:
            logger.warning("No images found in database")
            return Graph(nodes=[], edges=[])
        
        # Create nodes
        nodes = []
        for img in images:
            node = GraphNode(
                id=img['id'],
                label=img['filename'],
                thumbnail=img.get('thumbnail_path', ''),
                metadata={
                    'width': img.get('width'),
                    'height': img.get('height'),
                    'format': img.get('format'),
                    'ocr_text': img.get('ocr_text', '')[:100] if img.get('ocr_text') else '',  # First 100 chars
                    'created_at': img.get('created_at')
                }
            )
            nodes.append(node)
        
        logger.info(f"Created {len(nodes)} graph nodes")
        
        # Create edges based on similarities
        edges = []
        edge_set = set()  # To avoid duplicate edges
        
        for img in images:
            img_id = img['id']
            
            # Find similar images using vector search
            similar = vector_search.find_similar_images(
                img_id, 
                k=max_edges_per_node, 
                index_type="image"
            )
            
            # Create edges for similar images above threshold
            for similar_id, similarity in similar:
                if similarity >= self.similarity_threshold:
                    # Create edge key (sorted to avoid duplicates)
                    edge_key = tuple(sorted([img_id, similar_id]))
                    
                    if edge_key not in edge_set:
                        edge = GraphEdge(
                            source=img_id,
                            target=similar_id,
                            similarity=round(similarity, 3)
                        )
                        edges.append(edge)
                        edge_set.add(edge_key)
            
            # Update database with similar image IDs
            similar_ids = [sid for sid, _ in similar]
            db.update_similar_images(img_id, similar_ids)
        
        logger.info(f"Created {len(edges)} graph edges")
        
        graph = Graph(nodes=nodes, edges=edges)
        return graph
    
    def export_graph_json(self, graph: Graph, output_path: str = "data/graph.json"):
        """Export graph to JSON file"""
        import json
        from pathlib import Path
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        graph_data = {
            'nodes': [node.dict() for node in graph.nodes],
            'edges': [edge.dict() for edge in graph.edges]
        }
        
        with open(output_path, 'w') as f:
            json.dump(graph_data, f, indent=2)
        
        logger.info(f"Graph exported to {output_path}")
        return output_path
