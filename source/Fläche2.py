import pandas as pd
import plotly.graph_objects as go

# CSV-Datei einlesen
df = pd.read_csv("Dresden_Knoten_Brueckenvgl.csv")

# Berechnen der Ranglisten für jede der PageRank-Spalten
df['Rank_Weight'] = df['PageRank_Weight'].rank(ascending=False)
df['Rank_Carola'] = df['PageRank_ohne_Carola'].rank(ascending=False)
df['Rank_Waldschl'] = df['PageRank_ohne_Waldschl'].rank(ascending=False)
df['Rank_Albert'] = df['PageRank_ohne_Albert'].rank(ascending=False)

# Berechnen der Differenzen der Ranglisten
df['Diff_Carola'] = abs(df['Rank_Carola'] - df['Rank_Weight']).fillna(0)
df['Diff_Waldschl'] = abs(df['Rank_Waldschl'] - df['Rank_Weight']).fillna(0)
df['Diff_Albert'] = abs(df['Rank_Albert'] - df['Rank_Weight']).fillna(0)

# Prozentuale Anteile berechnen
df['Total_Diff'] = df[['Diff_Carola', 'Diff_Waldschl', 'Diff_Albert']].sum(axis=1)
df['Total_Diff'] = df['Total_Diff'].replace(0, 1e-6)  # Sicherstellen, dass Total_Diff nie 0 ist

df['Percent_Carola'] = df['Diff_Carola'] / df['Total_Diff']
df['Percent_Waldschl'] = df['Diff_Waldschl'] / df['Total_Diff']
df['Percent_Albert'] = df['Diff_Albert'] / df['Total_Diff']

# Verwendung der Knotennamen für die X-Achse
x_values = df['Node_Name']  # Annahme: Die Spalte mit Knotennamen heißt "Node_Name"
spaced_x_values = [val for val in x_values for _ in (0, 1)]  # Lücken zwischen Balken

# Erstellen der gestapelten Balken mit mehr Abstand
fig = go.Figure()

fig.add_trace(go.Bar(
    name='Carola',
    x=spaced_x_values,
    y=[v for pair in zip(df['Percent_Carola'], [None] * len(df)) for v in pair],
    marker_color='red',
    text=[v for pair in zip(df['Diff_Carola'].round(2).astype(str), [""] * len(df)) for v in pair],
    textposition='inside',
    hovertemplate='Carola: %{text}<extra></extra>'
))

fig.add_trace(go.Bar(
    name='Waldschlösschen',
    x=spaced_x_values,
    y=[v for pair in zip(df['Percent_Waldschl'], [None] * len(df)) for v in pair],
    marker_color='blue',
    text=[v for pair in zip(df['Diff_Waldschl'].round(2).astype(str), [""] * len(df)) for v in pair],
    textposition='inside',
    hovertemplate='Waldschlösschen: %{text}<extra></extra>'
))

fig.add_trace(go.Bar(
    name='Albert',
    x=spaced_x_values,
    y=[v for pair in zip(df['Percent_Albert'], [None] * len(df)) for v in pair],
    marker_color='green',
    text=[v for pair in zip(df['Diff_Albert'].round(2).astype(str), [""] * len(df)) for v in pair],
    textposition='inside',
    hovertemplate='Albert: %{text}<extra></extra>'
))

# Layout-Optionen für Scrollen und Darstellung
fig.update_layout(
    title="Prozentuale Differenz der Ranglisten zu PageRank_Weight Mit Knotennamen",
    xaxis=dict(title='Knoten', tickangle=45, automargin=True),
    yaxis=dict(title='Prozentuale Differenz', tickformat='.0%', range=[0, 1]),
    barmode='stack',
    width=16000,  # Breiter für mehr Abstand sichtbar
    height=800,
    bargap=0.3  # Abstand zwischen Balken erhöhen
)

fig.write_html("Brückenvergleich2.html")
fig.show()
