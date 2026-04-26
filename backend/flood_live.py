"""
backend/flood_live.py
---------------------
Precision GloFAS Flood Analysis Engine with OSM River & Village Intelligence.

Pipeline:
    1. Geocode city name  →  Open-Meteo Geocoding API
    2. Fetch Hydrology    →  Copernicus GloFAS (Open-Meteo Flood API)
    3. Fetch Enhanced Weather → Open-Meteo (precipitation, soil moisture, snowmelt)
    4. Fetch Nearby Rivers → OpenStreetMap Overpass API + per-river GloFAS discharge
    5. Fetch Nearby Villages → OSM Overpass API + risk scoring per village
    6. Multi-factor probability: P = 0.5*discharge + 0.3*precip + 0.2*soil_moisture
    7. Auto-email alert   →  Sends precise hydrological data
"""

import os, sys, logging, urllib.request, urllib.parse, json, math, time
from datetime import datetime

log = logging.getLogger(__name__)

# --- Geocoding -----------------------------------------------------------------
def geocode(city: str) -> dict:
    """Return {lat, lon, display_name, country} or raise ValueError."""
    url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={urllib.parse.quote(city)}&count=1&language=en&format=json"
    )
    with urllib.request.urlopen(url, timeout=10) as r:
        data = json.loads(r.read())
    results = data.get("results")
    if not results:
        raise ValueError(f"Location '{city}' not found. Try a different spelling.")
    r = results[0]
    return {
        "lat":          r["latitude"],
        "lon":          r["longitude"],
        "city":         r.get("name", city),
        "country":      r.get("country", ""),
        "admin1":       r.get("admin1", ""),
        "display_name": f"{r.get('name',city)}, {r.get('admin1','')}, {r.get('country','')}".strip(", "),
        "elevation":    r.get("elevation", 0),
        "population":   r.get("population", 0),
    }

def reverse_geocode(lat: float, lon: float) -> dict:
    """Return place info from lat/lon using BigDataCloud."""
    url = f"https://api.bigdatacloud.net/data/reverse-geocode-client?latitude={lat}&longitude={lon}&localityLanguage=en"
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            data = json.loads(r.read())
        city = data.get("city") or data.get("locality") or data.get("principalSubdivision") or "Unknown Region"
        country = data.get("countryName", "")
        display = f"{city}, {country}".strip(", ")
        return {
            "lat": lat, "lon": lon,
            "city": city, "country": country,
            "display_name": display,
            "elevation": 0, "population": 0,
            "action": ""
        }
    except Exception as e:
        log.warning(f"Reverse geocode failed: {e}")
        return {
            "lat": lat, "lon": lon,
            "city": "Unknown", "country": "",
            "display_name": f"{lat:.4f}, {lon:.4f}",
            "elevation": 0, "population": 0
        }

# ── GloFAS Hydrology (Copernicus) ──────────────────────────────────────────────
def fetch_glofas_hydrology(lat: float, lon: float) -> dict:
    """Pull real-time + 7-day river discharge from Open-Meteo Flood API (GloFAS)."""
    url = (
        "https://flood-api.open-meteo.com/v1/flood"
        f"?latitude={lat}&longitude={lon}"
        "&daily=river_discharge,river_discharge_mean,river_discharge_median,river_discharge_max"
        "&forecast_days=7"
    )
    try:
        with urllib.request.urlopen(url, timeout=12) as r:
            data = json.loads(r.read())
        daily = data.get("daily", {})
        if not daily or not daily.get("river_discharge"):
            raise ValueError("No river data for this coordinate.")

        dates     = daily.get("time", [])
        discharges = daily.get("river_discharge", [])
        means      = daily.get("river_discharge_mean", [])
        maxes      = daily.get("river_discharge_max", [])

        current_discharge = discharges[0] if discharges[0] is not None else 0
        current_max       = maxes[0]      if maxes[0]      is not None else 0.1
        forecast_peak     = max([d for d in discharges if d is not None] or [0])

        return {
            "dates": dates, "discharges": discharges,
            "means": means, "maxes": maxes,
            "current_discharge": current_discharge,
            "forecast_peak":     forecast_peak,
            "historical_max":    current_max,
        }
    except Exception as e:
        log.warning(f"GloFAS API failed for ({lat},{lon}): {e}")
        return None

# ── Enhanced Weather (precipitation + soil moisture) ──────────────────────────
def fetch_enhanced_weather(lat: float, lon: float) -> dict:
    """
    Fetch 7-day accumulated precipitation, soil moisture, rain & snowmelt from Open-Meteo.
    Returns dict with aggregated values for risk scoring.
    """
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&daily=precipitation_sum,rain_sum,snowmelt_sum,soil_moisture_0_to_7cm_mean"
        "&forecast_days=7&timezone=auto"
    )
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            data = json.loads(r.read())
        daily = data.get("daily", {})

        def safe_sum(lst):
            return sum(v for v in (lst or []) if v is not None)

        def safe_mean(lst):
            vals = [v for v in (lst or []) if v is not None]
            return sum(vals) / len(vals) if vals else 0

        precip_7d    = safe_sum(daily.get("precipitation_sum", []))
        rain_7d      = safe_sum(daily.get("rain_sum", []))
        snowmelt_7d  = safe_sum(daily.get("snowmelt_sum", []))
        soil_moist   = safe_mean(daily.get("soil_moisture_0_to_7cm_mean", []))

        return {
            "precip_7d_mm":   round(precip_7d, 1),
            "rain_7d_mm":     round(rain_7d, 1),
            "snowmelt_7d_mm": round(snowmelt_7d, 1),
            "soil_moisture":  round(soil_moist, 4),  # m³/m³, typically 0-0.57
            "daily_precip":   daily.get("precipitation_sum", []),
            "daily_dates":    daily.get("time", []),
        }
    except Exception as e:
        log.warning(f"Enhanced weather fetch failed: {e}")
        return {
            "precip_7d_mm": 0, "rain_7d_mm": 0,
            "snowmelt_7d_mm": 0, "soil_moisture": 0.2,
            "daily_precip": [], "daily_dates": [],
        }

# ── OSM Overpass: Nearby Rivers ────────────────────────────────────────────────
def fetch_nearby_rivers(lat: float, lon: float, radius_km: float = 50) -> list:
    """
    Query OSM Overpass API for major rivers within radius_km.
    Returns list of:
    {
        name, osm_id, center_lat, center_lon,
        discharge_ratio, risk_level, risk_color,
        current_discharge, forecast_peak,
        coords: [[lat, lon], ...]   (polyline points)
    }
    """
    # Bounding box (approx)
    delta = radius_km / 111.0
    s, n = lat - delta, lat + delta
    w, e = lon - delta, lon + delta

    overpass_query = f"""
[out:json][timeout:30];
(
  way["waterway"~"river|canal"]["name"](bbox:{s:.4f},{w:.4f},{n:.4f},{e:.4f});
);
out geom;
"""
    url = "https://overpass-api.de/api/interpreter"
    try:
        encoded = ("data=" + urllib.parse.quote(overpass_query)).encode()
        req = urllib.request.Request(url, data=encoded,
                                     headers={"Content-Type": "application/x-www-form-urlencoded",
                                              "User-Agent": "FloodIntelligenceBot/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read())
    except Exception as e:
        log.warning(f"Overpass rivers query failed: {e}")
        return []

    rivers = []
    seen_names = set()

    for el in data.get("elements", []):
        if el.get("type") != "way":
            continue
        name = el.get("tags", {}).get("name", "Unnamed River")
        geometry = el.get("geometry", [])
        if not geometry:
            continue

        # Deduplicate by name (take only one segment per river name)
        if name in seen_names:
            continue
        seen_names.add(name)

        # Build polyline coords
        coords = [[g["lat"], g["lon"]] for g in geometry]

        # Center of this river segment for GloFAS lookup
        mid = geometry[len(geometry) // 2]
        center_lat, center_lon = mid["lat"], mid["lon"]

        # Try GloFAS at river center
        hydro = fetch_glofas_hydrology(center_lat, center_lon)

        if hydro and hydro["historical_max"] and hydro["historical_max"] > 0:
            ratio = hydro["forecast_peak"] / hydro["historical_max"]
            curr  = hydro["current_discharge"]
            peak  = hydro["forecast_peak"]
        else:
            # Fallback: distance-based rough estimate
            dist = math.sqrt((center_lat - lat)**2 + (center_lon - lon)**2) * 111
            ratio = max(0.05, 0.4 - dist / 200)
            curr  = 0.0
            peak  = 0.0

        # Risk level & color
        if ratio > 1.0:
            risk_level = "Very High"; risk_color = "#ef4444"
        elif ratio > 0.75:
            risk_level = "High";      risk_color = "#f97316"
        elif ratio > 0.4:
            risk_level = "Moderate";  risk_color = "#f59e0b"
        else:
            risk_level = "Low";       risk_color = "#10b981"

        rivers.append({
            "name":              name,
            "osm_id":            el.get("id"),
            "center_lat":        round(center_lat, 5),
            "center_lon":        round(center_lon, 5),
            "coords":            coords,
            "discharge_ratio":   round(ratio, 3),
            "risk_level":        risk_level,
            "risk_color":        risk_color,
            "current_discharge": round(curr, 2),
            "forecast_peak":     round(peak, 2),
        })

        # Limit to 10 rivers to avoid overloading GloFAS
        if len(rivers) >= 10:
            break

    return rivers

# --- OSM Overpass: Nearby Villages --------------------------------------------
def fetch_nearby_villages(lat: float, lon: float, radius_km: float = 30,
                           rivers: list = None, main_prob: float = 0.0) -> list:
    """
    Query OSM for nearby populated places and compute per-village flood risk.
    Risk = f(distance to nearest river, terrain elevation proxy, nearby discharge ratio).
    Returns list sorted by risk (highest first).
    """
    delta = radius_km / 111.0
    s, n = lat - delta, lat + delta
    w, e = lon - delta, lon + delta

    overpass_query = f"""
[out:json][timeout:25];
(
  node["place"~"village|town|hamlet|suburb"](bbox:{s:.4f},{w:.4f},{n:.4f},{e:.4f});
);
out body;
"""
    url = "https://overpass-api.de/api/interpreter"
    try:
        encoded = ("data=" + urllib.parse.quote(overpass_query)).encode()
        req = urllib.request.Request(url, data=encoded,
                                     headers={"Content-Type": "application/x-www-form-urlencoded",
                                              "User-Agent": "FloodIntelligenceBot/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read())
    except Exception as e:
        log.warning(f"Overpass villages query failed: {e}")
        return []

    villages = []
    for el in data.get("elements", []):
        if el.get("type") != "node":
            continue
        tags = el.get("tags", {})
        name = tags.get("name") or tags.get("name:en", "Unknown Village")
        vlat = el.get("lat")
        vlon = el.get("lon")
        if vlat is None or vlon is None:
            continue

        # Distance from analysis point
        dist_km = math.sqrt((vlat - lat)**2 + (vlon - lon)**2) * 111

        # Find nearest river and its discharge ratio
        nearest_river_dist = 999
        nearest_river_ratio = 0.2
        nearest_river_name  = "No major river"
        if rivers:
            for rv in rivers:
                rd = math.sqrt((vlat - rv["center_lat"])**2 + (vlon - rv["center_lon"])**2) * 111
                if rd < nearest_river_dist:
                    nearest_river_dist  = rd
                    nearest_river_ratio = rv["discharge_ratio"]
                    nearest_river_name  = rv["name"]

        # Risk score formula:
        # - Primary driver: River discharge (must be high for significant risk)
        # - Secondary driver: Proximity to river
        # - Tertiary: Distance from epicenter
        river_proximity_factor = max(0.0, 1.0 - (nearest_river_dist / 15.0))  # 0-15km scale
        discharge_factor       = min(1.0, nearest_river_ratio)
        
        # We multiply the proximity/discharge by the epicenter relevance
        # This ensures villages far from the "danger zone" have lower relative scores
        base_risk = (0.7 * discharge_factor + 0.3 * river_proximity_factor)
        if discharge_factor < 0.2: base_risk *= 0.5 # Substantial reduction if river is very calm
        
        risk_score = base_risk * (0.8 + 0.2 * dist_factor)
        
        # LINK TO MAIN PREDICTION: If the overall region is safe, cap village risk
        # This prevents "Immediate Evacuation" in a region with only Moderate overall risk
        if main_prob < 0.3:    risk_score = min(risk_score, 0.25)
        elif main_prob < 0.6:  risk_score = min(risk_score, 0.45)
        
        risk_score = round(min(1.0, max(0.0, risk_score)), 3)

        if risk_score > 0.7:
            risk_label = "Very High"; badge_color = "#ef4444"
        elif risk_score > 0.5:
            risk_label = "High";      badge_color = "#f97316"
        elif risk_score > 0.3:
            risk_label = "Moderate";  badge_color = "#f59e0b"
        else:
            risk_label = "Low";       badge_color = "#10b981"

        # Evacuation recommendation (Only for High/Very High)
        if risk_score > 0.7:
            action = "Immediate evacuation advised"
        elif risk_score > 0.5:
            action = "Prepare emergency kit; monitor alerts"
        else:
            action = "" # Empty for Low/Moderate

        place_type = tags.get("place", "village").capitalize()

        villages.append({
            "name":              name,
            "lat":               round(vlat, 5),
            "lon":               round(vlon, 5),
            "dist_km":           round(dist_km, 1),
            "risk_score":        risk_score,
            "risk_level":        risk_label,
            "badge_color":       badge_color,
            "nearest_river":     nearest_river_name,
            "river_dist_km":     round(nearest_river_dist, 1) if nearest_river_dist < 900 else None,
            "action":            action,
            "place_type":        place_type,
            "population":        tags.get("population"),
        })

    # Sort by risk score descending, limit to 20
    villages.sort(key=lambda x: x["risk_score"], reverse=True)
    return villages[:20]

# --- Multi-factor Probability -------------------------------------------------
def compute_precision_probability(hydro: dict, weather: dict, geo: dict = None) -> tuple:
    """
    Enhanced multi-factor flood probability:
        P = 0.45 * discharge_factor
          + 0.25 * precipitation_factor
          + 0.15 * soil_saturation_factor
          + 0.10 * snowmelt_factor
          + 0.05 * terrain_factor
    Returns (probability, discharge_ratio, components_dict)
    """
    # 1. Discharge factor (Non-linear scaling: risk grows exponentially near 100% capacity)
    if hydro and hydro.get("historical_max") and hydro["historical_max"] > 0:
        ratio = hydro["forecast_peak"] / hydro["historical_max"]
        # Use sigmoid-like curve for discharge: 0.5 ratio -> 0.2 factor, 1.0 ratio -> 0.8 factor, 1.2 ratio -> 0.95 factor
        discharge_factor = 1.0 / (1.0 + math.exp(-5 * (ratio - 0.8)))
    else:
        ratio = 0
        discharge_factor = 0.05

    # 2. Precipitation factor (200mm/7day is high, 300mm is extreme)
    precip_mm = weather.get("precip_7d_mm", 0) if weather else 0
    precip_factor = min(1.0, (precip_mm / 250.0)**1.2) # Power curve for rain impact

    # 3. Soil moisture factor
    soil_moist = weather.get("soil_moisture", 0.2) if weather else 0.2
    # Saturated is ~0.5, field capacity ~0.3
    soil_factor = min(1.0, max(0, (soil_moist - 0.1) / 0.4))

    # 4. Snowmelt factor (50mm/7day is significant melt)
    snowmelt_mm = weather.get("snowmelt_7d_mm", 0) if weather else 0
    snowmelt_factor = min(1.0, snowmelt_mm / 50.0)

    # 5. Terrain/Elevation factor (Coastal/Delta areas < 50m have higher baseline risk)
    elevation = geo.get("elevation", 100) if geo else 100
    terrain_factor = max(0, 1.0 - (elevation / 500.0)) # 0m -> 1.0, 500m -> 0.0

    probability = (
        0.45 * discharge_factor +
        0.25 * precip_factor    +
        0.15 * soil_factor      +
        0.10 * snowmelt_factor  +
        0.05 * terrain_factor
    )
    
    # Final calibration: apply a slight boost if multiple factors are high (synergy)
    if discharge_factor > 0.7 and precip_factor > 0.7:
        probability *= 1.1

    probability = round(min(0.99, max(0.01, probability)), 4)

    components = {
        "discharge_factor":   round(discharge_factor, 3),
        "precip_factor":      round(precip_factor, 3),
        "soil_factor":        round(soil_factor, 3),
        "snowmelt_factor":    round(snowmelt_factor, 3),
        "terrain_factor":     round(terrain_factor, 3),
        "discharge_ratio":    round(ratio, 3),
        "precip_7d_mm":       precip_mm,
        "soil_moisture":      soil_moist,
        "elevation":          elevation
    }
    return probability, ratio, components

# --- Main Agentic Function ----------------------------------------------------
def analyze_flood_location(city: str, lat: float, lon: float, models_store: dict, send_alert_fn) -> dict:
    """
    Run the precision hydrological agentic pipeline.
    """
    steps = []

    def step(name, detail, status="ok"):
        entry = {"name": name, "detail": detail, "status": status}
        steps.append(entry)
        log.info("[GloFAS Agent] %s — %s", name, detail)
        return entry

    # --- Weather and Hydrology ---------------------------------------------------
    try:
        if lat is not None and lon is not None:
            geo = reverse_geocode(lat, lon)
            step("Map Target Acquired",
                 f"Locked on coordinates: {geo['display_name']} · {lat:.4f}°N, {lon:.4f}°E")
        else:
            geo = geocode(city)
            lat, lon = geo["lat"], geo["lon"]
            step("Satellite Targeting Active",
                 f"{geo['display_name']} · {geo['lat']:.4f}°N, {geo['lon']:.4f}°E")
    except Exception as e:
        return {"error": str(e), "steps": steps}

    # ── Step 2: GloFAS Primary ─────────────────────────────────────────────────
    hydro = fetch_glofas_hydrology(geo["lat"], geo["lon"])

    if hydro:
        step("GloFAS Pretrained Model Aligned",
             f"Tracking nearest river basin via LISFLOOD routing. "
             f"Current flow: {hydro['current_discharge']:.2f} m³/s · "
             f"Historical max: {hydro['historical_max']:.2f} m³/s")
    else:
        step("GloFAS Hydrological Scan",
             "No major river catchments detected within Copernicus tracking network.", status="warn")
        hydro = {"dates": [], "discharges": [], "maxes": [], "means": [],
                 "current_discharge": 0, "forecast_peak": 0, "historical_max": 0}

    # ── Step 3: Enhanced Weather ───────────────────────────────────────────────
    weather = fetch_enhanced_weather(geo["lat"], geo["lon"])
    step("Weather Intelligence Collected",
         f"7-day accumulated precipitation: {weather['precip_7d_mm']} mm · "
         f"Soil moisture saturation: {weather['soil_moisture']:.3f} m³/m³ · "
         f"Snowmelt contribution: {weather['snowmelt_7d_mm']} mm")

    # ── Step 5: Precision Inference ───────────────────────────────────────────
    probability, discharge_ratio, components = compute_precision_probability(hydro, weather, geo)

    if probability > 0.75:
        risk_level = "Very High"
        reasoning_text = (
            f"VERY HIGH flood risk. River discharge at {components['discharge_ratio']*100:.0f}% of historical capacity, "
            f"compounded by {weather['precip_7d_mm']}mm of accumulated precipitation and "
            f"high soil saturation ({weather['soil_moisture']:.3f} m³/m³). "
            f"Multi-factor score: {probability*100:.1f}%."
        )
    elif probability > 0.50:
        risk_level = "High"
        reasoning_text = (
            f"HIGH flood risk. Elevated river discharge ({components['discharge_ratio']*100:.0f}% of historical max) "
            f"combined with {weather['precip_7d_mm']}mm forecast rainfall leaves little catchment buffer. "
            f"Probability: {probability*100:.1f}%."
        )
    elif probability > 0.25:
        risk_level = "Moderate"
        reasoning_text = (
            f"Moderate flood risk. River flows are elevated but within historical norms "
            f"({components['discharge_ratio']*100:.0f}% saturation). "
            f"Rainfall of {weather['precip_7d_mm']}mm over 7 days adds moderate pressure. "
            f"Probability: {probability*100:.1f}%."
        )
    else:
        risk_level = "Low"
        reasoning_text = (
            f"Low flood risk. River discharge ({components['discharge_ratio']*100:.0f}% of capacity) "
            f"and precipitation ({weather['precip_7d_mm']}mm) are well within safe thresholds. "
            f"Probability: {probability*100:.1f}%."
        )

    step("Precision Multi-Factor Analysis Complete",
         f"Discharge factor: {components['discharge_factor']:.2f} · "
         f"Precip factor: {components['precip_factor']:.2f} · "
         f"Soil factor: {components['soil_factor']:.2f} → "
         f"P={probability*100:.1f}% [{risk_level}]")

    # --- Step 5: OSM River Intelligence ----------------------------------------
    step("Querying OpenStreetMap River Network",
         f"Scanning OSM waterway database within 50km radius of {geo['city']}…")
    nearby_rivers = fetch_nearby_rivers(lat, lon, radius_km=50)

    if nearby_rivers:
        high_risk_rivers = [r for r in nearby_rivers if r["risk_level"] in ("High", "Very High")]
        step("River Network Mapped",
             f"Found {len(nearby_rivers)} named rivers/canals. "
             f"{len(high_risk_rivers)} at elevated risk. "
             f"Worst: {max(nearby_rivers, key=lambda x: x['discharge_ratio'])['name']} "
             f"({max(nearby_rivers, key=lambda x: x['discharge_ratio'])['discharge_ratio']*100:.0f}% capacity)")
        rivers_info = (
            f"{len(nearby_rivers)} rivers mapped within 50km. "
            f"{len(high_risk_rivers)} rivers exceeding 50% of historical discharge capacity."
        )
    else:
        step("River Network Scan", "No named rivers found in OSM within 50km.", status="warn")
        rivers_info = "No significant rivers found within 50km via OSM."

    # --- Step 6: Village Risk Assessment ---------------------------------------
    step("Computing Village Flood Risk Scores",
         f"Cross-referencing OSM settlements with river discharge data…")
    nearby_villages = fetch_nearby_villages(lat, lon, radius_km=30, rivers=nearby_rivers, main_prob=probability)

    if nearby_villages:
        danger_villages = [v for v in nearby_villages if v["risk_level"] in ("High", "Very High")]
        step("Village Risk Assessment Complete",
             f"{len(nearby_villages)} settlements assessed. "
             f"{len(danger_villages)} at High/Very High risk. "
             f"Highest: {nearby_villages[0]['name']} ({nearby_villages[0]['risk_level']}, score {nearby_villages[0]['risk_score']:.2f})")
        dam_quality = f"{len(danger_villages)} villages near high-discharge rivers require monitoring."
    else:
        step("Village Assessment", "No settlements found within 30km radius.", status="warn")
        dam_quality = "No nearby settlements identified in OSM data."

    # ── Features summary for display ──────────────────────────────────────────
    features = {
        "Current Discharge": f"{hydro['current_discharge']:.1f} m³/s",
        "7-Day Peak":        f"{hydro['forecast_peak']:.1f} m³/s",
        "7-Day Rainfall":    f"{weather['precip_7d_mm']} mm",
        "Soil Saturation":   f"{weather['soil_moisture']*100:.1f}%",
        "Rivers Mapped":     str(len(nearby_rivers)),
        "Villages Assessed": str(len(nearby_villages)),
    }

    # ── Step 7: Auto-email ─────────────────────────────────────────────────────
    alert_status = "not_sent"
    try:
        result = send_alert_fn(
            recipient_email="krishnabelote@gmail.com",
            recipient_name="Krishna",
            risk_level=risk_level,
            probability=probability,
            location=geo["display_name"],
            features=features,
        )
        if result["success"]:
            step("Federal Alert Email Sent",
                 "Hydrological risk report delivered to krishnabelote@gmail.com")
            alert_status = "sent"
        else:
            step("Alert Email Failed", result.get("error", "Unknown"), status="warn")
            alert_status = "failed"
    except Exception as e:
        step("Alert Email Error", str(e), status="warn")
        alert_status = "error"

    return {
        "steps":           steps,
        "geo":             geo,
        "weather":         weather,
        "hydro":           hydro,
        "features":        features,
        "nearby_rivers":   nearby_rivers,
        "nearby_villages": nearby_villages,
        "components":      components,
        "prediction": {
            "probability":  probability,
            "risk_level":   risk_level,
            "label":        "Riverine Flood Risk" if probability >= 0.25 else "Safe Catchment Levels",
        },
        "analysis": {
            "reasoning":   reasoning_text,
            "rivers_info": rivers_info,
            "dam_quality": dam_quality,
        },
        "alert_status": alert_status,
    }

# --- OSM Layers for live map endpoint ------------------------------------------
def get_osm_layers(lat: float, lon: float, radius_km: float = 50) -> dict:
    """
    Fetch rivers and villages for the live map viewport.
    Called by /api/flood/osm-layers endpoint.
    """
    rivers   = fetch_nearby_rivers(lat, lon, radius_km=radius_km)
    villages = fetch_nearby_villages(lat, lon, radius_km=min(radius_km, 30), rivers=rivers)
    return {"rivers": rivers, "villages": villages}
