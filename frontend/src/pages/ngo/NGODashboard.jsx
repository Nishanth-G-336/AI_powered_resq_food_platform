import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Card from '../../components/common/Card';
import UrgencyBadge from '../../components/ngo/UrgencyBadge';
import { useMatchedDonations } from '../../hooks/useMatchedDonations';
import { ngoService } from '../../services/ngoService';
import { BiChevronRight, BiTime, BiCheckShield, BiTrendingUp } from 'react-icons/bi';

const NGODashboard = () => {
  const [profile, setProfile] = useState(null);
  const { donations, isLoading } = useMatchedDonations();

  useEffect(() => {
    const fetchProfile = async () => {
      const data = await ngoService.getNgoProfile();
      setProfile(data);
    };
    fetchProfile();
  }, []);

  if (isLoading || !profile) {
    return <div className="flex justify-center py-20"><div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-500"></div></div>;
  }

  // Get top 3 urgent donations for quick view
  const recentMatches = donations.slice(0, 3);

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Welcome, {profile.name}!</h1>
        <p className="text-gray-500 mt-1">Here's your food rescue overview for today.</p>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="p-6 bg-amber-50 border-amber-100">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-amber-100 rounded-lg text-amber-600">
              <BiTime size={24} />
            </div>
            <div>
              <p className="text-sm font-medium text-amber-800">Pending Matches</p>
              <h3 className="text-2xl font-bold text-amber-900">{donations.length}</h3>
            </div>
          </div>
        </Card>
        
        <Card className="p-6 bg-green-50 border-green-100">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-green-100 rounded-lg text-green-600">
              <BiCheckShield size={24} />
            </div>
            <div>
              <p className="text-sm font-medium text-green-800">Accepted Today</p>
              <h3 className="text-2xl font-bold text-green-900">12</h3>
            </div>
          </div>
        </Card>

        <Card className="p-6 bg-blue-50 border-blue-100">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-blue-100 rounded-lg text-blue-600">
              <BiTrendingUp size={24} />
            </div>
            <div>
              <p className="text-sm font-medium text-blue-800">Total Received (Month)</p>
              <h3 className="text-2xl font-bold text-blue-900">345 kg</h3>
            </div>
          </div>
        </Card>
      </div>

      {/* Recent Matched Donations */}
      <div className="mt-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-gray-900">Urgent Matches</h2>
          <Link to="/ngo/matches" className="text-primary-600 hover:text-primary-700 font-medium text-sm flex items-center">
            View All Matches <BiChevronRight size={20} />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {recentMatches.map(donation => (
            <Card key={donation.id} className="p-5 flex flex-col h-full border-l-4 border-l-red-500">
              <div className="flex justify-between items-start mb-3">
                <h3 className="font-semibold text-gray-900 line-clamp-1">{donation.foodType}</h3>
                <UrgencyBadge urgency={donation.urgency} />
              </div>
              <div className="text-sm text-gray-600 space-y-1 mb-4 flex-1">
                <p>From: <span className="font-medium text-gray-800">{donation.donorName}</span></p>
                <p>Distance: {donation.distance}</p>
                <p className="text-red-600 font-medium text-xs mt-2">
                  Expires: {donation.expiryTime ? new Date(donation.expiryTime).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}) : 'Within 4-6 hrs'}
                </p>
              </div>
              <Link to="/ngo/matches" className="text-center w-full bg-primary-50 text-primary-700 py-2 rounded font-medium hover:bg-primary-100 transition-colors text-sm">
                Review Match
              </Link>
            </Card>
          ))}
          
          {recentMatches.length === 0 && (
            <div className="col-span-3 text-center py-10 text-gray-500 bg-white rounded-xl border border-gray-200">
              No pending matches right now. Check back later!
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default NGODashboard;
