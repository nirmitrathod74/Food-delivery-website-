import React from 'react';
import { OrderStatus } from '../../types';

interface StatusBadgeProps {
  status: OrderStatus | string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
  const getColors = () => {
    switch (status) {
      case 'DELIVERED':
      case 'APPROVED':
      case 'VERIFIED':
      case 'SUCCESS':
        return 'bg-brand-mint text-brand-forest border-brand-green/30 dark:bg-brand-forest dark:text-brand-green';
      case 'OUT_FOR_DELIVERY':
      case 'PICKED_UP':
      case 'PREPARING':
        return 'bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-950/50 dark:text-blue-300';
      case 'ACCEPTED':
      case 'PLACED':
        return 'bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/50 dark:text-amber-300';
      case 'PENDING_PAYMENT':
      case 'PENDING':
      case 'OFFERED':
        return 'bg-purple-50 text-purple-700 border-purple-200 dark:bg-purple-950/50 dark:text-purple-300';
      case 'REJECTED':
      case 'CANCELLED':
      case 'FAILED':
        return 'bg-red-50 text-red-700 border-red-200 dark:bg-red-950/50 dark:text-red-300';
      default:
        return 'bg-gray-100 text-gray-700 border-gray-200 dark:bg-dark-card dark:text-gray-300';
    }
  };

  const getLabel = () => {
    return status.replace(/_/g, ' ');
  };

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wider border ${getColors()}`}
    >
      <span className="w-1.5 h-1.5 rounded-full bg-current mr-1.5 opacity-75" />
      {getLabel()}
    </span>
  );
};
