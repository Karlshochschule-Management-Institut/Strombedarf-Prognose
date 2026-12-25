from datetime import timedelta
from pathlib import Path

from feast import Entity, FeatureView, Field, FileSource, ValueType
from feast.types import Float64


#  Entity region, the features hang on it, its key is the column region_id with "DE"
region = Entity(
    name="region",
    join_keys=["region_id"],
    value_type=ValueType.STRING,
    description="Deutschland, an dem die stündliche Netzlast hängt",
)

# Source, where Feast reads the features, strom_features.parquet with the time in event_timestamp
quelle = FileSource(
    name="strom_features_quelle",
    path=str(Path(__file__).resolve().parent.parent / "strom_features.parquet"),
    timestamp_field="event_timestamp",
)

# Feature View, the three lag features of the region from quelle, valid for 2 hours
strom_merkmale = FeatureView(
    name="strom_merkmale",
    entities=[region],
    ttl=timedelta(hours=2),
    schema=[
        Field(name="last_vor_2_tagen", dtype=Float64, description="Netzlast in MWh, 48 Stunden vor der Zielstunde"),
        Field(name="last_vor_1_woche", dtype=Float64, description="Netzlast in MWh, 168 Stunden vor der Zielstunde"),
        Field(
            name="temperatur_vorstunde", dtype=Float64, description="Mittlere Temperatur der Stunde vor der Zielstunde"
        ),
    ],
    source=quelle,
    online=True,  # Feast can serve these values live
    tags={"team": "strom", "aktualisierung": "stündlich"},
)
