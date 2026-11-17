# BiteMint — Free & Open-Source Map & Location Architecture

## 1. Zero-Cost Technology Policy
BiteMint exclusively uses free and open-source geospatial solutions. No Google Maps, Mapbox, or credit-card-gated mapping services are utilized.

| Component | Technology | Provider / URL | License |
|-----------|------------|----------------|---------|
| Map Rendering | Leaflet + React-Leaflet | Open Source Library | BSD-2-Clause |
| Tile Layer | OpenStreetMap Standard | `https://tile.openstreetmap.org/{z}/{x}/{y}.png` | ODbL (Open Data Commons) |
| Tile Attribution | Mandatory Text Link | `© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors` | Required by OSM Policy |
| Geocoding | Photon API | `https://photon.komoot.io/api/` (Configurable) | Apache-2.0 |
| Routing Engine | OSRM Public / Self-hosted | `https://router.project-osrm.org/route/v1/driving/` | BSD-2-Clause |
| Distance Calc | Haversine Formula | Pure Python & TypeScript algorithmic calculation | Free / Mathematical |

---

## 2. Usage Policies & Fallback Strategies

### 2.1 OpenStreetMap Tile Usage Policy Compliance
- Browser caching is preserved.
- No scraping or bulk tile downloading.
- Standard User-Agent header supplied where applicable.
- Valid OSM attribution displayed on all rendered maps.

### 2.2 Photon Geocoding & Reverse Geocoding
- Frontend implements a 400ms debounce on address search inputs.
- Minimum 3 characters required before triggering an API call.
- **Graceful Fallback**: If Photon is unreachable or rate-limited, users can:
  1. Manually type their complete Indian address details (house, street, area, city, PIN code).
  2. Drag and drop the interactive Leaflet marker pin to pinpoint coordinates.

### 2.3 OSRM Route Calculation & Haversine Distance Fallback
When calculating driving paths between Restaurant, Delivery Partner, and Customer:
1. The system attempts an OSRM driving route request:
   `GET {OSRM_BASE_URL}/{start_lng},{start_lat};{end_lng},{end_lat}?overview=full&geometries=geojson`
2. If OSRM returns a valid GeoJSON polyline, it is rendered on the Leaflet tracking map alongside road distance and estimated travel duration.
3. If OSRM is unavailable or fails due to network limitations, the system automatically falls back to the **Haversine formula**:
   $$d = 2r \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)}\right)$$
   Where $r = 6371\text{ km}$. An estimated driving multiplier of $1.35\times$ is applied for approximate road navigation with a default speed of $25\text{ km/h}$.

---

## 3. Real-Time Driver Tracking Integration
- Delivery partners provide browser/device GPS permission via the HTML5 Geolocation API:
  `navigator.geolocation.watchPosition(successCallback, errorCallback, options)`
- Coordinates are posted to DRF:
  `POST /api/v1/delivery/assignments/{id}/location/`
- Validated location points are broadcasted via Django Channels / WebSockets to the customer's active order tracking view.
- Leaflet dynamically interpolates the driver marker icon without full map re-rendering.

