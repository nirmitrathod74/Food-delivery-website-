import React from 'react';

/**
 * FSSAI-compliant Dietary Mark (Veg / Non-Veg).
 * Strict inline SVG using Glide tokens var(--color-veg) / var(--color-nonveg).
 *
 * @param {{ isVeg: boolean, size?: number, className?: string }} props
 */
export default function DietaryMark({ isVeg = true, size = 16, className = '' }) {
  const color = isVeg ? 'var(--color-veg)' : 'var(--color-nonveg)';
  const label = isVeg ? 'Vegetarian' : 'Non-Vegetarian';

  return (
    <span
      className={`inline-flex items-center justify-center shrink-0 ${className}`}
      role="img"
      aria-label={label}
      title={label}
      style={{ width: size, height: size }}
    >
      <svg
        width={size}
        height={size}
        viewBox="0 0 16 16"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
      >
        {/* Outer border square */}
        <rect
          x="1"
          y="1"
          width="14"
          height="14"
          rx="2"
          stroke={color}
          strokeWidth="1.5"
          fill="none"
        />
        {/* Center mark: circle for veg, triangle for non-veg */}
        {isVeg ? (
          <circle cx="8" cy="8" r="4" fill={color} />
        ) : (
          <polygon points="8,4 12,12 4,12" fill={color} />
        )}
      </svg>
      <span className="sr-only">{label}</span>
    </span>
  );
}
