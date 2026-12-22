import warnings
from datetime import datetime, timezone
import pandas as pd
import numpy as np
import redis
from feast import FeatureStore

warnings.filterwarnings("ignore", category=DeprecationWarning)

# Empty Redis, materialize up to JETZT
# JETZT = datetime(2025, 6, 2, 10, 30, tzinfo=timezone.utc)
JETZT = datetime(2026, 11, 2, 12, 30, tzinfo=timezone.utc)
TTL_PRUEFEN = False
FEATURES = [
    "strom_merkmale:last_vor_2_tagen",
    "strom_merkmale:last_vor_1_woche",
    "strom_merkmale:temperatur_vorstunde",
]
SPALTEN = [f.split(":")[1] for f in FEATURES]

store = FeatureStore(repo_path="features/feature_repo")

redis.Redis(host="redis").flushall()  # Online Store leeren
store.materialize(start_date=datetime(2024, 11, 11, tzinfo=timezone.utc), end_date=JETZT)

# Online values (app) with TTL check
online = pd.DataFrame(
    store.get_online_features(features=FEATURES, entity_rows=[{"region_id": "DE"}]).to_dict(
        include_event_timestamps=True
    )
)
online["stand"] = pd.to_datetime(online["last_vor_2_tagen__ts"], unit="s", utc=True)
if TTL_PRUEFEN:
    ttl = store.get_feature_view("strom_merkmale").ttl
    zu_alt = online["stand"] < JETZT - ttl
    online.loc[zu_alt, SPALTEN] = None
    print(f"ttl {ttl}: {zu_alt.sum()} Region online ohne gültigen Wert")

# Historical values (training)
historisch = store.get_historical_features(
    entity_df=pd.DataFrame({"region_id": ["DE"], "event_timestamp": [JETZT]}), features=FEATURES
).to_df()

v = online[["region_id", "stand"] + SPALTEN].merge(
    historisch[["region_id"] + SPALTEN], on="region_id", suffixes=("_online", "_training")
)
gleich = all(np.isclose(v[f"{s}_online"], v[f"{s}_training"], atol=1e-9, equal_nan=True).all() for s in SPALTEN)
print(f"Stand: {JETZT:%Y-%m-%d %H:%M}, {len(v)} Region")
print(v.to_string(index=False))
# print("gleich:", gleich)

leer_t = v.last_vor_2_tagen_training.isna()
leer_o = v.last_vor_2_tagen_online.isna()
gleich_zeile = np.all(
    [np.isclose(v[f"{s}_online"], v[f"{s}_training"], atol=1e-9, equal_nan=True) for s in SPALTEN], axis=0
)
nur_online = leer_t & ~leer_o
print(f"gleich:                          {(gleich_zeile & ~leer_t).sum()}")
print(f"online ein Wert, Training leer:  {nur_online.sum()}")
print(f"beide leer:                      {(leer_t & leer_o).sum()}")
print(f"sonst verschieden:               {(~gleich_zeile & ~nur_online).sum()}")
