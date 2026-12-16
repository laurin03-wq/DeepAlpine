"""Overpass-JSON (out geom) -> GeoJSON (WGS84). Aufruf: python -I 03_osm2geojson.py ein.json aus.geojson"""
import argparse, json
from shapely.geometry import Point, LineString, Polygon, MultiPolygon, mapping
from shapely.ops import linemerge, polygonize, unary_union

AREA_KEYS = {"building","landuse","natural","amenity","leisure","place","area:highway"}
def is_area(tags, closed):
    if not closed: return False
    if tags.get("area") == "no": return False
    if tags.get("area") == "yes": return True
    if "highway" in tags or "railway" in tags or "aerialway" in tags: return False
    if "piste:type" in tags: return tags.get("area") == "yes" or "landuse" in tags
    if tags.get("natural") in ("coastline","cliff","ridge","arete","tree_row"): return False
    return any(k in tags for k in AREA_KEYS)

def coords(geom): return [(p["lon"], p["lat"]) for p in geom if p]

def relation_geom(el):
    outer, inner = [], []
    for m in el.get("members", []):
        if m.get("type") != "way" or not m.get("geometry"): continue
        g = [c for c in coords(m["geometry"])]
        if len(g) < 2: continue
        (inner if m.get("role") == "inner" else outer).append(LineString(g))
    if not outer: return None
    po = list(polygonize(linemerge(outer)))
    if not po: return None
    shape = unary_union(po)
    if inner:
        pi = list(polygonize(linemerge(inner)))
        if pi: shape = shape.difference(unary_union(pi))
    if not shape.is_valid: shape = shape.buffer(0)
    return shape if not shape.is_empty else None

def convert(src, dst):
    data = json.load(open(src, encoding="utf-8"))
    feats, skipped = [], 0
    for el in data["elements"]:
        tags = el.get("tags", {})
        g = None
        try:
            if el["type"] == "node":
                g = Point(el["lon"], el["lat"])
            elif el["type"] == "way":
                c = coords(el.get("geometry", []))
                if len(c) < 2: skipped += 1; continue
                closed = len(c) >= 4 and c[0] == c[-1]
                g = Polygon(c) if is_area(tags, closed) else LineString(c)
                if g.geom_type == "Polygon" and not g.is_valid: g = g.buffer(0)
            elif el["type"] == "relation":
                if tags.get("type") in ("multipolygon","boundary") or any(k in tags for k in AREA_KEYS):
                    g = relation_geom(el)
                else:
                    ls = [LineString(coords(m["geometry"])) for m in el.get("members", []) if m.get("type")=="way" and m.get("geometry") and len(m["geometry"])>1]
                    g = linemerge(ls) if ls else None
        except Exception:
            g = None
        if g is None or g.is_empty: skipped += 1; continue
        props = {"osm_id": f'{el["type"][0]}{el["id"]}', **tags}
        feats.append({"type":"Feature","properties":props,"geometry":mapping(g)})
    json.dump({"type":"FeatureCollection","name":dst.rsplit("/",1)[-1].rsplit(".",1)[0],
               "osm_base": data.get("osm3s",{}).get("timestamp_osm_base"),
               "features":feats}, open(dst,"w",encoding="utf-8"), ensure_ascii=False)
    print(src, "->", dst, len(feats), "Objekte,", skipped, "übersprungen")

if __name__ == "__main__":
    a = argparse.ArgumentParser(description="Overpass-JSON (out geom) -> GeoJSON (WGS84)")
    a.add_argument("ein", help="Overpass-Antwort als JSON (out geom)")
    a.add_argument("aus", help="Ziel-GeoJSON")
    args = a.parse_args()
    convert(args.ein, args.aus)
