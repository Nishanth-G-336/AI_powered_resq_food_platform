import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { BiArrowBack, BiXCircle, BiCheckCircle, BiInfoCircle, BiDownload, BiShieldQuarter } from 'react-icons/bi';
import { donorService } from '../../services/donorService';
import Loader from '../../components/common/Loader';
import Card from '../../components/common/Card';
import DonationStatusBadge from '../../components/donor/DonationStatusBadge';
import { formatDate } from '../../utils/formatters';

const CANCEL_REASONS = [
  'Food quality compromised or expired early',
  'Collected directly by local community or shelter',
  'Posted by mistake or duplicate entry',
  'Quantity or item details need correction'
];

const DonationDetailPage = () => {
  const { id } = useParams();
  const [donation, setDonation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [cancelling, setCancelling] = useState(false);
  const [showCancelModal, setShowCancelModal] = useState(false);
  const [selectedReason, setSelectedReason] = useState(CANCEL_REASONS[0]);
  const [feedbackMsg, setFeedbackMsg] = useState(null);
  const [downloadingCert, setDownloadingCert] = useState(false);

  const handleDownloadCertificate = async () => {
    setDownloadingCert(true);
    try {
      await donorService.downloadImpactCertificate(id);
    } catch (err) {
      setFeedbackMsg(err.response?.data?.detail || 'Could not generate impact certificate PDF.');
    } finally {
      setDownloadingCert(false);
    }
  };

  useEffect(() => {
    const fetchDetails = async () => {
      try {
        const found = await donorService.getDonationById(id);
        setDonation(found);
      } finally {
        setLoading(false);
      }
    };
    fetchDetails();
  }, [id]);

  const handleConfirmCancel = async () => {
    setCancelling(true);
    try {
      const res = await donorService.cancelDonation(id, selectedReason);
      setDonation(prev => ({
        ...prev,
        status: 'Cancelled',
        notes: `${prev.notes || ''} [CANCELLED: ${selectedReason}]`.trim()
      }));
      setFeedbackMsg(res.message || 'Donation cancelled successfully.');
      setShowCancelModal(false);
    } catch (err) {
      console.error('Cancel failed', err);
      setFeedbackMsg('Failed to cancel donation. Please try again.');
    } finally {
      setCancelling(false);
    }
  };

  if (loading) return <div className="h-full flex items-center justify-center py-20"><Loader size={48} /></div>;

  if (!donation) {
    return (
      <div className="text-center py-12">
        <h2 className="text-xl font-bold text-gray-800">Donation not found</h2>
        <Link to="/donor/donations" className="text-primary-600 mt-4 inline-block hover:underline">
          Back to My Donations
        </Link>
      </div>
    );
  }

  const canCancel = donation.status === 'Posted' || donation.status === 'Matched';
  const isInTransit = donation.status === 'Picked Up';
  const isCancelled = donation.status === 'Cancelled';

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-in fade-in duration-300 pb-12">
      <Link to="/donor/donations" className="inline-flex items-center text-sm font-medium text-gray-500 hover:text-gray-800 transition-colors">
        <BiArrowBack className="mr-2" size={16} />
        Back to My Donations
      </Link>

      {feedbackMsg && (
        <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 flex items-center gap-2.5 text-sm">
          <BiCheckCircle size={20} className="text-amber-600 shrink-0" />
          <span>{feedbackMsg}</span>
        </div>
      )}
      
      <Card className="overflow-hidden">
        <div className="md:flex">
          <div className="md:w-2/5 h-64 md:h-auto bg-gray-200">
            <img 
              src={donation.imageUrl} 
              alt={donation.foodType} 
              className="w-full h-full object-cover"
            />
          </div>
          <div className="p-6 md:p-8 md:w-3/5 flex flex-col justify-center">
            <div className="flex justify-between items-start mb-4">
              <div>
                <span className="text-xs font-mono text-gray-400 block mb-0.5">#{donation.id}</span>
                <h1 className="text-2xl font-bold text-gray-900">{donation.foodType}</h1>
              </div>
              <DonationStatusBadge status={donation.status} className="text-sm px-3 py-1" />
            </div>
            
            <div className="grid grid-cols-2 gap-y-4 gap-x-8 mb-6">
              <div>
                <p className="text-sm text-gray-500 mb-1">Quantity</p>
                <p className="font-medium text-gray-900">{donation.quantity} {donation.unit}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500 mb-1">Posted At</p>
                <p className="font-medium text-gray-900">{formatDate(donation.postedAt)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500 mb-1">Expires At</p>
                <p className="font-medium text-gray-900">{formatDate(donation.expiryTime)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500 mb-1">AI Freshness</p>
                <p className="font-medium text-primary-600">{donation.aiFreshness || 'Pending'}</p>
              </div>
              {donation.predictedCategory && (
                <div>
                  <p className="text-sm text-gray-500 mb-1">AI Category Suggestion</p>
                  <p className="font-medium text-gray-700 capitalize">{donation.predictedCategory.replace(/_/g, ' ')}</p>
                </div>
              )}
            </div>
            
            {donation.matchedNgo && (
              <div className="mt-2 p-3.5 bg-emerald-50 rounded-xl border border-emerald-100 flex items-center justify-between">
                <div>
                  <p className="text-xs text-emerald-700 font-semibold uppercase tracking-wider">Matched NGO Partner</p>
                  <p className="font-bold text-emerald-950 mt-0.5">{donation.matchedNgo}</p>
                </div>
                <span className="text-xs bg-emerald-200 text-emerald-800 font-medium px-2 py-0.5 rounded-full">
                  Claimed
                </span>
              </div>
            )}

            {/* In-Transit Alert */}
            {isInTransit && (
              <div className="mt-4 p-3.5 bg-blue-50 rounded-xl border border-blue-200 text-blue-900 flex items-start gap-2.5 text-xs">
                <BiInfoCircle size={18} className="shrink-0 mt-0.5 text-blue-600" />
                <div>
                  <p className="font-bold">Courier Currently En Route</p>
                  <p className="mt-0.5 text-blue-800 opacity-90">
                    Food has been picked up by volunteer courier. Direct cancellation is locked to safeguard couriers in transit.
                  </p>
                </div>
              </div>
            )}

            {/* Cancelled Alert */}
            {isCancelled && (
              <div className="mt-4 p-3.5 bg-gray-100 rounded-xl border border-gray-200 text-gray-700 flex items-start gap-2.5 text-xs">
                <BiXCircle size={18} className="shrink-0 mt-0.5 text-red-500" />
                <div>
                  <p className="font-bold text-gray-900">Donation Cancelled</p>
                  <p className="mt-0.5 text-gray-600">
                    This donation was cancelled by the donor. Available food couriers and NGOs were released.
                  </p>
                </div>
              </div>
            )}

            {/* Delivered CSR Certificate & Proof of Delivery */}
            {donation.status === 'Delivered' && (
              <div className="mt-5 p-4 bg-emerald-50 border border-emerald-200 rounded-2xl space-y-3">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div className="flex items-start gap-2.5">
                    <BiShieldQuarter size={22} className="text-emerald-700 shrink-0 mt-0.5" />
                    <div>
                      <p className="text-sm font-bold text-emerald-950">Proof of Delivery (PoD) Verified</p>
                      <p className="text-xs text-emerald-800">
                        Handover completed and logged{donation.podVerifiedAt ? ` on ${formatDate(donation.podVerifiedAt)}` : ''}. Eligible for CSR & Section 80G reporting.
                      </p>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={handleDownloadCertificate}
                    disabled={downloadingCert}
                    className="shrink-0 inline-flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold shadow-sm transition-colors cursor-pointer disabled:opacity-50"
                  >
                    <BiDownload size={16} />
                    <span>{downloadingCert ? 'Generating PDF...' : 'Download 80G / CSR Certificate'}</span>
                  </button>
                </div>

                {donation.podPhotoUrl && (
                  <div className="pt-2 border-t border-emerald-200/70 flex items-center gap-3">
                    <img
                      src={donation.podPhotoUrl}
                      alt="Proof of Delivery"
                      className="w-16 h-16 rounded-xl object-cover border border-emerald-300"
                    />
                    <div className="text-xs text-emerald-900">
                      <p className="font-semibold">NGO Handover Photo Captured</p>
                      <p className="text-emerald-700">Verified by Courier {donation.assignedVolunteer || 'Volunteer'}</p>
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Cancellation Trigger Button */}
            {canCancel && (
              <div className="mt-6 pt-4 border-t border-gray-100 flex justify-end">
                <button
                  type="button"
                  onClick={() => setShowCancelModal(true)}
                  className="px-4 py-2 rounded-xl text-xs font-semibold text-red-600 hover:text-red-700 hover:bg-red-50 border border-red-200 transition-colors flex items-center gap-1.5"
                >
                  <BiXCircle size={16} />
                  <span>Cancel Food Donation</span>
                </button>
              </div>
            )}
          </div>
        </div>
      </Card>

      {/* Cancellation Reason Modal */}
      {showCancelModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-in fade-in">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-red-100 text-red-600 flex items-center justify-center shrink-0">
                <BiXCircle size={22} />
              </div>
              <div>
                <h3 className="font-bold text-gray-900 text-lg">Cancel Food Donation?</h3>
                <p className="text-xs text-gray-500">Please provide a reason to update the rescue dispatch system.</p>
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-semibold text-gray-700 block">Select Cancellation Reason:</label>
              {CANCEL_REASONS.map(reason => (
                <label
                  key={reason}
                  className={`flex items-center gap-2.5 p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                    selectedReason === reason
                      ? 'border-red-500 bg-red-50/50 text-red-900 font-semibold'
                      : 'border-gray-200 hover:bg-gray-50 text-gray-700'
                  }`}
                >
                  <input
                    type="radio"
                    name="cancel_reason"
                    checked={selectedReason === reason}
                    onChange={() => setSelectedReason(reason)}
                    className="text-red-600 focus:ring-red-500"
                  />
                  <span>{reason}</span>
                </label>
              ))}
            </div>

            <div className="flex justify-end gap-2.5 pt-2">
              <button
                type="button"
                onClick={() => setShowCancelModal(false)}
                disabled={cancelling}
                className="px-4 py-2 rounded-xl text-xs font-semibold text-gray-700 hover:bg-gray-100 border border-gray-200"
              >
                Keep Donation
              </button>
              <button
                type="button"
                onClick={handleConfirmCancel}
                disabled={cancelling}
                className="px-4 py-2 rounded-xl text-xs font-semibold text-white bg-red-600 hover:bg-red-700 shadow-md disabled:opacity-50"
              >
                {cancelling ? 'Cancelling...' : 'Confirm Cancellation'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DonationDetailPage;
