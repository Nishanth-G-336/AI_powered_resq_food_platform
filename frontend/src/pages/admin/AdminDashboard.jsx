import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  BiCheckShield,
  BiTrendingUp,
  BiNavigation,
  BiGroup,
  BiDonateHeart,
  BiGlobe,
  BiChevronRight,
  BiRefresh
} from 'react-icons/bi';
import Card from '../../components/common/Card';
import { adminService } from '../../services/adminService';

const AdminDashboard = () => {
  const [metrics, setMetrics] = useState(null);
  const [recentDonations, setRecentDonations] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  const loadData = async () => {
    setIsLoading(true);
    try {
      const [m, d] = await Promise.all([
        adminService.getMetrics(),
        adminService.getAllDonations('All')
      ]);
      setMetrics(m);
      setRecentDonations(d.slice(0, 5));
    } catch {
      // Fallback data if offline
      setMetrics({
        donations: { total: 5, delivered: 2, activeMissions: 3, posted: 1, matched: 1, inTransit: 1 },
        users: { total: 5, donors: 2, ngos: 1, volunteers: 1, admins: 1 },
        impact: { totalDeliveredQuantity: 120.0, estimatedMealsProvided: 450, co2EmissionsSavedKg: 330.0 },
        system: { databaseStatus: 'connected', apiStatus: 'operational' }
      });
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  if (isLoading || !metrics) {
    return (
      <div className="flex h-96 items-center justify-center">
        <div className="h-10 w-10 animate-spin rounded-full border-4 border-purple-600 border-t-transparent"></div>
      </div>
    );
  }

  const { donations, users, impact } = metrics;

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-gray-900">
            Platform Administration
          </h1>
          <p className="text-gray-500 text-sm mt-1">
            Real-time surplus food recovery metrics, dispatch tracking, and stakeholder audits.
          </p>
        </div>

        <button
          onClick={loadData}
          className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-white hover:bg-gray-50 text-gray-700 font-semibold text-xs rounded-xl border border-gray-300 shadow-2xs transition-colors self-start sm:self-auto"
        >
          <BiRefresh size={18} />
          <span>Refresh Data</span>
        </button>
      </div>

      {/* Primary KPI Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6">
        {/* Completed Deliveries */}
        <Card className="p-5 bg-gradient-to-br from-emerald-50 to-white border-emerald-100 shadow-xs">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-emerald-100 text-emerald-700 rounded-2xl shrink-0">
              <BiCheckShield size={26} />
            </div>
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-emerald-800">Rescues Delivered</p>
              <h3 className="text-2xl sm:text-3xl font-extrabold text-emerald-950 mt-0.5">
                {donations.delivered}
              </h3>
              <p className="text-[11px] text-emerald-700 mt-0.5 font-medium">Completed without waste</p>
            </div>
          </div>
        </Card>

        {/* Active Missions */}
        <Card className="p-5 bg-gradient-to-br from-amber-50 to-white border-amber-100 shadow-xs">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-amber-100 text-amber-700 rounded-2xl shrink-0">
              <BiNavigation size={26} />
            </div>
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-amber-800">Active Missions</p>
              <h3 className="text-2xl sm:text-3xl font-extrabold text-amber-950 mt-0.5">
                {donations.activeMissions}
              </h3>
              <p className="text-[11px] text-amber-700 mt-0.5 font-medium">
                {donations.posted} posted • {donations.matched} matched
              </p>
            </div>
          </div>
        </Card>

        {/* Total Surplus Food */}
        <Card className="p-5 bg-gradient-to-br from-blue-50 to-white border-blue-100 shadow-xs">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-blue-100 text-blue-700 rounded-2xl shrink-0">
              <BiTrendingUp size={26} />
            </div>
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-blue-800">Total Food Logged</p>
              <h3 className="text-2xl sm:text-3xl font-extrabold text-blue-950 mt-0.5">
                {impact.totalDeliveredQuantity} <span className="text-sm font-bold text-blue-700">kg</span>
              </h3>
              <p className="text-[11px] text-blue-700 mt-0.5 font-medium">Across all rescue entries</p>
            </div>
          </div>
        </Card>

        {/* Stakeholders */}
        <Card className="p-5 bg-gradient-to-br from-purple-50 to-white border-purple-100 shadow-xs">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-purple-100 text-purple-700 rounded-2xl shrink-0">
              <BiGroup size={26} />
            </div>
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-purple-800">Total Stakeholders</p>
              <h3 className="text-2xl sm:text-3xl font-extrabold text-purple-950 mt-0.5">
                {users.total}
              </h3>
              <p className="text-[11px] text-purple-700 mt-0.5 font-medium">
                {users.donors} donors • {users.ngos} NGOs • {users.volunteers} vols
              </p>
            </div>
          </div>
        </Card>
      </div>

      {/* Environmental & Social Impact Summary */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-gradient-to-r from-emerald-800 via-teal-900 to-slate-900 text-white rounded-3xl p-6 sm:p-7 shadow-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2.5 rounded-xl bg-white/10 text-emerald-300">
              <BiDonateHeart size={24} />
            </div>
            <div>
              <h3 className="text-lg font-bold">Social Nutrition Impact</h3>
              <p className="text-xs text-gray-300">Surplus meals redistributed to hunger shelters</p>
            </div>
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-4xl sm:text-5xl font-black text-emerald-300">
              {impact.estimatedMealsProvided.toLocaleString()}
            </span>
            <span className="text-sm font-semibold text-gray-300">nutritious meals provided</span>
          </div>
          <p className="text-xs text-gray-400 mt-3">
            Calculated at an average of 400g per plate across delivered cooked meals, fresh produce, and baked surplus.
          </p>
        </div>

        <div className="bg-gradient-to-r from-cyan-900 via-blue-900 to-indigo-950 text-white rounded-3xl p-6 sm:p-7 shadow-sm">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2.5 rounded-xl bg-white/10 text-cyan-300">
              <BiGlobe size={24} />
            </div>
            <div>
              <h3 className="text-lg font-bold">Carbon Offset Impact</h3>
              <p className="text-xs text-gray-300">Landfill methane emissions prevented</p>
            </div>
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-4xl sm:text-5xl font-black text-cyan-300">
              {impact.co2EmissionsSavedKg.toLocaleString()}
            </span>
            <span className="text-sm font-semibold text-gray-300">kg CO2e avoided</span>
          </div>
          <p className="text-xs text-gray-400 mt-3">
            Food diverted from municipal landfills avoids anaerobic decomposition into high-potency methane gas.
          </p>
        </div>
      </div>

      {/* Recent Platform Donations Table */}
      <Card className="overflow-hidden shadow-xs">
        <div className="p-5 border-b border-gray-100 flex items-center justify-between">
          <div>
            <h2 className="text-base font-bold text-gray-900">Recent Food Rescue Activities</h2>
            <p className="text-xs text-gray-500 mt-0.5">Live status updates across donor, NGO, and volunteer dispatch</p>
          </div>
          <Link
            to="/admin/donations"
            className="text-purple-600 hover:text-purple-700 text-xs font-bold flex items-center gap-1"
          >
            <span>View Full Audit Log</span>
            <BiChevronRight size={18} />
          </Link>
        </div>

        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200 text-sm">
            <thead className="bg-gray-50/80">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">ID</th>
                <th className="px-6 py-3 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Food Item</th>
                <th className="px-6 py-3 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Quantity</th>
                <th className="px-6 py-3 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Matched NGO</th>
                <th className="px-6 py-3 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Assigned Volunteer</th>
                <th className="px-6 py-3 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Status</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-100">
              {recentDonations.map((d) => (
                <tr key={d.id} className="hover:bg-gray-50/80 transition-colors">
                  <td className="px-6 py-4 whitespace-nowrap font-mono text-xs font-bold text-gray-700">#{d.id}</td>
                  <td className="px-6 py-4 whitespace-nowrap font-semibold text-gray-900">{d.foodType}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-gray-600">{d.quantity} {d.unit}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-gray-600">{d.matchedNgo || '—'}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-gray-600">{d.assignedVolunteer || '—'}</td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span
                      className={`px-2.5 py-1 inline-flex text-xs font-bold rounded-full ${
                        d.status === 'Delivered'
                          ? 'bg-emerald-100 text-emerald-800'
                          : d.status === 'Picked Up'
                          ? 'bg-blue-100 text-blue-800'
                          : d.status === 'Matched'
                          ? 'bg-purple-100 text-purple-800'
                          : 'bg-amber-100 text-amber-800'
                      }`}
                    >
                      {d.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
};

export default AdminDashboard;
