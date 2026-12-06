import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  BiPhoneCall,
  BiStore,
  BiBuildingHouse,
  BiCheckCircle,
  BiArrowBack,
  BiPackage,
  BiNavigation,
  BiInfoCircle,
  BiCheck,
  BiCamera,
  BiLockAlt,
  BiErrorCircle
} from 'react-icons/bi';
import Card from '../../components/common/Card';
import UrgencyBadge from '../../components/ngo/UrgencyBadge';
import DeliveryStepper from '../../components/volunteer/DeliveryStepper';
import MapView from '../../components/volunteer/MapView';
import RouteSummaryCard from '../../components/volunteer/RouteSummaryCard';
import { useVolunteerPickups } from '../../hooks/useVolunteerPickups';
import { uploadService } from '../../services/uploadService';

const ActivePickupPage = () => {
  const navigate = useNavigate();
  const {
    activePickup,
    isLoading,
    actionLoading,
    confirmPickup,
    confirmDelivery,
    dismissCompletedDelivery
  } = useVolunteerPickups();

  const [deliverySuccessModal, setDeliverySuccessModal] = useState(false);
  const [showPodModal, setShowPodModal] = useState(false);
  const [podOtp, setPodOtp] = useState('');
  const [podFile, setPodFile] = useState(null);
  const [podPreview, setPodPreview] = useState(null);
  const [podError, setPodError] = useState('');
  const [podSubmitting, setPodSubmitting] = useState(false);

  const handleStageAction = async () => {
    if (!activePickup) return;

    if (activePickup.stage === 'ASSIGNED') {
      await confirmPickup();
    } else if (activePickup.stage === 'PICKED_UP') {
      setPodError('');
      setShowPodModal(true);
    }
  };

  const handlePodPhotoChange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setPodFile(file);
    setPodPreview(URL.createObjectURL(file));
    setPodError('');
  };

  const handleSubmitPod = async (e) => {
    e.preventDefault();
    setPodError('');
    if (!podOtp || podOtp.trim().length !== 4) {
      setPodError('Please enter the 4-digit Handover OTP from the NGO staff.');
      return;
    }
    if (!podFile) {
      setPodError('Please upload a Proof of Delivery handover photo.');
      return;
    }

    setPodSubmitting(true);
    try {
      const uploadRes = await uploadService.uploadImage(podFile, 'pod');
      const photoUrl = uploadRes?.fullUrl || uploadRes?.url;
      const res = await confirmDelivery({ otp: podOtp.trim(), podPhotoUrl: photoUrl });
      if (res?.success) {
        setShowPodModal(false);
        setDeliverySuccessModal(true);
      } else {
        setPodError(res?.error || 'OTP verification failed. Please double check with the NGO.');
      }
    } catch (err) {
      setPodError(err.response?.data?.detail || 'Failed to upload PoD photo.');
    } finally {
      setPodSubmitting(false);
    }
  };

  const handleFinishDelivery = async () => {
    await dismissCompletedDelivery();
    setDeliverySuccessModal(false);
    navigate('/volunteer');
  };

  if (isLoading) {
    return (
      <div className="flex justify-center items-center py-24">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-emerald-600"></div>
      </div>
    );
  }

  // Empty state if no active pickup exists
  if (!activePickup) {
    return (
      <div className="py-12 px-4 max-w-xl mx-auto text-center animate-in fade-in">
        <div className="w-16 h-16 bg-emerald-50 text-emerald-600 rounded-2xl flex items-center justify-center mx-auto mb-4">
          <BiNavigation size={32} />
        </div>
        <h2 className="text-2xl font-bold text-gray-900">No Active Pickup in Progress</h2>
        <p className="text-gray-500 text-sm mt-2">
          You currently have no active food rescue assignment. Head over to the dashboard to monitor new incoming tasks or test with a simulated assignment.
        </p>
        <div className="mt-6 flex flex-col sm:flex-row items-center justify-center gap-3">
          <Link
            to="/volunteer"
            className="w-full sm:w-auto px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-sm transition-colors"
          >
            Go to Volunteer Dashboard
          </Link>
          <Link
            to="/volunteer/history"
            className="w-full sm:w-auto px-5 py-2.5 rounded-xl border border-gray-300 bg-white text-gray-700 hover:bg-gray-50 font-semibold text-sm transition-colors"
          >
            View Past Deliveries
          </Link>
        </div>
      </div>
    );
  }

  const isAssigned = activePickup.stage === 'ASSIGNED';
  const isPickedUp = activePickup.stage === 'PICKED_UP';
  const isDelivered = activePickup.stage === 'DELIVERED';

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-16">
      {/* Top Breadcrumb & Task Header */}
      <div>
        <Link
          to="/volunteer"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-700 hover:text-emerald-800 mb-3"
        >
          <BiArrowBack size={16} />
          <span>Back to Dashboard</span>
        </Link>

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-xs font-bold px-2.5 py-1 rounded-md bg-gray-100 text-gray-800">
                {activePickup.id}
              </span>
              <h1 className="text-xl sm:text-2xl font-extrabold text-gray-900">
                Active Rescue Delivery
              </h1>
              <UrgencyBadge urgency={activePickup.urgency} />
            </div>
            <p className="text-xs sm:text-sm text-gray-500 mt-1">
              Food: <strong className="text-gray-900 font-semibold">{activePickup.foodType}</strong> ({activePickup.quantity} {activePickup.unit})
            </p>
          </div>

          {/* Quick Stage Status */}
          <div className="shrink-0">
            <span className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold uppercase tracking-wider ${
              isDelivered
                ? 'bg-emerald-100 text-emerald-800'
                : isPickedUp
                ? 'bg-blue-100 text-blue-800'
                : 'bg-amber-100 text-amber-800'
            }`}>
              <span className="w-2 h-2 rounded-full bg-current animate-pulse"></span>
              {isDelivered ? 'Delivery Completed' : isPickedUp ? 'En Route to NGO' : 'Heading to Pickup'}
            </span>
          </div>
        </div>
      </div>

      {/* Progress Stepper */}
      <DeliveryStepper currentStage={activePickup.stage} />

      {/* Map View & Route Guidance */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Interactive Map Placeholder */}
        <div className="lg:col-span-2 space-y-4">
          <MapView pickup={activePickup} />

          {/* Dynamic Stage Guidance Notice */}
          <div className={`p-4 rounded-xl border flex items-start gap-3 ${
            isAssigned
              ? 'bg-amber-50/80 border-amber-200 text-amber-900'
              : isPickedUp
              ? 'bg-blue-50/80 border-blue-200 text-blue-900'
              : 'bg-emerald-50/80 border-emerald-200 text-emerald-900'
          }`}>
            <BiInfoCircle size={20} className="shrink-0 mt-0.5" />
            <div className="text-xs sm:text-sm">
              <p className="font-bold">
                {isAssigned
                  ? `Next Step: Drive to ${activePickup.donorName} (${activePickup.volunteerDistanceToDonor})`
                  : isPickedUp
                  ? `Next Step: Deliver collected food to ${activePickup.ngoName} (${activePickup.donorToNgoDistance})`
                  : `Food successfully delivered to ${activePickup.ngoName}!`}
              </p>
              <p className="mt-0.5 opacity-90">
                {isAssigned
                  ? 'Verify items with kitchen staff, pack securely into transport bags, and tap Confirm Pickup.'
                  : isPickedUp
                  ? 'Deliver to the NGO contact person, inspect food state together, and confirm delivery.'
                  : 'Great job! Your delivery has rescued surplus food from going to waste.'}
              </p>
            </div>
          </div>
        </div>

        {/* Right Column: Route Waypoint Details */}
        <div className="space-y-4">
          <RouteSummaryCard pickup={activePickup} />
        </div>
      </div>

      {/* Contact Info Cards (Donor & NGO) with tap-to-call */}
      <div className="space-y-3">
        <h3 className="text-base font-bold text-gray-900">Contact Information (Tap to Call)</h3>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Donor Contact Card */}
          <Card className={`p-4 sm:p-5 border transition-all ${
            isAssigned ? 'border-emerald-300 ring-2 ring-emerald-100 bg-white' : 'border-gray-200 bg-gray-50/70'
          }`}>
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-start gap-3">
                <div className="p-2.5 bg-emerald-100 text-emerald-700 rounded-xl shrink-0">
                  <BiStore size={22} />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200">
                      Donor (Pickup)
                    </span>
                    {isAssigned && (
                      <span className="text-[10px] font-bold text-amber-700 bg-amber-50 px-2 py-0.5 rounded">
                        Current Destination
                      </span>
                    )}
                  </div>
                  <h4 className="text-base font-bold text-gray-900 mt-1">{activePickup.donorName}</h4>
                  <p className="text-xs text-gray-500 mt-0.5">{activePickup.donorAddress}</p>
                  <p className="text-xs text-gray-600 mt-1">
                    Contact: <span className="font-semibold text-gray-900">{activePickup.donorContactPerson}</span>
                  </p>
                </div>
              </div>

              {/* Tap-to-Call Link */}
              <a
                href={`tel:${activePickup.donorPhone}`}
                className="shrink-0 flex items-center gap-1.5 px-3 py-2 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 font-bold text-xs rounded-xl border border-emerald-200 transition-colors shadow-2xs"
                title={`Call ${activePickup.donorName}`}
              >
                <BiPhoneCall size={16} />
                <span className="hidden sm:inline">Call Donor</span>
              </a>
            </div>
          </Card>

          {/* NGO Contact Card */}
          <Card className={`p-4 sm:p-5 border transition-all ${
            isPickedUp ? 'border-blue-300 ring-2 ring-blue-100 bg-white' : 'border-gray-200 bg-gray-50/70'
          }`}>
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-start gap-3">
                <div className="p-2.5 bg-blue-100 text-blue-700 rounded-xl shrink-0">
                  <BiBuildingHouse size={22} />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200">
                      NGO (Dropoff)
                    </span>
                    {isPickedUp && (
                      <span className="text-[10px] font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded">
                        Current Destination
                      </span>
                    )}
                  </div>
                  <h4 className="text-base font-bold text-gray-900 mt-1">{activePickup.ngoName}</h4>
                  <p className="text-xs text-gray-500 mt-0.5">{activePickup.ngoAddress}</p>
                  <p className="text-xs text-gray-600 mt-1">
                    Contact: <span className="font-semibold text-gray-900">{activePickup.ngoContactPerson}</span>
                  </p>
                </div>
              </div>

              {/* Tap-to-Call Link */}
              <a
                href={`tel:${activePickup.ngoPhone}`}
                className="shrink-0 flex items-center gap-1.5 px-3 py-2 bg-blue-50 hover:bg-blue-100 text-blue-700 font-bold text-xs rounded-xl border border-blue-200 transition-colors shadow-2xs"
                title={`Call ${activePickup.ngoName}`}
              >
                <BiPhoneCall size={16} />
                <span className="hidden sm:inline">Call NGO</span>
              </a>
            </div>
          </Card>
        </div>
      </div>

      {/* Stage Action Bar (Sticky or Bottom Action Card) */}
      <div className="sticky bottom-4 z-20">
        <div className="bg-white/95 backdrop-blur-md border border-gray-200 rounded-2xl p-4 sm:p-5 shadow-xl flex flex-col sm:flex-row items-center justify-between gap-4">
          <div>
            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Delivery Stage Action</p>
            <p className="text-sm font-bold text-gray-900">
              {isAssigned
                ? 'Arrived at Donor location? Confirm food collection.'
                : isPickedUp
                ? 'Arrived at NGO facility? Hand over donation boxes.'
                : 'Delivery completed! Review summary.'}
            </p>
          </div>

          <div className="flex items-center gap-3 w-full sm:w-auto">
            {isAssigned && (
              <button
                type="button"
                disabled={actionLoading}
                onClick={handleStageAction}
                className="w-full sm:w-auto px-6 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md shadow-emerald-600/25 transition-all flex items-center justify-center gap-2"
              >
                <BiPackage size={20} />
                <span>{actionLoading ? 'Updating Stage...' : 'Confirm Food Pickup'}</span>
              </button>
            )}

            {isPickedUp && (
              <button
                type="button"
                disabled={actionLoading}
                onClick={handleStageAction}
                className="w-full sm:w-auto px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm shadow-md shadow-blue-600/25 transition-all flex items-center justify-center gap-2"
              >
                <BiCheck size={22} />
                <span>{actionLoading ? 'Updating Stage...' : 'Confirm Delivery to NGO'}</span>
              </button>
            )}

            {isDelivered && (
              <button
                type="button"
                onClick={() => setDeliverySuccessModal(true)}
                className="w-full sm:w-auto px-6 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md transition-all flex items-center justify-center gap-2"
              >
                <BiCheckCircle size={20} />
                <span>View Delivery Summary</span>
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Proof of Delivery (PoD) Handover OTP + Photo Verification Modal */}
      {showPodModal && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs" />
          <div className="flex min-h-full items-center justify-center p-4">
            <form
              onSubmit={handleSubmitPod}
              className="relative bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-blue-100 space-y-5 animate-in zoom-in-95"
            >
              <div className="flex items-center gap-3">
                <div className="w-11 h-11 rounded-2xl bg-blue-100 text-blue-700 flex items-center justify-center shrink-0">
                  <BiLockAlt size={24} />
                </div>
                <div>
                  <h3 className="text-lg font-extrabold text-gray-900">Proof of Delivery Verification</h3>
                  <p className="text-xs text-gray-500">Verify 4-digit NGO OTP and upload handover photo.</p>
                </div>
              </div>

              {podError && (
                <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-800 text-xs flex items-center gap-2">
                  <BiErrorCircle size={18} className="shrink-0 text-red-600" />
                  <span>{podError}</span>
                </div>
              )}

              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-gray-700 mb-1.5">
                  4-Digit NGO Handover OTP *
                </label>
                <input
                  type="text"
                  maxLength={4}
                  value={podOtp}
                  onChange={(e) => setPodOtp(e.target.value.replace(/\D/g, '').slice(0, 4))}
                  placeholder="Enter 4-digit code (e.g. 4829)"
                  className="w-full px-4 py-3 text-center text-2xl font-mono font-black tracking-[0.5em] border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-gray-700 mb-1.5">
                  Delivery Handover Photo *
                </label>
                <label className="flex flex-col items-center justify-center border-2 border-dashed border-gray-300 rounded-2xl p-4 cursor-pointer hover:bg-gray-50 transition-colors">
                  {podPreview ? (
                    <img src={podPreview} alt="PoD Preview" className="w-32 h-32 object-cover rounded-xl border border-gray-200" />
                  ) : (
                    <>
                      <BiCamera size={28} className="text-blue-600 mb-1" />
                      <span className="text-xs font-semibold text-gray-700">Click to attach handover photo</span>
                      <span className="text-[10px] text-gray-400">JPG, PNG, or WEBP</span>
                    </>
                  )}
                  <input type="file" accept="image/*" onChange={handlePodPhotoChange} className="hidden" />
                </label>
              </div>

              <div className="flex justify-end gap-2.5 pt-2">
                <button
                  type="button"
                  disabled={podSubmitting}
                  onClick={() => setShowPodModal(false)}
                  className="px-4 py-2.5 rounded-xl text-xs font-bold text-gray-700 hover:bg-gray-100 border border-gray-200 cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={podSubmitting}
                  className="px-5 py-2.5 rounded-xl text-xs font-bold text-white bg-blue-600 hover:bg-blue-700 shadow-md cursor-pointer disabled:opacity-50"
                >
                  {podSubmitting ? 'Verifying PoD...' : 'Verify OTP & Complete Delivery'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delivery Success Modal */}
      {(deliverySuccessModal || isDelivered) && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs transition-opacity animate-in fade-in" />
          
          <div className="flex min-h-full items-center justify-center p-4 text-center sm:p-0">
            <div className="relative transform overflow-hidden rounded-3xl bg-white text-left shadow-2xl transition-all sm:my-8 sm:w-full sm:max-w-md border border-emerald-100 p-6 sm:p-8 animate-in zoom-in-95">
              
              <div className="w-16 h-16 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mx-auto mb-4 ring-8 ring-emerald-50">
                <BiCheckCircle size={36} />
              </div>

              <div className="text-center">
                <span className="text-xs font-bold uppercase tracking-wider text-emerald-700 bg-emerald-50 px-3 py-1 rounded-full">
                  Mission Accomplished
                </span>
                <h3 className="text-xl sm:text-2xl font-extrabold text-gray-900 mt-2">
                  Delivery Confirmed!
                </h3>
                <p className="text-xs sm:text-sm text-gray-500 mt-1">
                  Food rescue transaction completed and logged into platform records.
                </p>
              </div>

              {/* Delivery Summary Details */}
              <div className="mt-6 bg-gray-50 rounded-2xl p-4 border border-gray-100 space-y-2 text-xs sm:text-sm">
                <div className="flex justify-between py-1 border-b border-gray-200/60">
                  <span className="text-gray-500">Delivered Item</span>
                  <span className="font-bold text-gray-900">{activePickup.foodType}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-gray-200/60">
                  <span className="text-gray-500">Quantity</span>
                  <span className="font-bold text-emerald-700">{activePickup.quantity} {activePickup.unit}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-gray-200/60">
                  <span className="text-gray-500">Delivered To</span>
                  <span className="font-bold text-gray-900">{activePickup.ngoName}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-gray-200/60">
                  <span className="text-gray-500">Donor Source</span>
                  <span className="font-semibold text-gray-700">{activePickup.donorName}</span>
                </div>
                <div className="flex justify-between py-1">
                  <span className="text-gray-500">Route Covered</span>
                  <span className="font-semibold text-gray-900">{activePickup.totalDistance}</span>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="mt-6 flex flex-col gap-2.5">
                <button
                  type="button"
                  onClick={handleFinishDelivery}
                  className="w-full py-3 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-md transition-all flex items-center justify-center gap-2"
                >
                  <span>Complete & Return to Dashboard</span>
                </button>
                <Link
                  to="/volunteer/history"
                  onClick={handleFinishDelivery}
                  className="w-full py-2.5 px-4 text-center rounded-xl border border-gray-200 text-gray-700 hover:bg-gray-50 font-semibold text-xs transition-colors"
                >
                  View Delivery History
                </Link>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ActivePickupPage;
