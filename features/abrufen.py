import statistics
import time
import warnings
from datetime import datetime, timezone

warnings.filterwarnings("ignore", category=DeprecationWarning)
from feast import FeatureStore

FEATURES = [
    "strom_merkmale:last_vor_2_tagen",
    "strom_merkmale:last_vor_1_woche",
    "strom_merkmale:temperatur_vorstunde",
]

# Fetch once, print with Stand
if __name__ == "__main__":
    store = FeatureStore(repo_path="features/feature_repo")
    antwort = store.get_online_features(features=FEATURES, entity_rows=[{"region_id": "DE"}]).to_dict(
        include_event_timestamps=True
    )

    werte = {k.split(":")[-1]: round(antwort[k.split(":")[-1]][0], 2) for k in FEATURES}
    stand = datetime.fromtimestamp(antwort["last_vor_2_tagen__ts"][0], tz=timezone.utc)
    print(f"Region DE, Stand {stand:%Y-%m-%d %H:%M}: {werte}")

    zeiten = []
    for _ in range(200):
        start = time.perf_counter()
        store.get_online_features(features=FEATURES, entity_rows=[{"region_id": "DE"}])
        zeiten.append((time.perf_counter() - start) * 1000)
    print(f"200 Abfragen für Region DE: Median {statistics.median(zeiten):.1f} ms, langsamste {max(zeiten):.1f} ms")
