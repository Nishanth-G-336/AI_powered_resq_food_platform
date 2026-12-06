import React, { useState, useEffect } from 'react';
import { BiSearch, BiTrash, BiHistory, BiPackage } from 'react-icons/bi';
import Card from '../../components/common/Card';
import { adminService } from '../../services/adminService';

const AdminAuditLogPage = () => {
  const [activeView, setActiveView] = useState('donations'); // 'donations' | 'events'
  const [donations, setDonations] = useState([]);
  const [auditEvents, setAuditEvents] = useState([]);
  const [statusFilter, setStatusFilter] = useState('All');
  const [searchTerm, setSearchTerm] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [deletingId, setDeletingId] = useState(null);

  const fetchDonations = async () => {
    setIsLoading(true);
    try {
      const data = await adminService.getAllDonations(statusFilter, searchTerm);
      setDonations(data);
    } catch {
      setDonations([]);
    } finally {
      setIsLoading(false);
    }
  };

  const fetchAuditEvents = async () => {
    setIsLoading(true);
    try {
      const data = await adminService.getAuditLogs(80);
      setAuditEvents(data);
    } catch {
      setAuditEvents([]);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (activeView === 'donations') {
      fetchDonations();
    } else {
      fetchAuditEvents();
    }
  }, [statusFilter, activeView]);

  const handleSearch = (e) => {
    e.preventDefault();
    fetchDonations();
  };

  const handleDelete = async (donationId) => {
    if (!window.confirm(`Are you sure you want to remove Donation #${donationId}? This will delete the record from PostgreSQL.`)) {
      return;
    }
    setDeletingId(donationId);
    try {
      await adminService.deleteDonation(donationId);
      await fetchDonations();
    } finally {
      setDeletingId(null);
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'Delivered':
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">Delivered</span>;
      case 'Picked Up':
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-blue-100 text-blue-800">Picked Up</span>;
      case 'Matched':
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-purple-100 text-purple-800">Matched</span>;
      case 'Posted':
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-100 text-amber-800">Posted</span>;
      case 'Expired':
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-rose-100 text-rose-800">Expired</span>;
      default:
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-gray-100 text-gray-800">{status}</span>;
    }
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-12">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-gray-900">
            Master Food Rescue Audit Log
          </h1>
          <p className="text-gray-500 text-sm mt-1">
            End-to-end transaction ledger and immutable system audit events persisted in PostgreSQL.
          </p>
        </div>

        <div className="inline-flex bg-white p-1 rounded-xl border border-gray-200 shadow-2xs self-start">
          <button
            type="button"
            onClick={() => setActiveView('donations')}
            className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-bold transition-all cursor-pointer ${
              activeView === 'donations' ? 'bg-purple-600 text-white shadow-xs' : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            <BiPackage size={16} />
            <span>Donation Ledger</span>
          </button>
          <button
            type="button"
            onClick={() => setActiveView('events')}
            className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-bold transition-all cursor-pointer ${
              activeView === 'events' ? 'bg-purple-600 text-white shadow-xs' : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            <BiHistory size={16} />
            <span>Immutable Audit Trail</span>
          </button>
        </div>
      </div>

      {activeView === 'donations' && (
        <>
          <div className="flex flex-col sm:flex-row gap-4 justify-between items-stretch sm:items-center">
            <div className="flex items-center gap-1 bg-white p-1 rounded-xl border border-gray-200 shadow-2xs overflow-x-auto">
              {['All', 'Posted', 'Matched', 'Picked Up', 'Delivered', 'Cancelled', 'Expired'].map((s) => (
                <button
                  key={s}
                  onClick={() => setStatusFilter(s)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-bold whitespace-nowrap transition-all cursor-pointer ${
                    statusFilter === s
                      ? 'bg-purple-600 text-white shadow-xs'
                      : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                  }`}
                >
                  {s}
                </button>
              ))}
            </div>

            <form onSubmit={handleSearch} className="relative sm:w-72">
              <input
                type="text"
                placeholder="Search food, NGO, volunteer..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-9 pr-4 py-2 border border-gray-300 rounded-xl text-xs placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
              <BiSearch size={18} className="absolute left-3 top-2.5 text-gray-400" />
            </form>
          </div>

          <Card className="overflow-hidden shadow-xs">
            {isLoading ? (
              <div className="flex justify-center py-16">
                <div className="h-8 w-8 animate-spin rounded-full border-4 border-purple-600 border-t-transparent"></div>
              </div>
            ) : donations.length === 0 ? (
              <div className="text-center py-16 text-gray-500 text-sm">
                No donation records found.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200 text-sm">
                  <thead className="bg-gray-50/80">
                    <tr>
                      <th className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">ID</th>
                      <th className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Food & Quantity</th>
                      <th className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Pickup Location</th>
                      <th className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Matched NGO</th>
                      <th className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Volunteer</th>
                      <th className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Status</th>
                      <th className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Logged At</th>
                      <th className="px-6 py-3.5 text-right text-xs font-bold text-gray-500 uppercase tracking-wider">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-100">
                    {donations.map((d) => (
                      <tr key={d.id} className="hover:bg-gray-50/80 transition-colors">
                        <td className="px-6 py-4 whitespace-nowrap font-mono text-xs font-bold text-gray-700">#{d.id}</td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <p className="font-bold text-gray-900">{d.foodType}</p>
                          <p className="text-xs text-purple-700 font-semibold">{d.quantity} {d.unit}</p>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-xs text-gray-600">{d.pickupLocation || '—'}</td>
                        <td className="px-6 py-4 whitespace-nowrap text-xs text-gray-800 font-medium">{d.matchedNgo || 'Unassigned'}</td>
                        <td className="px-6 py-4 whitespace-nowrap text-xs text-gray-800 font-medium">{d.assignedVolunteer || 'Unassigned'}</td>
                        <td className="px-6 py-4 whitespace-nowrap">{getStatusBadge(d.status)}</td>
                        <td className="px-6 py-4 whitespace-nowrap text-xs text-gray-500">
                          {d.createdAt ? new Date(d.createdAt).toLocaleDateString() : 'Today'}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-right">
                          <button
                            type="button"
                            disabled={deletingId === d.id}
                            onClick={() => handleDelete(d.id)}
                            className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                            title="Remove donation"
                          >
                            <BiTrash size={16} />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>
        </>
      )}

      {activeView === 'events' && (
        <Card className="overflow-hidden shadow-xs">
          {isLoading ? (
            <div className="flex justify-center py-16">
              <div className="h-8 w-8 animate-spin rounded-full border-4 border-purple-600 border-t-transparent"></div>
            </div>
          ) : auditEvents.length === 0 ? (
            <div className="text-center py-16 text-gray-500 text-sm">No audit trail events recorded yet.</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200 text-xs">
                <thead className="bg-gray-50/80">
                  <tr>
                    <th className="px-5 py-3 text-left font-bold text-gray-500 uppercase">Timestamp</th>
                    <th className="px-5 py-3 text-left font-bold text-gray-500 uppercase">Action</th>
                    <th className="px-5 py-3 text-left font-bold text-gray-500 uppercase">Actor</th>
                    <th className="px-5 py-3 text-left font-bold text-gray-500 uppercase">Donation</th>
                    <th className="px-5 py-3 text-left font-bold text-gray-500 uppercase">Details</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-100">
                  {auditEvents.map((ev) => (
                    <tr key={ev.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3 whitespace-nowrap text-gray-500">
                        {ev.createdAt ? new Date(ev.createdAt).toLocaleString() : '—'}
                      </td>
                      <td className="px-5 py-3 whitespace-nowrap">
                        <span className="px-2 py-0.5 rounded bg-purple-50 text-purple-800 border border-purple-200 font-mono font-bold">
                          {ev.action}
                        </span>
                      </td>
                      <td className="px-5 py-3 whitespace-nowrap font-medium text-gray-800">
                        {ev.userEmail} ({ev.userRole})
                      </td>
                      <td className="px-5 py-3 whitespace-nowrap font-mono text-gray-600">
                        {ev.donationId ? `#${ev.donationId}` : '—'}
                      </td>
                      <td className="px-5 py-3 text-gray-700">{ev.details}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      )}
    </div>
  );
};

export default AdminAuditLogPage;
