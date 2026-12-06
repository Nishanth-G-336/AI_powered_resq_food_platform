import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { BiPlus, BiPackage, BiCheckShield, BiSend } from 'react-icons/bi';
import { donorService } from '../../services/donorService';
import Loader from '../../components/common/Loader';
import DonationCard from '../../components/donor/DonationCard';

const DonorDashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadDashboard = async () => {
      try {
        const stats = await donorService.getDashboardStats();
        setData(stats);
      } catch (error) {
        console.error("Failed to fetch stats", error);
      } finally {
        setLoading(false);
      }
    };
    loadDashboard();
  }, []);

  if (loading) return <div className="h-full flex items-center justify-center"><Loader size={48} /></div>;
  if (!data) return <div>Failed to load dashboard.</div>;

  const statCards = [
    { title: 'Total Donations', value: data.stats.total, icon: <BiPackage size={24} />, color: 'text-blue-600', bg: 'bg-blue-100' },
    { title: 'Pending Match', value: data.stats.pending, icon: <BiCheckShield size={24} />, color: 'text-amber-600', bg: 'bg-amber-100' },
    { title: 'Successfully Delivered', value: data.stats.delivered, icon: <BiSend size={24} />, color: 'text-primary-600', bg: 'bg-primary-100' },
  ];

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Welcome back, {data.donorName}! 👋</h1>
          <p className="text-gray-500 mt-1">Here is the overview of your food rescue impact.</p>
        </div>
        <Link 
          to="/donor/post" 
          className="inline-flex items-center justify-center px-5 py-2.5 bg-primary-600 text-white rounded-lg font-medium hover:bg-primary-700 transition-colors shadow-sm focus:ring-2 focus:ring-primary-500 focus:ring-offset-2"
        >
          <BiPlus size={20} className="mr-2" />
          Post New Food
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {statCards.map((stat, idx) => (
          <div key={idx} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 flex items-center gap-4 hover:shadow-md transition-shadow">
            <div className={`p-4 rounded-full ${stat.bg} ${stat.color}`}>
              {stat.icon}
            </div>
            <div>
              <p className="text-sm font-medium text-gray-500">{stat.title}</p>
              <h3 className="text-2xl font-bold text-gray-900 mt-1">{stat.value}</h3>
            </div>
          </div>
        ))}
      </div>

      <div>
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-bold text-gray-900">Recent Donations</h2>
          <Link to="/donor/donations" className="text-sm font-medium text-primary-600 hover:text-primary-700">
            View All →
          </Link>
        </div>
        
        {data.recentDonations.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {data.recentDonations.map(donation => (
              <DonationCard key={donation.id} donation={donation} />
            ))}
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-100 p-12 text-center">
            <BiPackage size={48} className="mx-auto text-gray-300 mb-4" />
            <h3 className="text-lg font-medium text-gray-900">No donations yet</h3>
            <p className="text-gray-500 mt-1">Start making an impact by posting your first food donation.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default DonorDashboard;
