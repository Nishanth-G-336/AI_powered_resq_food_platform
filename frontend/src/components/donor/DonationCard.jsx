import React from 'react';
import { Link } from 'react-router-dom';
import { BiTime, BiMapPin } from 'react-icons/bi';
import Card from '../common/Card';
import DonationStatusBadge from './DonationStatusBadge';
import { formatDate } from '../../utils/formatters';

const DonationCard = ({ donation }) => {
  return (
    <Card className="hover:shadow-md transition-shadow group flex flex-col h-full">
      <div className="relative h-48 w-full bg-gray-200 overflow-hidden">
        <img 
          src={donation.imageUrl} 
          alt={donation.foodType} 
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
        />
        <div className="absolute top-3 right-3">
          <DonationStatusBadge status={donation.status} />
        </div>
      </div>
      
      <div className="p-5 flex-1 flex flex-col">
        <div className="flex justify-between items-start mb-2">
          <h3 className="font-semibold text-lg text-gray-900 line-clamp-1">{donation.foodType}</h3>
        </div>
        
        <p className="text-gray-600 mb-4 font-medium">
          {donation.quantity} {donation.unit}
        </p>
        
        <div className="space-y-2 mt-auto">
          <div className="flex items-center text-sm text-gray-500">
            <BiTime className="mr-2" size={16} />
            <span>Expires: {formatDate(donation.expiryTime)}</span>
          </div>
          {donation.matchedNgo && (
            <div className="flex items-center text-sm text-gray-500">
              <BiMapPin className="mr-2 text-primary-500" size={16} />
              <span>Matched: <span className="font-medium text-gray-800">{donation.matchedNgo}</span></span>
            </div>
          )}
        </div>
        
        <div className="mt-5 pt-4 border-t border-gray-100">
          <Link 
            to={`/donor/donations/${donation.id}`}
            className="text-primary-600 font-medium text-sm hover:text-primary-700 w-full inline-block text-center"
          >
            View Details
          </Link>
        </div>
      </div>
    </Card>
  );
};

export default DonationCard;
