import React from 'react';
import { getStatusColor } from '../../utils/formatters';

const DonationStatusBadge = ({ status, className = '' }) => {
  const colorClass = getStatusColor(status);
  
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${colorClass} ${className}`}>
      {status}
    </span>
  );
};

export default DonationStatusBadge;
