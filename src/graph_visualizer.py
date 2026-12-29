
import networkx as nx
from pyvis.network import Network
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
GRAPH_FILE = BASE_DIR / "data/processed/graph/gst_knowledge_graph.graphml"
OUTPUT_FILE = BASE_DIR / "data/processed/graph/gst_interactive_graph.html"


def create_interactive_graph():

    if not GRAPH_FILE.exists():
        raise FileNotFoundError("GST knowledge graph file not found.")

    graph = nx.read_graphml(GRAPH_FILE)

    # Convert to undirected graph for community detection
    undirected_graph = nx.Graph(graph)

    # Detect communities using Louvain algorithm
    communities = nx.community.louvain_communities(
        undirected_graph,
        seed=42
    )

    community_map = {}

    for community_id, community in enumerate(communities):
        for node in community:
            community_map[node] = community_id

    net = Network(
        height="700px",
        width="100%",
        directed=True,
        bgcolor="#ffffff",
        font_color="#222222"
    )

    colors = {
        "Document": "#6366f1",
        "Chunk": "#22c55e",
        "GST_Reference": "#f59e0b",
        "GST_Section": "#ec4899"
    }

    for node, data in graph.nodes(data=True):

        node_type = data.get("node_type", "Unknown")
        community = community_map.get(node, -1)

        title = (
            f"ID: {node}<br>"
            f"Type: {node_type}<br>"
            f"Community: {community}<br>"
            f"Details: {data}"
        )

        net.add_node(
            node,
            label=str(node),
            title=title,
            color=colors.get(node_type, "#999999"),
            group=community,
            size=15 if node_type == "Document" else 8
        )

    for source, target, data in graph.edges(data=True):

        relation = data.get("relation", "RELATED")

        net.add_edge(
            source,
            target,
            title=relation,
            label=relation,
            arrows="to"
        )

    net.set_options("""
    {
      "physics": {
        "enabled": true,
        "solver": "forceAtlas2Based",
        "forceAtlas2Based": {
          "gravitationalConstant": -50,
          "centralGravity": 0.01,
          "springLength": 100,
          "springConstant": 0.08
        },
        "stabilization": {
          "iterations": 150
        }
      },
      "interaction": {
        "hover": true,
        "navigationButtons": true,
        "keyboard": true
      },
      "edges": {
        "smooth": {
          "type": "dynamic"
        },
        "font": {
          "size": 9
        }
      }
    }
    """)

    net.save_graph(str(OUTPUT_FILE))

    return {
        "graph": graph,
        "communities": communities,
        "output_file": OUTPUT_FILE
    }


if __name__ == "__main__":

    result = create_interactive_graph()

    graph = result["graph"]

    print("GST KNOWLEDGE GRAPH VISUALIZATION")
    print("=" * 40)
    print("Total nodes:", graph.number_of_nodes())
    print("Total relationships:", graph.number_of_edges())
    print("Communities detected:", len(result["communities"]))
    print("Saved:", result["output_file"])
