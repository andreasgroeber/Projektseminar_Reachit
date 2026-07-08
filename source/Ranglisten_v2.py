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

# 4. Ausgabe der sortierten Ranglisten und deren Summen
print("PageRank Straight (normalized and sorted):")
print(df_straight_sorted[['Rank_Straight', 'Name', 'PageRank_Straight_Norm']])
print(f"\nSumme der PageRank_Straight_Norm: {df_straight_sorted['PageRank_Straight_Norm'].sum()}")

print("\nPageRank Weight (normalized and sorted):")
print(df_weight_sorted[['Rank_Weight', 'Name', 'PageRank_Weight_Norm']])
print(f"\nSumme der PageRank_Weight_Norm: {df_weight_sorted['PageRank_Weight_Norm'].sum()}")

# 5. Merge der beiden Ranglisten auf Basis des Knotennamens
df_merged = pd.merge(df_straight_sorted[['Name', 'PageRank_Straight_Norm', 'Rank_Straight']], 
                     df_weight_sorted[['Name', 'PageRank_Weight_Norm', 'Rank_Weight']], 
                     on='Name')

# 6. Berechne die Differenz der normalisierten Werte und deren Quadrate
df_merged['Value_Diff'] = df_merged['PageRank_Straight_Norm'] - df_merged['PageRank_Weight_Norm']
df_merged['Value_Diff_Squared'] = df_merged['Value_Diff'] ** 2

# Sortiere die Tabelle nach der quadratischen Differenz, größte Differenzen zuerst
df_sorted_by_diff = df_merged.sort_values(by='Value_Diff_Squared', ascending=False)

# 7. Ausgabe der finalen Tabelle und deren Summen
print("\nMerged Table with Value Differences:")
print(df_sorted_by_diff[['Name', 'Rank_Straight', 'Rank_Weight', 'PageRank_Straight_Norm', 
                         'PageRank_Weight_Norm', 'Value_Diff', 'Value_Diff_Squared']])
print(f"\nSumme der Value_Diff_Squared: {df_sorted_by_diff['Value_Diff_Squared'].sum()}")

# Limitierung auf die ersten 30 Knoten
top_k = 30
nodes = range(1, top_k + 1)  # Knoten als Indizes (1, 2, ..., 30)
rank_straight = df_sorted_by_diff['Rank_Straight'][:top_k]
rank_weight = df_sorted_by_diff['Rank_Weight'][:top_k]

# Erstelle den Plot
plt.figure(figsize=(12, 6))

# Zeichne vertikale Linien für die ersten 30 Knoten
for i, (straight, weight) in enumerate(zip(rank_straight, rank_weight), start=1):
    plt.plot([i, i], [straight, weight], color='gray', linestyle='--', linewidth=0.8)

# Punkte für PageRank Straight
plt.scatter(nodes, rank_straight, color='blue', label='PageRank Straight', zorder=5)

# Punkte für PageRank Weight
plt.scatter(nodes, rank_weight, color='orange', label='PageRank Weight', zorder=5)

# Hinzufügen von Labels und Titel
plt.title('Vergleich der Ranglistenwerte für die ersten 30 Knoten')
plt.xlabel('Knoten (Index)')
plt.ylabel('Ranglistenwert')
plt.xticks(nodes)  # Zeigt die Knoten-Indices auf der x-Achse an
plt.legend()
plt.grid(True)

# Plot anzeigen
plt.tight_layout()
plt.show()


