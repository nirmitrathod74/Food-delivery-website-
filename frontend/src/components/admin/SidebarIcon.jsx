import React from 'react';
import {
  SquaresFour,
  Storefront,
  Motorcycle,
  Package,
  UsersThree,
  Lifebuoy,
  Wallet,
  Receipt,
  Coins,
  ChartLineUp,
  MapPin,
  Tag,
  Bell,
  SlidersHorizontal,
  ShieldCheck,
  ClipboardText,
  Heartbeat,
  ArrowSquareOut
} from '@phosphor-icons/react';

const ICON_MAP = {
  SquaresFour,
  Storefront,
  Motorcycle,
  Package,
  UsersThree,
  Lifebuoy,
  Wallet,
  Receipt,
  Coins,
  ChartLineUp,
  MapPin,
  Tag,
  Bell,
  SlidersHorizontal,
  ShieldCheck,
  ClipboardText,
  Heartbeat,
  ArrowSquareOut
};

/**
 * Centralized Reusable Sidebar Icon component.
 * Ensures fixed 20px column width, consistent 19-20px proportions,
 * no colored container backgrounds, and seamless regular vs fill state.
 */
export default function SidebarIcon({ name, isActive = false, className = '' }) {
  const IconComponent = ICON_MAP[name];

  if (!IconComponent) {
    return <span className="w-5 h-5 shrink-0" />;
  }

  return (
    <span className={`w-5 h-5 shrink-0 flex items-center justify-center ${className}`}>
      <IconComponent
        size={19}
        weight={isActive ? 'fill' : 'regular'}
        className={`transition-colors duration-150 ${
          isActive ? 'text-white' : 'text-[#B9C2D0] group-hover:text-white'
        }`}
      />
    </span>
  );
}
