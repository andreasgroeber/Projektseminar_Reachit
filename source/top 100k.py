import pandas as pd

# 1. Lade die CSV-Datei in ein DataFrame
# Ersetze den Pfad mit dem Pfad zu deiner CSV-Datei
file_path = "Dresden_Knoten_advanced.csv"
df = pd.read_csv(file_path)

# Sortiere nach PageRank_Straight und PageRank_Weight
df_straight_sorted = df[['Name', 'PageRank_Straight']].sort_values(by='PageRank_Straight', ascending=False).reset_index(drop=True)
df_straight_sorted['Rank_Straight'] = df_straight_sorted.index + 1  # Rang beginnen bei 1

df_weight_sorted = df[['Name', 'PageRank_Weight']].sort_values(by='PageRank_Weight', ascending=False).reset_index(drop=True)
df_weight_sorted['Rank_Weight'] = df_weight_sorted.index + 1  # Rang beginnen bei 1

# Beschränke die Daten auf die Top 100 Knoten (Wenn weniger als 100, wird die gesamte Liste verwendet)
df_straight_top_100 = df_straight_sorted.head(100)
df_weight_top_100 = df_weight_sorted.head(100)

# Finde die Knoten, die in beiden Top 100 Listen sind
df_common_top_100 = pd.merge(df_straight_top_100[['Name', 'Rank_Straight']], 
                              df_weight_top_100[['Name', 'Rank_Weight']], 
                              on='Name')

# Berechne die Differenz der Ränge
df_common_top_100['Rank_Diff'] = df_common_top_100['Rank_Straight'] - df_common_top_100['Rank_Weight']

# Sortiere die Tabelle nach der Rangdifferenz, wobei die größten positiven Werte zuerst kommen
df_sorted_by_diff = df_common_top_100.sort_values(by='Rank_Diff', ascending=False)

# Ausgabe der finalen Tabelle
print(df_sorted_by_diff[['Name', 'Rank_Straight', 'Rank_Weight', 'Rank_Diff']])