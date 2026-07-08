import pandas as pd
import folium
import matplotlib.pyplot as plt
import matplotlib.colors  # Für rgb2hex
import re

# Funktion zur Extraktion der Koordinaten aus der Location-Spalte
def extract_coordinates(location_str):
    match = re.search(r"point\(\{.*?x:(.*?), y:(.*?)\}\)", location_str)
    if match:
        longitude = float(match.group(1))
        latitude = float(match.group(2))
        return latitude, longitude
    return None, None

# CSV-Dateien einlesen
df_nodes = pd.read_csv('Dresden_Knoten_advanced.csv')  # Datei mit Knoten
df_edges = pd.read_csv('Dresden_Kanten_basic.csv')  # Datei mit Kanten

# Extrahiere Latitude und Longitude und füge sie dem DataFrame hinzu
df_nodes['Latitude'], df_nodes['Longitude'] = zip(*df_nodes['Location'].apply(extract_coordinates))

# Entferne die Location-Spalte, falls sie nicht mehr benötigt wird
df_nodes.drop(columns=['Location'], inplace=True)

# Berechnung der Differenz der beiden PageRank-Werte
df_nodes['PageRank_Difference'] = df_nodes['PageRank_Weight'] - df_nodes['PageRank_Straight']

# Werte normalisieren
min_pagerank_straight = df_nodes['PageRank_Straight'].min()
max_pagerank_straight = df_nodes['PageRank_Straight'].max()
min_pagerank_weight = df_nodes['PageRank_Weight'].min()
max_pagerank_weight = df_nodes['PageRank_Weight'].max()

# Karte auf Dresden zentrieren
# m = folium.Map(location=[51.05, 13.73], zoom_start=12)


# updated version to resolve 403 errors
m = folium.Map(
    location=[51.05, 13.73],
    zoom_start=12,
    tiles=None
)

folium.TileLayer(
    tiles="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
    attr="© OpenStreetMap contributors",
    name="OpenStreetMap"
).add_to(m)

# FeatureGroups erstellen
straight_group = folium.FeatureGroup(name='PageRank Straight')
weight_group = folium.FeatureGroup(name='PageRank Weight')
difference_group = folium.FeatureGroup(name='PageRank Difference')
edges_group = folium.FeatureGroup(name='Edges')

# Funktion für Farbzuordnung
def get_color(value, min_value, max_value, cmap_name='RdYlBu_r'):
    norm = plt.Normalize(vmin=min_value, vmax=max_value)
    cmap = plt.get_cmap(cmap_name)
    rgba_color = cmap(norm(value))
    hex_color = matplotlib.colors.rgb2hex(rgba_color[:3])  # Konvertiere RGB zu Hex
    return hex_color

# Knoten hinzufügen für 'straight' PageRank
for _, row in df_nodes.iterrows():
    color_straight = get_color(row['PageRank_Straight'], min_pagerank_straight, max_pagerank_straight)
    folium.CircleMarker(
        location=[row['Latitude'], row['Longitude']],
        radius=6,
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
        radius=6,
        color=color_weight,
        fill=True,
        fill_opacity=0.6,
        popup=f"{row['Name']}<br>PageRank Weight: {row['PageRank_Weight']}",
    ).add_to(weight_group)

# Knoten hinzufügen für die Differenz (PageRank_Straight - PageRank_Weight)
for _, row in df_nodes.iterrows():
    color_difference = get_color(row['PageRank_Difference'], df_nodes['PageRank_Difference'].min(), df_nodes['PageRank_Difference'].max(), 'coolwarm')
    folium.CircleMarker(
        location=[row['Latitude'], row['Longitude']],
        radius=6,
        color=color_difference,
        fill=True,
        fill_opacity=0.6,
        popup=f"{row['Name']}<br>PageRank Difference: {row['PageRank_Difference']}",
    ).add_to(difference_group)

# Funktion zum Hinzufügen von Kanten (Linien)
def add_edge_line(source_lat, source_lon, target_lat, target_lon):
    folium.PolyLine(
        locations=[[source_lat, source_lon], [target_lat, target_lon]],
        color="black",
        weight=1,
        opacity=0.7
    ).add_to(edges_group)

# Kanten hinzufügen
for _, row in df_edges.iterrows():
    source_node = row['Source_Node'].replace('"', '')
    target_node = row['Target_Node'].replace('"', '')
    
    # Holen der Koordinaten für Quell- und Zielknoten
    try:
        source_coords = df_nodes[df_nodes['Name'] == source_node][['Latitude', 'Longitude']].values[0]
        target_coords = df_nodes[df_nodes['Name'] == target_node][['Latitude', 'Longitude']].values[0]
        
        # Kanten hinzufügen
        add_edge_line(source_coords[0], source_coords[1], target_coords[0], target_coords[1])
    except IndexError:
        # Knoten konnte nicht gefunden werden
        print(f"Fehler: Knoten {source_node} oder {target_node} existiert nicht.")

# FeatureGroups zur Karte hinzufügen
straight_group.add_to(m)
weight_group.add_to(m)
difference_group.add_to(m)
edges_group.add_to(m)

# LayerControl hinzufügen
folium.LayerControl().add_to(m)

# Karte speichern
m.save("dresden_pagerank_comparison_map_with_edges_black_lines.html")
print("Karte erfolgreich gespeichert!")
m
