import pandas as pd

# 1. Lade die CSV-Datei in ein DataFrame
file_path = "Dresden_Knoten_advanced.csv"
df = pd.read_csv(file_path)

# Sortiere nach PageRank_Straight
df_straight_sorted = df[['Name', 'PageRank_Straight']].sort_values(by='PageRank_Straight', ascending=False).reset_index(drop=True)
df_straight_sorted['Rank_Straight'] = df_straight_sorted.index + 1  # Rang beginnen bei 1

# Sortiere nach PageRank_Weight
df_weight_sorted = df[['Name', 'PageRank_Weight']].sort_values(by='PageRank_Weight', ascending=False).reset_index(drop=True)
df_weight_sorted['Rank_Weight'] = df_weight_sorted.index + 1  # Rang beginnen bei 1

# Merge der beiden Ranglisten auf Basis des Knotennamens
df_merged = pd.merge(df_straight_sorted[['Name', 'Rank_Straight']], 
                     df_weight_sorted[['Name', 'Rank_Weight']], 
                     on='Name')

# Berechne die Differenz der Ränge
df_merged['Rank_Diff'] = df_merged['Rank_Straight'] - df_merged['Rank_Weight']

# ---------------------------
# 2. Erstelle die Tabellen
# ---------------------------

# Rangdifferenzen - Größte positive und größte negative Differenzen
top_5_diff = df_merged.sort_values(by='Rank_Diff', ascending=False).head(5)  # Größte positive Differenzen
bottom_5_diff = df_merged.sort_values(by='Rank_Diff', ascending=True).head(5)  # Größte negative Differenzen

# ---------------------------
# 3. Ausgabe der Tabellen
# ---------------------------

print("PageRank Straight (complete):")
print(df_straight_sorted[['Rank_Straight', 'Name', 'PageRank_Straight']])

print("\nPageRank Weight (complete):")
print(df_weight_sorted[['Rank_Weight', 'Name', 'PageRank_Weight']])

print("\nRangdifferenzen - Größte positive Differenzen:")
print(top_5_diff[['Name', 'Rank_Straight', 'Rank_Weight', 'Rank_Diff']])

print("\nRangdifferenzen - Größte negative Differenzen:")
print(bottom_5_diff[['Name', 'Rank_Straight', 'Rank_Weight', 'Rank_Diff']])
