import React, { useState, useEffect } from 'react';
import { BiFilterAlt, BiNavigation, BiCheckShield, BiStore, BiBuildingHouse } from 'react-icons/bi';
import Card from '../../components/common/Card';
import { volunteerService } from '../../services/volunteerService';

const DeliveryHistoryPage = () => {
  const [history, setHistory] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [filter, setFilter] = useState('All');

  useEffect(() => {
    const fetchHistory = async () => {
      setIsLoading(true);
      // TODO: Replace with real API call
      const data = await volunteerService.getDeliveryHistory();
      setHistory(data);
      setIsLoading(false);
    };
    fetchHistory();
  }, []);

  const filteredHistory = filter === 'All'
    ? history
    : history.filter((item) => item.status === filter);

  const deliveredCount = history.filter((item) => item.status === 'Delivered').length;
  const cancelledCount = history.filter((item) => item.status === 'Cancelled').length;

  if (isLoading) {
    return (
      <div className="flex justify-center items-center py-24">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-emerald-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-12">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-gray-900">Delivery History</h1>
          <p className="text-gray-500 text-sm mt-1">
            Complete record of your past food rescue pickups and successful deliveries.
          </p>
        </div>

        {/* Filter Dropdown */}
        <div className="flex items-center gap-2 bg-white border border-gray-300 rounded-xl px-3.5 py-2 shadow-xs self-start sm:self-auto">
          <BiFilterAlt className="text-gray-400" size={18} />
          <label htmlFor="history-status-filter" className="sr-only">Filter past deliveries by status</label>
          <select
            id="history-status-filter"
            className="bg-transparent text-sm font-semibold text-gray-700 focus:outline-none cursor-pointer pr-2"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="All">All Statuses ({history.length})</option>
            <option value="Delivered">Delivered ({deliveredCount})</option>
            <option value="Cancelled">Cancelled ({cancelledCount})</option>
          </select>
        </div>
      </div>

      {/* Summary Chips */}
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
        <div className="bg-white rounded-xl p-3 border border-gray-100 shadow-2xs flex items-center gap-3">
          <div className="p-2 rounded-lg bg-emerald-50 text-emerald-700">
            <BiCheckShield size={18} />
          </div>
          <div>
            <p className="text-[11px] text-gray-500 font-medium">Completed Deliveries</p>
            <p className="text-sm font-bold text-gray-900">{deliveredCount}</p>
          </div>
        </div>

        <div className="bg-white rounded-xl p-3 border border-gray-100 shadow-2xs flex items-center gap-3">
          <div className="p-2 rounded-lg bg-blue-50 text-blue-700">
            <BiNavigation size={18} />
          </div>
          <div>
            <p className="text-[11px] text-gray-500 font-medium">Total Logged Tasks</p>
            <p className="text-sm font-bold text-gray-900">{history.length}</p>
          </div>
        </div>

        <div className="bg-white rounded-xl p-3 border border-gray-100 shadow-2xs col-span-2 sm:col-span-1 flex items-center gap-3">
          <div className="p-2 rounded-lg bg-amber-50 text-amber-700">
            <BiStore size={18} />
          </div>
          <div>
            <p className="text-[11px] text-gray-500 font-medium">Filtered Deliveries</p>
            <p className="text-sm font-bold text-gray-900">{filteredHistory.length}</p>
          </div>
        </div>
      </div>

      {/* Desktop Table View */}
      <Card className="overflow-hidden shadow-xs hidden md:block">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50/80">
              <tr>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Date & Time
                </th>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Donor (Pickup)
                </th>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  NGO (Dropoff)
                </th>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Food Type & Qty
                </th>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Distance
                </th>
                <th scope="col" className="px-6 py-3.5 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Status
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-100">
              {filteredHistory.length > 0 ? (
                filteredHistory.map((item) => (
                  <tr key={item.id} className="hover:bg-gray-50/80 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap text-xs text-gray-600">
                      <p className="font-semibold text-gray-900">{new Date(item.date).toLocaleDateString()}</p>
                      <p className="text-gray-400">{item.time || item.duration || 'Completed'}</p>
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      <div className="flex items-center gap-1.5 font-semibold">
                        <BiStore className="text-emerald-600 shrink-0" size={16} />
                        <span>{item.donorName}</span>
                      </div>
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      <div className="flex items-center gap-1.5 font-semibold">
                        <BiBuildingHouse className="text-blue-600 shrink-0" size={16} />
                        <span>{item.ngoName}</span>
                      </div>
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      <p className="font-medium text-gray-900">{item.foodType}</p>
                      <span className="text-xs text-emerald-700 font-semibold bg-emerald-50 px-2 py-0.5 rounded">
                        {item.quantity} {item.unit}
                      </span>
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap text-xs font-semibold text-gray-700">
                      {item.distance}
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap">
                      <span
                        className={`px-3 py-1 inline-flex text-xs leading-5 font-bold rounded-full ${
                          item.status === 'Delivered'
                            ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                            : 'bg-red-100 text-red-800 border border-red-200'
                        }`}
                      >
                        {item.status}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6" className="px-6 py-12 text-center text-gray-500 text-sm">
                    No past deliveries found matching the "{filter}" status filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>

      {/* Mobile-Friendly Cards View (Shown on screens < md) */}
      <div className="space-y-3 md:hidden">
        {filteredHistory.length > 0 ? (
          filteredHistory.map((item) => (
            <Card key={item.id} className="p-4 shadow-2xs border border-gray-100">
              <div className="flex items-start justify-between gap-2 pb-2.5 border-b border-gray-100">
                <div>
                  <p className="text-xs text-gray-500 font-medium">
                    {new Date(item.date).toLocaleDateString()} {item.time && `• ${item.time}`}
                  </p>
                  <h4 className="text-sm font-bold text-gray-900 mt-0.5">{item.foodType}</h4>
                </div>
                <span
                  className={`px-2.5 py-0.5 text-xs font-bold rounded-full shrink-0 ${
                    item.status === 'Delivered'
                      ? 'bg-emerald-100 text-emerald-800'
                      : 'bg-red-100 text-red-800'
                  }`}
                >
                  {item.status}
                </span>
              </div>

              <div className="mt-3 space-y-1.5 text-xs">
                <div className="flex items-center justify-between text-gray-600">
                  <span className="flex items-center gap-1">
                    <BiStore className="text-emerald-600" size={14} />
                    <span>From: <strong>{item.donorName}</strong></span>
                  </span>
                  <span className="font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                    {item.quantity} {item.unit}
                  </span>
                </div>

                <div className="flex items-center justify-between text-gray-600">
                  <span className="flex items-center gap-1">
                    <BiBuildingHouse className="text-blue-600" size={14} />
                    <span>To: <strong>{item.ngoName}</strong></span>
                  </span>
                  <span className="text-gray-500">{item.distance}</span>
                </div>
              </div>
            </Card>
          ))
        ) : (
          <Card className="p-8 text-center text-gray-500 text-sm">
            No past deliveries found matching the "{filter}" status filter.
          </Card>
        )}
      </div>
    </div>
  );
};

export default DeliveryHistoryPage;
