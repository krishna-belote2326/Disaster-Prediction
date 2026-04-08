# Disaster Prediction Test Payloads

Use these exact slider values in your frontend to test the endpoints and observe the model transitioning from **Low** to **Very High** risk probabilities.

---

### 1. Flood Prediction
*Remember: Dams Quality and Watersheds are interpreted as "Vitality/Integrity", meaning higher numbers = safer conditions!*

* **Low Risk:**
  * Coastal Vulnerability: 2
  * Dams Quality: 15
  * Deteriorating Infra: 2
  * Watersheds: 15
  * Soil Displacement: 2

* **Moderate Risk:**
  * Coastal Vulnerability: 5.1
  * Dams Quality: 10.9
  * Deteriorating Infra: 5.1
  * Watersheds: 10.9
  * Soil Displacement: 5.1

* **High Risk:**
  * Coastal Vulnerability: 12
  * Dams Quality: 5
  * Deteriorating Infra: 11
  * Watersheds: 4
  * Soil Displacement: 12

* **Very High Risk:**
  * Coastal Vulnerability: 16
  * Dams Quality: 0
  * Deteriorating Infra: 16
  * Watersheds: 0
  * Soil Displacement: 16

---

### 2. Earthquake Prediction
*Target baseline: Magnitude ≥ 7.0 indicates severe, destructive force.*

* **Low Risk:**
  * Magnitude: `3.5` | Max CDI: `2` | Max MMI: `2` | Significance: `150` | Stations: `20` | Min Distance: `10.0` | Azimuthal Gap: `200` | Depth: `100` | Lat: `34.0` | Lon: `-118.0`

* **Moderate Risk:**
  * Magnitude: `5.5` | Max CDI: `5` | Max MMI: `5` | Significance: `450` | Stations: `50` | Min Distance: `5.0` | Azimuthal Gap: `100` | Depth: `50` | Lat: `34.0` | Lon: `-118.0`

* **High Risk:**
  * Magnitude: `7.4` | Max CDI: `8` | Max MMI: `8` | Significance: `1200` | Stations: `150` | Min Distance: `1.5` | Azimuthal Gap: `45` | Depth: `15` | Lat: `35.0` | Lon: `-118.0`

* **Very High Risk:**
  * Magnitude: `9.0` | Max CDI: `10` | Max MMI: `10` | Significance: `2800` | Stations: `350` | Min Distance: `0.5` | Azimuthal Gap: `20` | Depth: `5` | Lat: `38.0` | Lon: `142.0`

---

### 3. Forest Fire Prediction
*Fire weather indices and meteorological severity.*

* **Low Risk:**
  * FFMC: `40` | DMC: `10` | DC: `50` | ISI: `1.0` | Temp: `10 °C` | Humidity: `80%` | Wind: `1.5 km/h` | Rain: `5.0 mm`

* **Moderate Risk:**
  * FFMC: `80` | DMC: `80` | DC: `300` | ISI: `5.0` | Temp: `22 °C` | Humidity: `50%` | Wind: `4.0 km/h` | Rain: `0.0 mm`

* **High Risk:**
  * FFMC: `92` | DMC: `150` | DC: `600` | ISI: `15.0` | Temp: `32 °C` | Humidity: `25%` | Wind: `7.0 km/h` | Rain: `0.0 mm`

* **Very High Risk:**
  * FFMC: `98` | DMC: `250` | DC: `800` | ISI: `40.0` | Temp: `40 °C` | Humidity: `15%` | Wind: `10.0 km/h` | Rain: `0.0 mm`


### 4. Landslide Prediction
*Driven heavily by population density in proximity to active unstable fault zones.*

* **Low Risk (Safe Zone):**
  * Latitude: `45.0` | Longitude: `-90.0` | Local Population: `5000` | Fault Distance: `450 km`

* **Moderate Risk:**
  * Latitude: `35.0` | Longitude: `-118.0` | Local Population: `50000` | Fault Distance: `150 km`

* **High Risk:**
  * Latitude: `30.0` | Longitude: `85.0` | Local Population: `300000` | Fault Distance: `30 km`

* **Very High Risk:**
  * Latitude: `27.9` | Longitude: `84.5` (Himalayan topography) | Population: `900000` | Fault Distance: `5 km`

---

### 5. Tsunami Prediction
*Ocean floor ruptures triggering massive wave displacements.*

* **Low Risk:**
  * Latitude: `35.0` | Longitude: `139.0` | Seismic Magnitude: `4.5` | Focal Depth: `150 km`

* **Moderate Risk:**
  * Latitude: `35.0` | Longitude: `139.0` | Seismic Magnitude: `6.0` | Focal Depth: `60 km`

* **High Risk:**
  * Latitude: `38.0` | Longitude: `142.0` | Seismic Magnitude: `7.6` | Focal Depth: `25 km`
  *(Oceanic trench earthquake)*

* **Very High Risk:**
  * Latitude: `38.3` | Longitude: `142.3` | Seismic Magnitude: `9.1` | Focal Depth: `10 km`
  *(Shallow megathrust earthquake similar to Tohoku-Oki)*
