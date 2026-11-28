"""
GeoTourism - OSM import (Overpass API -> PostGIS table `place`)

Usage (from the project root):
    pip install requests psycopg2-binary python-dotenv
    python database/import/import_osm.py

Reads DB_PASSWORD from the environment or from the .env file.
The script can be run several times: already imported places are skipped
(unique index on source + source_id).
Data (c) OpenStreetMap contributors, ODbL licence.
"""

import os
import sys
from collections import Counter

import psycopg2
import requests
from psycopg2.extras import Json, execute_values

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # .env is optional, the variable can come from the shell

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------
DB = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5433")),   # host port of the Docker container
    "dbname": os.getenv("DB_NAME", "geotourism"),
    "user": os.getenv("DB_USER", "geotourism_user"),
    "password": os.environ.get("DB_PASSWORD"),
}

OVERPASS_URL = "https://overpass-api.de/api/interpreter"


OVERPASS_QUERY = """
[out:json][timeout:180][bbox:33.80,-7.15,34.25,-6.55];
(
  nwr["tourism"~"museum|gallery|attraction|hotel|guest_house|hostel"];
  nwr["historic"];
  nwr["amenity"~"restaurant|cafe|place_of_worship|theatre|cinema|arts_centre"];
  nwr["leisure"~"park|garden"];
  nwr["natural"="beach"];
  nwr["shop"="mall"];
);
out center tags;
"""

# Must match the bounding box of the CHECK constraint on place.location
LON_MIN, LAT_MIN, LON_MAX, LAT_MAX = -7.15, 33.80, -6.55, 34.25

# Tags that are copied into place.attributes (JSONB)
ATTRIBUTE_KEYS = [
    "tourism", "historic", "amenity", "leisure", "natural", "shop",
    "stars", "cuisine", "fee", "wheelchair", "internet_access",
    "religion", "denomination", "email",
]


# ----------------------------------------------------------------------------
# OSM tags -> category name (first match wins, edit freely)
# ----------------------------------------------------------------------------
def map_category(tags):
    tourism = tags.get("tourism")
    amenity = tags.get("amenity")
    leisure = tags.get("leisure")

    if tourism in ("museum", "gallery"):
        return "Museums"
    if tourism in ("hotel", "guest_house", "hostel"):
        return "Hotels"
    if "historic" in tags:
        return "Historical Sites"
    if amenity == "place_of_worship":
        return "Religious Sites"
    if amenity in ("restaurant", "cafe"):
        return "Restaurants"
    if amenity in ("theatre", "arts_centre"):
        return "Cultural Centers"
    if amenity == "cinema":
        return "Entertainment"
    if leisure in ("park", "garden"):
        return "Parks"
    if tags.get("natural") == "beach":
        return "Beaches"
    if tags.get("shop") == "mall":
        return "Shopping Centers"
    if tourism == "attraction":
        return "Historical Sites"
    return None


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def cut(value, size):
    """Trim text to the column size (None stays None)."""
    if value is None:
        return None
    value = str(value).strip()
    return value[:size] if value else None


def get_coordinates(element):
    """Node -> lat/lon, way/relation -> center."""
    if element["type"] == "node":
        return element.get("lon"), element.get("lat")
    center = element.get("center") or {}
    return center.get("lon"), center.get("lat")


def build_address(tags):
    street = " ".join(
        p for p in (tags.get("addr:housenumber"), tags.get("addr:street")) if p
    )
    parts = [p for p in (street, tags.get("addr:postcode"), tags.get("addr:city")) if p]
    return cut(", ".join(parts), 255)


def fetch_overpass():
    print("Requesting Overpass API (can take up to a minute)...")
    response = requests.post(
        OVERPASS_URL,
        data={"data": OVERPASS_QUERY},
        headers={"User-Agent": "GeoTourism-academic-project/1.0"},
        timeout=240,
    )
    response.raise_for_status()
    elements = response.json().get("elements", [])
    print(f"Overpass returned {len(elements)} elements.")
    return elements


def build_rows(elements, category_ids):
    rows = {}
    skipped = Counter()

    for el in elements:
        tags = el.get("tags", {})

        name = cut(tags.get("name") or tags.get("name:fr") or tags.get("name:en"), 200)
        if not name:
            skipped["no name"] += 1
            continue

        category = map_category(tags)
        if category is None or category not in category_ids:
            skipped["no category"] += 1
            continue

        lon, lat = get_coordinates(el)
        if lon is None or lat is None:
            skipped["no coordinates"] += 1
            continue
        if not (LON_MIN <= lon <= LON_MAX and LAT_MIN <= lat <= LAT_MAX):
            skipped["outside study area"] += 1
            continue

        source_id = f"{el['type']}/{el['id']}"
        attributes = {k: tags[k] for k in ATTRIBUTE_KEYS if k in tags}

        rows[source_id] = (
            category_ids[category],
            name,
            cut(tags.get("name:ar"), 200),
            cut(tags.get("description"), 2000),
            build_address(tags),
            cut(tags.get("phone") or tags.get("contact:phone"), 30),
            cut(tags.get("website") or tags.get("contact:website"), 255),
            cut(tags.get("opening_hours"), 255),
            "openstreetmap",
            source_id,
            Json(attributes),
            lon,
            lat,
        )
    return list(rows.values()), skipped


INSERT_SQL = """
INSERT INTO place (
    category_id, name, name_ar, description, address, phone, website,
    opening_hours, source, source_id, attributes, location
) VALUES %s
ON CONFLICT (source, source_id)
    WHERE source IS NOT NULL AND source_id IS NOT NULL
DO NOTHING
RETURNING category_id
"""

ROW_TEMPLATE = (
    "(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, "
    "ST_SetSRID(ST_MakePoint(%s, %s), 4326))"
)


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    if not DB["password"]:
        sys.exit("DB_PASSWORD is not set (environment variable or .env file).")

    elements = fetch_overpass()

    with psycopg2.connect(**DB) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT name, category_id FROM category")
            category_ids = dict(cur.fetchall())

            rows, skipped = build_rows(elements, category_ids)
            print(f"{len(rows)} places ready to insert.")

            inserted = execute_values(
                cur, INSERT_SQL, rows, template=ROW_TEMPLATE,
                page_size=500, fetch=True,
            )

    id_to_name = {v: k for k, v in category_ids.items()}
    per_category = Counter(id_to_name[r[0]] for r in inserted)

    print(f"\nInserted: {len(inserted)} | Already present: {len(rows) - len(inserted)}")
    for name, count in sorted(per_category.items()):
        print(f"  {name:<18} {count}")
    if skipped:
        print("\nSkipped elements:")
        for reason, count in skipped.items():
            print(f"  {reason:<20} {count}")


if __name__ == "__main__":
    main()