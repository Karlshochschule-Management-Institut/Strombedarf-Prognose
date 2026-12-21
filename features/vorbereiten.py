import pandas as pd

# Read roh.parquet
roh = pd.read_parquet("../team/daten/roh.parquet")

# Take last_mwh, shift it down by 48 rows save the result as a new column
roh["last_vor_2_tagen"] = roh["last_mwh"].shift(48)

# Take last_mwh, shift it down by 168 rows save the result as a new column
roh["last_vor_1_woche"] = roh["last_mwh"].shift(168)

# Take temperatur, shift it down by 1 row (1 hour), save the result as a new column temperatur_vorstunde
roh["temperatur_vorstunde"] = roh["temperatur"].shift(1)

# Which region each row belongs to
roh["region_id"] = "DE"

# Copy the time from the index into a new column event_timestamp
roh["event_timestamp"] = roh.index

# Drop the rows without history (with empty lag values), keep only the five columns Feast needs
ergebnis = roh.dropna()[
    ["region_id", "event_timestamp", "last_vor_2_tagen", "last_vor_1_woche", "temperatur_vorstunde"]
]
ergebnis.to_parquet("strom_features.parquet", index=False)

print(ergebnis.head())
print(len(ergebnis), "Zeilen")
