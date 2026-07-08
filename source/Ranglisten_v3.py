import pandas as pd
import matplotlib.pyplot as plt

# 1. Lade die CSV-Datei in ein DataFrame
file_path = "Dresden_Knoten_advanced.csv"
df = pd.read_csv(file_path)

# 2. Normalisierung der PageRank-Werte
df['PageRank_Straight_Norm'] = df['PageRank_Straight'] / df['PageRank_Straight'].max()
df['PageRank_Weight_Norm'] = df['PageRank_Weight'] / df['PageRank_Weight'].max()

# 3. Sortiere nach den normalisierten PageRank-Werten (Ranglisten)
df_straight_sorted = df[['Name', 'PageRank_Straight_Norm']].sort_values(by='PageRank_Straight_Norm', ascending=False).reset_index(drop=True)
df_straight_sorted['Rank_Straight'] = df_straight_sorted.index + 1  # Rang beginnen bei 1

df_weight_sorted = df[['Name', 'PageRank_Weight_Norm']].sort_values(by='PageRank_Weight_Norm', ascending=False).reset_index(drop=True)
df_weight_sorted['Rank_Weight'] = df_weight_sorted.index + 1  # Rang beginnen bei 1

# 4. Merge der beiden Ranglisten auf Basis des Knotennamens
df_merged = pd.merge(df_straight_sorted[['Name', 'PageRank_Straight_Norm', 'Rank_Straight']], 
                     df_weight_sorted[['Name', 'PageRank_Weight_Norm', 'Rank_Weight']], 
                     on='Name')

# 5. Berechne die Differenz der Ranglisten
df_merged['Value_Diff'] = df_merged['Rank_Straight'] - df_merged['Rank_Weight']
df_merged['Total_Diff'] = abs(df_merged['Value_Diff'])  # Absolutwert der Differenz

# 6. Sortiere das DataFrame nach der Total_Diff von klein nach groß
df_sorted_by_diff = df_merged.sort_values(by='Total_Diff', ascending=True)

# 7. Ausgabe der finalen Tabelle mit den Rangdifferenzen
print("\nMerged Table with Total Rang Differences (sorted):")
print(df_sorted_by_diff[['Name', 'Rank_Straight', 'Rank_Weight', 'Total_Diff']])

# 8. Plot der Rangdifferenzen als Balken (nach Total_Diff sortiert)
nodes = range(1, len(df_sorted_by_diff) + 1)  # Alle Knoten anzeigen
total_diff_values = df_sorted_by_diff['Total_Diff'].values

# Erstelle den Plot
plt.figure(figsize=(12, 6))

# Fülle den Bereich unter den Balken mit einer Farbe (z.B. hellgrün)
plt.fill_between(nodes, 0, total_diff_values, color='lightgreen', alpha=0.3)

# Zeichne Balken für die Gesamtdifferenz
for i, diff in enumerate(total_diff_values, start=1):
    # Bestimme die Farbe der Balken: Helle Farben für kleine Differenzen, dunkler für größere
    color = 'lightgreen'
    
    # Die y-Position ist die Gesamtdifferenz
    plt.bar(i, diff, color=color, width=0.8)

# Hinzufügen von Labels und Titel
plt.title('Gesamtdifferenzen der Ranglisten für alle Knoten (sortiert)')
plt.xlabel('Knoten (Index)')
plt.ylabel('Gesamtdifferenz der Ränge (Absolutwert)')
plt.xticks(nodes)  # Zeigt die Knoten-Indices auf der x-Achse an
plt.grid(True, axis='y', linestyle='--', alpha=0.7)

# Plot anzeigen
plt.tight_layout()
plt.show()
