import pandas as pd
from feast import FeatureStore

# Open the feature store in feature_repo
store = FeatureStore(repo_path="feature_repo")

# Table of key and time, region DE at three moments in UTC,
# for which Feast looks up the features.
entity_df = pd.DataFrame(
    {
        "region_id": ["DE", "DE", "DE"],
        "event_timestamp": pd.to_datetime(["2024-11-20 08:00", "2024-12-01 12:00", "2025-01-15 18:00"], utc=True),
    }
)

# Three features to fetch
FEATURES = [
    "strom_merkmale:last_vor_2_tagen",
    "strom_merkmale:last_vor_1_woche",
    "strom_merkmale:temperatur_vorstunde",
]

# Ask Feast for the features at those times,
df = store.get_historical_features(entity_df=entity_df, features=FEATURES).to_df()
print(df.to_string(index=False))
