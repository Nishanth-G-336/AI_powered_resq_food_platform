import React, { useState, useMemo } from 'react';
import { useDonations } from '../../hooks/useDonations';
import Loader from '../../components/common/Loader';
import DonationCard from '../../components/donor/DonationCard';
import { DONATION_STATUS } from '../../utils/constants';

const MyDonationsPage = () => {
  const { donations, loading } = useDonations();
  const [activeTab, setActiveTab] = useState('All');

  const tabs = ['All', DONATION_STATUS.POSTED, DONATION_STATUS.MATCHED, DONATION_STATUS.DELIVERED];

  const filteredDonations = useMemo(() => {
    if (activeTab === 'All') return donations;
    return donations.filter(d => d.status === activeTab);
  }, [donations, activeTab]);

  if (loading) return <div className="h-full flex items-center justify-center"><Loader size={48} /></div>;

  return (
    <div className="space-y-6 animate-in fade-in duration-300 h-full flex flex-col">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">My Donations</h1>
        <p className="text-gray-500 mt-1">Track and manage all your past and active food donations.</p>
      </div>

      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-6 overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`whitespace-nowrap pb-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                activeTab === tab
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              {tab}
            </button>
          ))}
        </nav>
      </div>

      <div className="flex-1 overflow-y-auto">
        {filteredDonations.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6 pb-12">
            {filteredDonations.map(donation => (
              <DonationCard key={donation.id} donation={donation} />
            ))}
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-100 p-12 text-center mt-6">
            <h3 className="text-lg font-medium text-gray-900">No donations found</h3>
            <p className="text-gray-500 mt-1">You don't have any donations matching the selected filter.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default MyDonationsPage;
