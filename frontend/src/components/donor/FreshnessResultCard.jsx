import React from 'react';
import Card from '../common/Card';
import { 
  BiLeaf, 
  BiTime, 
  BiFridge, 
  BiShieldQuarter, 
  BiTrendingUp, 
  BiFoodMenu 
} from 'react-icons/bi';
import Button from '../common/Button';
import { useNavigate } from 'react-router-dom';

const FreshnessResultCard = ({ aiResult, freshnessData, donation }) => {
  const navigate = useNavigate();

  const score = freshnessData?.freshnessScore ?? 85;
  const label = freshnessData?.freshnessLabel || (typeof aiResult === 'string' ? aiResult : 'Fresh & Suitable for Immediate Dispatch');
  const urgencyTier = freshnessData?.urgencyTier || 'HIGH';
  const safeWindow = freshnessData?.safeWindowHours ?? 4.5;
  const factors = freshnessData?.factors || [];

  // Determine score color badge
  const getScoreTheme = (val) => {
    if (val >= 70) return {
      badge: 'bg-emerald-100 text-emerald-800 border-emerald-300',
      text: 'text-emerald-700',
      progress: 'bg-emerald-500',
      bg: 'from-emerald-50 to-white border-emerald-200'
    };
    if (val >= 40) return {
      badge: 'bg-amber-100 text-amber-800 border-amber-300',
      text: 'text-amber-700',
      progress: 'bg-amber-500',
      bg: 'from-amber-50 to-white border-amber-200'
    };
    return {
      badge: 'bg-rose-100 text-rose-800 border-rose-300',
      text: 'text-rose-700',
      progress: 'bg-rose-500',
      bg: 'from-rose-50 to-white border-rose-200'
    };
  };

  const theme = getScoreTheme(score);

  return (
    <Card className="max-w-2xl mx-auto border-emerald-100 shadow-md overflow-hidden animate-in fade-in duration-300">
      
      {/* Top Banner */}
      <div className="bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-700 p-6 text-white text-center">
        <div className="inline-flex p-3 bg-white/20 backdrop-blur-xs rounded-full shadow-inner mb-3">
          <BiLeaf size={32} className="text-white" />
        </div>
        <h2 className="text-2xl font-black tracking-tight">Donation Successfully Logged!</h2>
        <p className="text-emerald-100 text-xs sm:text-sm mt-1 max-w-md mx-auto">
          Your donation has been persisted in the rescue database and queued for NGO matching.
        </p>

        {donation && (
          <div className="mt-4 inline-flex items-center gap-2 px-4 py-1.5 bg-white/10 rounded-full text-xs font-semibold backdrop-blur-xs">
            <BiFoodMenu size={16} />
            <span>{donation.foodType}</span>
            <span className="opacity-60">•</span>
            <span>{donation.quantity} {donation.unit}</span>
          </div>
        )}
      </div>

      <div className="p-6 md:p-8 space-y-6">
        
        {/* Freshness & Urgency Score Card */}
        <div className={`p-5 rounded-2xl border bg-gradient-to-br ${theme.bg} shadow-2xs space-y-4`}>
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-gray-100 pb-3">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-gray-500">
                Hybrid Freshness & Logistics Index
              </span>
              <h3 className="text-lg font-extrabold text-gray-900 flex items-center gap-2">
                <span>{label}</span>
              </h3>
            </div>
            
            <div className="flex items-center gap-2">
              <span className={`px-3 py-1 rounded-full text-xs font-black border ${theme.badge}`}>
                {score}% Freshness
              </span>
              <span className={`px-2.5 py-1 rounded-full text-[11px] font-bold ${
                urgencyTier === 'CRITICAL' ? 'bg-red-600 text-white' :
                urgencyTier === 'HIGH' ? 'bg-amber-500 text-white' :
                'bg-blue-600 text-white'
              }`}>
                {urgencyTier} Urgency
              </span>
            </div>
          </div>

          {/* Quick Metrics */}
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-1">
            <div className="bg-white p-3 rounded-xl border border-gray-100 shadow-3xs">
              <p className="text-[11px] font-medium text-gray-500 flex items-center gap-1">
                <BiTime size={14} className="text-emerald-600" /> Safe Window
              </p>
              <p className="text-sm sm:text-base font-extrabold text-gray-900 mt-0.5">
                ~{safeWindow} hrs
              </p>
              <p className="text-[10px] text-gray-400">redistribution limit</p>
            </div>

            <div className="bg-white p-3 rounded-xl border border-gray-100 shadow-3xs">
              <p className="text-[11px] font-medium text-gray-500 flex items-center gap-1">
                <BiTrendingUp size={14} className="text-blue-600" /> Triage Priority
              </p>
              <p className="text-sm sm:text-base font-extrabold text-gray-900 mt-0.5">
                {urgencyTier}
              </p>
              <p className="text-[10px] text-gray-400">dispatch queue rank</p>
            </div>

            <div className="bg-white p-3 rounded-xl border border-gray-100 shadow-3xs col-span-2 sm:col-span-1">
              <p className="text-[11px] font-medium text-gray-500 flex items-center gap-1">
                <BiFridge size={14} className="text-purple-600" /> Decay Method
              </p>
              <p className="text-xs font-bold text-gray-900 mt-1 truncate">
                Perishability Decay
              </p>
              <p className="text-[10px] text-gray-400">thermal + time kinetic</p>
            </div>
          </div>
        </div>

        {/* Factor Breakdown Accordion / List */}
        {factors.length > 0 && (
          <div className="space-y-2">
            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-500">
              Scientific Factor Breakdown
            </h4>
            <div className="grid grid-cols-1 gap-2">
              {factors.map((item, idx) => (
                <div key={idx} className="bg-gray-50/80 p-3 rounded-xl border border-gray-200/70 text-xs">
                  <div className="flex items-center justify-between font-semibold text-gray-800">
                    <span>{item.factor}</span>
                    <span className="text-emerald-700 font-bold">{item.value}</span>
                  </div>
                  <p className="text-[11px] text-gray-500 mt-0.5">{item.impact}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Food Safety & Uncertainty Disclaimer */}
        <div className="p-4 bg-amber-50/90 border border-amber-200 rounded-xl text-xs text-amber-900 flex items-start gap-3">
          <BiShieldQuarter size={22} className="text-amber-700 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <p className="font-bold text-amber-950">Food Safety Liability Boundary</p>
            <p className="text-[11px] text-amber-800 leading-relaxed">
              This score is an operational logistics triage estimation. Neither deep learning classifiers nor mathematical decay formulas can verify microbial safety, absence of pathogens, or biochemical freshness. <strong>Mandatory sensory verification (visual appearance, smell, temperature) by the recipient or NGO upon pickup is required prior to consumption.</strong>
            </p>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="pt-2 flex flex-col sm:flex-row gap-3">
          <Button 
            onClick={() => navigate('/donor/donations')} 
            className="flex-1 py-2.5 text-sm font-bold shadow-xs"
          >
            View My Donations
          </Button>
          <Button 
            variant="secondary" 
            onClick={() => window.location.reload()} 
            className="py-2.5 text-sm font-semibold"
          >
            Post Another Item
          </Button>
        </div>
      </div>
    </Card>
  );
};

export default FreshnessResultCard;
