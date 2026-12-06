import React, { useState } from 'react';
import Card from '../common/Card';
import UrgencyBadge from './UrgencyBadge';
import AcceptRejectButtons from './AcceptRejectButtons';
import { BiTime, BiMap, BiCheckCircle, BiRadar, BiRedo } from 'react-icons/bi';
import { ngoService } from '../../services/ngoService';

const MatchedDonationCard = ({ donation, onActionComplete }) => {
  const [status, setStatus] = useState('idle'); // idle, processing, accepted, rejected
  const [rerouteInfo, setRerouteInfo] = useState(null);
  const [claimOtp, setClaimOtp] = useState(donation.handoverOtp || null);

  const handleAccept = async () => {
    setStatus('processing');
    try {
      const res = await ngoService.acceptMatch(donation.id);
      if (res?.handoverOtp) setClaimOtp(res.handoverOtp);
      setStatus('accepted');
      if (onActionComplete) setTimeout(onActionComplete, 2500);
    } catch {
      setStatus('idle');
    }
  };

  const handleReject = async () => {
    setStatus('processing');
    try {
      const res = await ngoService.rejectMatch(donation.id);
      setRerouteInfo(res);
      setStatus('rejected');
      if (onActionComplete) setTimeout(onActionComplete, 2200);
    } catch {
      setStatus('idle');
    }
  };

  if (status === 'accepted') {
    return (
      <Card className="p-6 bg-emerald-50 border-emerald-200 flex flex-col items-center justify-center text-center animate-in fade-in zoom-in duration-300 min-h-[320px]">
        <BiCheckCircle className="text-emerald-500 text-5xl mb-3" />
        <h3 className="text-xl font-bold text-emerald-950 mb-1">Match Claimed!</h3>
        <p className="text-emerald-700 text-xs max-w-xs mb-3">
          Food assigned to your organization. Share the 4-digit Handover OTP below with the arriving courier to verify delivery.
        </p>
        {claimOtp && (
          <div className="px-4 py-2 bg-white border-2 border-emerald-400 rounded-xl shadow-xs">
            <span className="text-[10px] uppercase font-bold tracking-wider text-gray-500 block">NGO Handover OTP</span>
            <span className="text-2xl font-mono font-black tracking-widest text-emerald-700">{claimOtp}</span>
          </div>
        )}
      </Card>
    );
  }

  if (status === 'rejected') {
    return (
      <Card className="p-6 bg-amber-50 border-amber-200 flex flex-col items-center justify-center text-center animate-in fade-in zoom-in duration-300 min-h-[320px]">
        <div className="w-12 h-12 rounded-full bg-amber-100 text-amber-700 flex items-center justify-center mb-3">
          <BiRedo size={26} className="animate-spin" />
        </div>
        <h3 className="text-lg font-bold text-amber-950 mb-1">Declined & Auto-Rerouted</h3>
        <p className="text-amber-800 text-xs max-w-xs leading-relaxed">
          {rerouteInfo?.message || 'Match declined. Auto-rerouted to the next available NGO in the candidate queue.'}
        </p>
      </Card>
    );
  }

  return (
    <Card className="overflow-hidden flex flex-col h-full animate-in fade-in duration-300 border border-gray-200/90 shadow-sm hover:shadow-md transition-shadow">
      <div className="relative h-48 w-full">
        <img src={donation.imageUrl} alt={donation.foodType} className="w-full h-full object-cover" />
        
        {/* Urgency Badge */}
        <div className="absolute top-3 right-3">
          <UrgencyBadge urgency={donation.urgency} />
        </div>

        {/* Dynamic Radius Expansion Tier Badge */}
        {donation.expansionTier && (
          <div className="absolute bottom-3 left-3 bg-slate-900/85 backdrop-blur-md text-emerald-400 border border-slate-700 text-[10px] font-bold px-2 py-0.5 rounded-md flex items-center gap-1 shadow">
            <BiRadar size={12} className="text-emerald-400" />
            <span>{donation.expansionTier}</span>
          </div>
        )}
      </div>
      
      <div className="p-5 flex-1 flex flex-col">
        <div className="flex justify-between items-start mb-2">
          <h3 className="text-lg font-bold text-gray-900 line-clamp-1">{donation.foodType}</h3>
          <span className="bg-emerald-100 text-emerald-800 text-xs font-semibold px-2 py-0.5 rounded-full">
            {donation.aiFreshness}
          </span>
        </div>
        
        <p className="text-gray-500 text-xs mb-4 font-medium">From: <strong className="text-gray-700 font-semibold">{donation.donorName}</strong></p>
        
        <div className="space-y-2 mb-4 flex-1">
          <div className="flex items-center text-xs text-gray-600">
            <span className="font-semibold text-gray-700 w-24">Quantity:</span>
            <span className="font-medium text-gray-900">{donation.quantity} {donation.unit}</span>
          </div>
          <div className="flex items-center text-xs text-gray-600">
            <BiMap className="mr-2 text-emerald-600 shrink-0" size={15} />
            <span>{donation.distance} away {donation.pickupLocation ? `• ${donation.pickupLocation}` : ''}</span>
          </div>
          <div className="flex items-center text-xs text-gray-600">
            <BiTime className="mr-2 text-amber-600 shrink-0" size={15} />
            <span>Expires: {donation.expiryTime ? new Date(donation.expiryTime).toLocaleString(undefined, {
              month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit'
            }) : 'Within 4-6 hrs'}</span>
          </div>
        </div>
        
        <AcceptRejectButtons 
          onAccept={handleAccept} 
          onReject={handleReject} 
          isProcessing={status === 'processing'}
        />
      </div>
    </Card>
  );
};

export default MatchedDonationCard;
