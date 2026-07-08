import folium
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors  # Import für rgb2hex
import osmnx as ox
import networkx as nx

# CSV-Dateien einlesen
df_nodes = pd.read_csv('Pagerank_own.csv')  # Knoten mit PageRank und Koordinaten
df_edges = pd.read_csv('Dresden_Kanten_Korregiert.csv')  # Kanten mit Quelle, Ziel und Gewicht

# Normalisieren der Werte für eine ordentliche Skalierung der Farben
min_pagerank_straight = df_nodes['PageRank_Straight'].min()
max_pagerank_straight = df_nodes['PageRank_Straight'].max()
min_pagerank_weight = df_nodes['PageRank_Weight'].min()
max_pagerank_weight = df_nodes['PageRank_Weight'].max()

# Berechnung der Differenz der beiden PageRank-Werte
df_nodes['PageRank_Difference'] = df_nodes['PageRank_Straight'] - df_nodes['PageRank_Weight']

# Karte auf Dresden zentrieren
# m = folium.Map(location=[51.05, 13.73], zoom_start=12)

# updated version to resolve 403 errors
m = folium.Map(
    location=[51.05, 13.73],
    zoom_start=12,
    tiles=None)

# FeatureGroups für 'straight', 'weight', 'difference' Knoten und 'edges'
straight_group = folium.FeatureGroup(name='PageRank Straight')
weight_group = folium.FeatureGroup(name='PageRank Weight')
difference_group = folium.FeatureGroup(name='PageRank Difference')
edges_group = folium.FeatureGroup(name='Edges')

# Funktion für Farbzuordnung
def get_color(value, min_value, max_value, cmap_name='RdYlBu_r'):
    norm = plt.Normalize(vmin=min_value, vmax=max_value)
    cmap = plt.get_cmap(cmap_name)  # Farbpalette (umkehrbar)
    rgba_color = cmap(norm(value))
    hex_color = matplotlib.colors.rgb2hex(rgba_color[:3])  # Umwandlung in Hex-Farbe
    return hex_color

# Knoten hinzufügen für 'straight' PageRank
for _, row in df_nodes.iterrows():
    color_straight = get_color(row['PageRank_Straight'], min_pagerank_straight, max_pagerank_straight)
    folium.CircleMarker(
        location=[row['Latitude'], row['Longitude']],
        radius=6,  # Radius des Markers
        color=color_straight,
        fill=True,
        fill_opacity=0.6,
        popup=f"{row['Name']}<br>PageRank Straight: {row['PageRank_Straight']}",
    ).add_to(straight_group)

# Knoten hinzufügen für 'weight' PageRank
for _, row in df_nodes.iterrows():
    color_weight = get_color(row['PageRank_Weight'], min_pagerank_weight, max_pagerank_weight)
    folium.CircleMarker(
        location=[row['Latitude'], row['Longitude']],
        radius=6,  # Radius des Markers
        color=color_weight,
        fill=True,
        fill_opacity=0.6,
        popup=f"{row['Name']}<br>PageRank Weight: {row['PageRank_Weight']}",
    ).add_to(weight_group)

# Knoten hinzufügen für die Differenz (PageRank_Straight - PageRank_Weight)
# Unterschied von blau bis rot (blau für negative Differenz, rot für positive Differenz)
for _, row in df_nodes.iterrows():
    color_difference = get_color(row['PageRank_Difference'], df_nodes['PageRank_Difference'].min(), df_nodes['PageRank_Difference'].max(), 'coolwarm')
    folium.CircleMarker(
        location=[row['Latitude'], row['Longitude']],
        radius=6,  # Radius des Markers
        color=color_difference,
        fill=True,
        fill_opacity=0.6,
        popup=f"{row['Name']}<br>PageRank Difference: {row['PageRank_Difference']}",
    ).add_to(difference_group)

# Funktion zum Hinzufügen der Kanten (Linien)
def add_edge_line(source_lat, source_lon, target_lat, target_lon):
    folium.PolyLine(
        locations=[[source_lat, source_lon], [target_lat, target_lon]],  # Koordinaten der Linie
        color="black",  # Alle Linien schwarz
        weight=1,  # Dünnere Linie (1 Pixel)
        opacity=0.7
    ).add_to(edges_group)

# Karte des Straßennetzwerks von OpenStreetMap extrahieren (Dresden)
place_name = "Dresden, Germany"
graph = ox.graph_from_place(place_name, network_type='all')

# Funktion zum Berechnen des besten Straßenpfads
def get_route_on_road(source_coords, target_coords):
    source_node = ox.distance.nearest_nodes(graph, X=source_coords[1], Y=source_coords[0])
    target_node = ox.distance.nearest_nodes(graph, X=target_coords[1], Y=target_coords[0])
    route = nx.shortest_path(graph, source_node, target_node, weight='length')
    route_coords = [(graph.nodes[node]['y'], graph.nodes[node]['x']) for node in route]
    return route_coords

# Kanten hinzufügen, aber diesmal auf Straßen basierend
for _, row in df_edges.iterrows():
    source_node = row['Source_Node'].replace('"', '')
    target_node = row['Target_Node'].replace('"', '')
    
    # Holen der Koordinaten für Quell- und Zielknoten
    source_coords = df_nodes[df_nodes['Name'] == source_node][['Latitude', 'Longitude']].values[0]
    target_coords = df_nodes[df_nodes['Name'] == target_node][['Latitude', 'Longitude']].values[0]
    
    # Berechne den besten Straßenpfad
    route_coords = get_route_on_road(source_coords, target_coords)
    
    # Kanten hinzufügen (auf Straße basierend)
    folium.PolyLine(locations=route_coords, color='black', weight=1, opacity=0.7).add_to(edges_group)

# FeatureGroups zur Karte hinzufügen
straight_group.add_to(m)
weight_group.add_to(m)
difference_group.add_to(m)
edges_group.add_to(m)

# LayerControl hinzufügen (ermöglicht das Umschalten)
folium.LayerControl().add_to(m)

# Karte speichern
m.save("dresden_pagerank_comparison_map_with_roads_and_edges.html")
m
