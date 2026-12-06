import React, { useState } from 'react';
import MatchedDonationCard from '../../components/ngo/MatchedDonationCard';
import { useMatchedDonations } from '../../hooks/useMatchedDonations';
import { BiRadar, BiFilterAlt } from 'react-icons/bi';

const RADIUS_FILTERS = [
  { label: 'All Dynamic Tiers', value: null },
  { label: 'Local (5 km)', value: 5.0 },
  { label: 'Expanded (+10 km -> 15 km)', value: 15.0 },
  { label: 'Regional (25 km)', value: 25.0 }
];

const MatchedDonationsPage = () => {
  const [selectedRadius, setSelectedRadius] = useState(null);
  const { donations, isLoading, refetch } = useMatchedDonations(selectedRadius);

  return (
    <div className="animate-in fade-in duration-300 pb-12">
      {/* Header & Radius Tier Selector */}
      <div className="mb-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold text-gray-900">Matched Donations</h1>
            <span className="text-xs bg-emerald-100 text-emerald-800 font-bold px-2 py-0.5 rounded-full flex items-center gap-1">
              <BiRadar className="animate-spin text-emerald-600" />
              <span>Multi-Tier Active</span>
            </span>
          </div>
          <p className="text-gray-500 text-sm mt-1">
            Dynamic Haversine matching: 5 km immediate &rarr; auto-expands by +10 km to 15 km &rarr; 25 km emergency.
          </p>
        </div>

        {/* Radius Filter Pills */}
        <div className="flex items-center gap-1.5 p-1 bg-gray-100 rounded-xl border border-gray-200/80 overflow-x-auto">
          {RADIUS_FILTERS.map(tier => (
            <button
              key={tier.label}
              type="button"
              onClick={() => setSelectedRadius(tier.value)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition-all ${
                selectedRadius === tier.value
                  ? 'bg-emerald-600 text-white shadow-sm'
                  : 'text-gray-600 hover:text-gray-900 hover:bg-white/60'
              }`}
            >
              {tier.label}
            </button>
          ))}
        </div>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-20">
          <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-emerald-600"></div>
        </div>
      ) : donations.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {donations.map(donation => (
            <MatchedDonationCard 
              key={donation.id} 
              donation={donation} 
              onActionComplete={refetch}
            />
          ))}
        </div>
      ) : (
        <div className="text-center py-16 bg-white rounded-2xl border border-gray-200 shadow-sm p-8">
          <div className="w-12 h-12 bg-gray-100 text-gray-400 rounded-full flex items-center justify-center mx-auto mb-3">
            <BiFilterAlt size={24} />
          </div>
          <h3 className="text-lg font-bold text-gray-900 mb-1">No Pending Matches in This Radius</h3>
          <p className="text-gray-500 text-sm max-w-md mx-auto">
            No unclaimed donations within {selectedRadius ? `${selectedRadius} km` : 'active radius tiers'}. 
            The system automatically expands radius tiers when food remains unclaimed.
          </p>
        </div>
      )}
    </div>
  );
};

export default MatchedDonationsPage;
