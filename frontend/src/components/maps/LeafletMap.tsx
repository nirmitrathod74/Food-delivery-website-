import React, { useEffect, useRef } from 'react';
import L from 'leaflet';

interface LeafletMapProps {
  center: [number, number];
  zoom?: number;
  markers?: Array<{
    position: [number, number];
    title: string;
    description?: string;
    iconType?: 'restaurant' | 'customer' | 'driver';
  }>;
  routePolyline?: Array<[number, number]>;
  className?: string;
}

export const LeafletMap: React.FC<LeafletMapProps> = ({
  center,
  zoom = 13,
  markers = [],
  routePolyline = [],
  className = 'h-64 sm:h-80 w-full rounded-3xl overflow-hidden',
}) => {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const layerGroupRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!mapContainerRef.current) return;

    if (!mapInstanceRef.current) {
      // Initialize Leaflet map
      const map = L.map(mapContainerRef.current, {
        center,
        zoom,
        zoomControl: true,
      });

      // Free OpenStreetMap Standard Tiles
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      }).addTo(map);

      layerGroupRef.current = L.layerGroup().addTo(map);
      mapInstanceRef.current = map;
    } else {
      mapInstanceRef.current.setView(center, zoom);
    }

    return () => {
      // Cleanup on unmount
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, []);

  // Update markers and route polyline dynamically
  useEffect(() => {
    const map = mapInstanceRef.current;
    const layerGroup = layerGroupRef.current;
    if (!map || !layerGroup) return;

    layerGroup.clearLayers();

    // Create custom SVG markers
    const createCustomIcon = (type: string, color: string) => {
      return L.divIcon({
        className: 'custom-leaflet-icon',
        html: `
          <div style="background-color: ${color}; width: 28px; height: 28px; border-radius: 50%; border: 3px solid white; box-shadow: 0 4px 10px rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 11px;">
            ${type === 'restaurant' ? '🍴' : type === 'driver' ? '🛵' : '📍'}
          </div>
        `,
        iconSize: [28, 28],
        iconAnchor: [14, 14],
      });
    };

    markers.forEach((m) => {
      const color =
        m.iconType === 'restaurant'
          ? '#102A26'
          : m.iconType === 'driver'
          ? '#3DDC91'
          : '#FF8B76';

      const icon = createCustomIcon(m.iconType || 'customer', color);
      const marker = L.marker(m.position, { icon }).addTo(layerGroup);
      if (m.title) {
        marker.bindPopup(`
          <div style="font-family: inherit; font-size: 12px;">
            <strong>${m.title}</strong>
            ${m.description ? `<p style="margin: 2px 0 0 0; color: #68756F;">${m.description}</p>` : ''}
          </div>
        `);
      }
    });

    // Render polyline route if provided
    if (routePolyline && routePolyline.length > 1) {
      const poly = L.polyline(routePolyline, {
        color: '#3DDC91',
        weight: 5,
        opacity: 0.85,
        dashArray: '1, 8',
      }).addTo(layerGroup);
      map.fitBounds(poly.getBounds(), { padding: [40, 40] });
    }
  }, [markers, routePolyline]);

  return (
    <div className={`relative border border-brand-border dark:border-dark-border shadow-soft ${className}`}>
      <div ref={mapContainerRef} className="w-full h-full" />
    </div>
  );
};
