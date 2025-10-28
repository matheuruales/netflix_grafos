# netflix_graphs_from_dataset.py
# Improved Netflix-like graphs visualization from CSV dataset
# Requires: networkx, matplotlib, numpy

import csv
import itertools
from collections import defaultdict
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import matplotlib.colors as mcolors

# Configure matplotlib for better styling
plt.style.use('seaborn-v0_8')
plt.rcParams['font.family'] = 'DejaVu Sans'

DATA_DIR = Path("data")

# ---------- Color Themes ----------
NETFLIX_RED = '#E50914'
NETFLIX_BLACK = '#221F1F'
NETFLIX_GRAY = '#B81D24'
NETFLIX_WHITE = '#F5F5F1'

COLOR_SCHEMES = {
    'netflix': {
        'background': NETFLIX_BLACK,
        'node_user': '#0071EB',  # Netflix blue
        'node_title': NETFLIX_RED,
        'node_genre': '#E87C03',  # Orange
        'text': NETFLIX_WHITE,
        'edge': '#564D4D'
    },
    'modern': {
        'background': '#1a1a2e',
        'node_user': '#00b4d8',
        'node_title': '#e63946',
        'node_genre': '#ff9e00',
        'text': '#f1faee',
        'edge': '#457b9d'
    }
}

# ---------- Loaders (unchanged) ----------
def load_users(path: Path):
    users = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            users.append(row["user"].strip())
    return users

def load_titles(path: Path):
    title_meta = {}
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            title = row["title"].strip()
            year = int(row["year"])
            genres = set([g.strip() for g in row["genres"].split("|") if g.strip()])
            cast = set([c.strip() for c in row["cast"].split("|") if c.strip()])
            maturity = row["maturity"].strip()
            title_meta[title] = {"year": year, "genres": genres, "cast": cast, "maturity": maturity}
    return title_meta, list(title_meta.keys())

def load_watches(path: Path):
    watches = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            watches.append((row["user"].strip(), row["title"].strip(), int(row["rating"])))
    return watches

# ---------- Similarity (unchanged) ----------
def jaccard(a, b):
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0

# ---------- Build Graphs (unchanged) ----------
def build_user_title_graph(users, titles_list, watches):
    B = nx.Graph()
    B.add_nodes_from(users, bipartite="user", kind="user")
    B.add_nodes_from(titles_list, bipartite="title", kind="title")
    for user, title, rating in watches:
        B.add_edge(user, title, rating=rating)
    return B

def build_title_similarity_graph(title_meta, min_sim=0.25):
    G = nx.Graph()
    titles = list(title_meta.keys())
    G.add_nodes_from(titles)
    for a, b in itertools.combinations(titles, 2):
        A = title_meta[a]["genres"] | title_meta[a]["cast"]
        B = title_meta[b]["genres"] | title_meta[b]["cast"]
        sim = jaccard(A, B)
        if sim >= min_sim:
            G.add_edge(a, b, similarity=round(sim, 2))
    return G

def build_genre_cowatch_graph(watches, title_meta):
    user_genres = defaultdict(set)
    for u, title, _r in watches:
        user_genres[u] |= title_meta[title]["genres"]

    genres = sorted({g for meta in title_meta.values() for g in meta["genres"]})
    G = nx.Graph()
    G.add_nodes_from(genres)

    pair_count = defaultdict(int)
    for gset in user_genres.values():
        for g1, g2 in itertools.combinations(sorted(gset), 2):
            pair_count[(g1, g2)] += 1

    for (g1, g2), cnt in pair_count.items():
        if cnt > 0:
            G.add_edge(g1, g2, weight=cnt)
    return G

# ---------- Improved Plotting ----------
def draw_user_title_graph(B, theme='netflix'):
    colors = COLOR_SCHEMES[theme]
    
    fig, ax = plt.subplots(figsize=(16, 10))
    fig.patch.set_facecolor(colors['background'])
    ax.set_facecolor(colors['background'])
    
    users = [n for n, d in B.nodes(data=True) if d.get("kind") == "user"]
    titles = [n for n, d in B.nodes(data=True) if d.get("kind") == "title"]

    # Improved layout for bipartite graph
    pos = nx.bipartite_layout(B, users, align='vertical')
    
    # Adjust vertical spacing
    for node, (x, y) in pos.items():
        if node in users:
            pos[node] = (x, y * 0.8 - 0.4)
        else:
            pos[node] = (x, y * 0.8 + 0.4)

    # Draw nodes with different styles
    user_sizes = [300 + 100 * B.degree(user) for user in users]
    title_sizes = [400 + 150 * B.degree(title) for title in titles]
    
    nx.draw_networkx_nodes(B, pos, nodelist=users, 
                          node_color=colors['node_user'], 
                          node_shape='s', 
                          node_size=user_sizes, 
                          alpha=0.8,
                          edgecolors=colors['text'],
                          linewidths=1.5)
    
    nx.draw_networkx_nodes(B, pos, nodelist=titles, 
                          node_color=colors['node_title'], 
                          node_shape='o', 
                          node_size=title_sizes, 
                          alpha=0.8,
                          edgecolors=colors['text'],
                          linewidths=1.5)

    # Draw edges with gradient colors based on rating
    edges = list(B.edges(data=True))
    ratings = [data.get('rating', 3) for _, _, data in edges]
    
    # Create colormap for edges
    cmap = plt.cm.YlOrRd
    norm = plt.Normalize(min(ratings), max(ratings))
    edge_colors = [cmap(norm(r)) for r in ratings]
    widths = [1.0 + 2.0 * (r - min(ratings)) for r in ratings]
    
    nx.draw_networkx_edges(B, pos, edgelist=edges,
                          edge_color=edge_colors,
                          width=widths, 
                          alpha=0.6,
                          style='-')

    # Draw labels with better formatting
    label_pos = {k: (v[0], v[1] + 0.02) for k, v in pos.items()}
    nx.draw_networkx_labels(B, label_pos, 
                           font_size=8, 
                           font_weight='bold',
                           font_color=colors['text'])

    # Add colorbar for ratings
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    cbar = plt.colorbar(sm, ax=ax, shrink=0.8)
    cbar.set_label('Rating', color=colors['text'], fontsize=12, fontweight='bold')
    cbar.ax.yaxis.set_tick_params(color=colors['text'])
    cbar.outline.set_edgecolor(colors['text'])
    plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color=colors['text'])

    plt.title("User–Title Bipartite Network\n(Edge width/color = Rating)", 
              color=colors['text'], fontsize=16, fontweight='bold', pad=20)
    plt.axis('off')
    plt.tight_layout()
    plt.show()

def draw_title_similarity_graph(G, theme='netflix'):
    colors = COLOR_SCHEMES[theme]
    
    fig, ax = plt.subplots(figsize=(16, 12))
    fig.patch.set_facecolor(colors['background'])
    ax.set_facecolor(colors['background'])
    
    # Use spring layout with better parameters
    pos = nx.spring_layout(G, seed=42, k=2, iterations=100)
    
    # Node sizes based on degree
    degrees = dict(G.degree())
    node_sizes = [800 + 300 * degrees[node] for node in G.nodes()]
    
    # Edge properties
    similarities = [G.edges[e]["similarity"] for e in G.edges()]
    edge_widths = [1 + 6 * sim for sim in similarities]
    edge_alphas = [0.3 + 0.7 * sim for sim in similarities]
    
    # Draw edges with gradient
    edges = nx.draw_networkx_edges(G, pos, 
                                  width=edge_widths,
                                  edge_color=similarities,
                                  edge_cmap=plt.cm.plasma,
                                  alpha=0.7,
                                  edge_vmin=min(similarities),
                                  edge_vmax=max(similarities))
    
    # Draw nodes
    nx.draw_networkx_nodes(G, pos, 
                          node_size=node_sizes,
                          node_color=colors['node_title'],
                          alpha=0.9,
                          edgecolors=colors['text'],
                          linewidths=2)
    
    # Draw labels with halo effect
    for node, (x, y) in pos.items():
        ax.text(x, y, node, 
                fontsize=9, 
                ha='center', 
                va='center',
                fontweight='bold',
                color=colors['text'],
                bbox=dict(boxstyle='round,pad=0.3', 
                         facecolor=colors['background'], 
                         alpha=0.8,
                         edgecolor='none'))
    
    # Add colorbar for similarities
    if edges:
        cbar = plt.colorbar(edges, ax=ax, shrink=0.8)
        cbar.set_label('Similarity Score', color=colors['text'], fontsize=12, fontweight='bold')
        cbar.ax.yaxis.set_tick_params(color=colors['text'])
        plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color=colors['text'])

    plt.title("Title Similarity Network\n(Jaccard similarity on genres ∪ cast)", 
              color=colors['text'], fontsize=16, fontweight='bold', pad=20)
    plt.axis('off')
    plt.tight_layout()
    plt.show()

def draw_genre_cowatch_graph(G, theme='netflix'):
    colors = COLOR_SCHEMES[theme]
    
    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor(colors['background'])
    ax.set_facecolor(colors['background'])
    
    # Use circular layout for better genre visualization
    pos = nx.circular_layout(G)
    
    # Node and edge properties
    weights = [G.edges[e]["weight"] for e in G.edges()]
    node_sizes = [1200 + 500 * G.degree(node) for node in G.nodes()]
    
    # Normalize weights for visualization
    if weights:
        max_weight = max(weights)
        edge_widths = [1 + 8 * (w / max_weight) for w in weights]
        edge_alphas = [0.4 + 0.6 * (w / max_weight) for w in weights]
    else:
        edge_widths = [2] * len(G.edges())
        edge_alphas = [0.6] * len(G.edges())
    
    # Draw edges
    edges = nx.draw_networkx_edges(G, pos,
                                  width=edge_widths,
                                  edge_color=weights if weights else colors['edge'],
                                  edge_cmap=plt.cm.viridis,
                                  alpha=0.7,
                                  style='-')
    
    # Draw nodes
    nx.draw_networkx_nodes(G, pos,
                          node_size=node_sizes,
                          node_color=colors['node_genre'],
                          alpha=0.9,
                          edgecolors=colors['text'],
                          linewidths=2)
    
    # Draw labels
    nx.draw_networkx_labels(G, pos,
                           font_size=11,
                           font_weight='bold',
                           font_color=colors['text'])
    
    # Add edge labels for top connections
    if G.edges():
        top_edges = sorted(G.edges(data=True), 
                          key=lambda x: x[2]['weight'], 
                          reverse=True)[:len(G.edges())//3]
        
        edge_labels = {(u, v): f"{d['weight']} users" 
                      for u, v, d in top_edges}
        
        nx.draw_networkx_edge_labels(G, pos, edge_labels,
                                    font_size=8,
                                    font_color=colors['text'],
                                    bbox=dict(boxstyle='round,pad=0.2',
                                             facecolor=colors['background'],
                                             alpha=0.8,
                                             edgecolor='none'))
    
    # Add colorbar if there are weighted edges
    if edges and weights:
        cbar = plt.colorbar(edges, ax=ax, shrink=0.8)
        cbar.set_label('Number of Users', color=colors['text'], fontsize=12, fontweight='bold')
        cbar.ax.yaxis.set_tick_params(color=colors['text'])
        plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color=colors['text'])

    plt.title("Genre Co-Watch Network\n(Edge weight = number of users watching both genres)", 
              color=colors['text'], fontsize=14, fontweight='bold', pad=20)
    plt.axis('off')
    plt.tight_layout()
    plt.show()

# ---------- Enhanced Analytics ----------
def analytics_user_title(B):
    popularity = defaultdict(int)
    for u, t, data in B.edges(data=True):
        if B.nodes[u].get("kind") == "user":
            popularity[t] += data.get("rating", 0)
        else:
            popularity[u] += data.get("rating", 0)
    
    top = sorted(popularity.items(), key=lambda x: x[1], reverse=True)[:5]
    print("🎬 Top 5 Titles by Total Rating:")
    for i, (title, score) in enumerate(top, 1):
        print(f"   {i}. {title} — {score} points")

def analytics_title_similarity(G):
    deg = G.degree()
    top = sorted(deg, key=lambda x: x[1], reverse=True)[:5]
    print("🔗 Most Connected Titles (Similarity Degree):")
    for i, (t, k) in enumerate(top, 1):
        print(f"   {i}. {t} — {k} connections")

def analytics_genre_cowatch(G):
    if G.number_of_edges() == 0:
        print("❌ No genre co-watch edges found.")
        return
    
    top_pairs = sorted(G.edges(data=True), key=lambda e: e[2]["weight"], reverse=True)[:3]
    print("👥 Top Genre Co-Watch Pairs:")
    for i, (g1, g2, data) in enumerate(top_pairs, 1):
        print(f"   {i}. {g1} – {g2}: {data['weight']} users")

# ---------- Main ----------
if __name__ == "__main__":
    print("🎭 Loading Netflix-like dataset...")
    
    users = load_users(DATA_DIR / "users.csv")
    title_meta, titles_list = load_titles(DATA_DIR / "titles.csv")
    watches = load_watches(DATA_DIR / "watches.csv")

    print(f"✅ Loaded {len(users)} users, {len(titles_list)} titles, {len(watches)} watches")
    print("🔄 Building graphs...")

    B = build_user_title_graph(users, titles_list, watches)
    G_titles = build_title_similarity_graph(title_meta, min_sim=0.25)
    G_genres = build_genre_cowatch_graph(watches, title_meta)

    print("\n" + "="*50)
    print("📊 GRAPH ANALYTICS")
    print("="*50)
    
    analytics_user_title(B)
    print()
    analytics_title_similarity(G_titles)
    print()
    analytics_genre_cowatch(G_genres)

    print("\n" + "="*50)
    print("🎨 GENERATING VISUALIZATIONS")
    print("="*50)
    
    # Choose theme: 'netflix' or 'modern'
    theme = 'netflix'
    
    draw_user_title_graph(B, theme=theme)
    draw_title_similarity_graph(G_titles, theme=theme)
    draw_genre_cowatch_graph(G_genres, theme=theme)