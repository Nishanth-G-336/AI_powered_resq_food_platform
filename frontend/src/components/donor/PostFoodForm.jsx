import React, { useState } from 'react';
import Input from '../common/Input';
import Button from '../common/Button';
import Card from '../common/Card';
import { 
  BiImageAdd, 
  BiCheckCircle, 
  BiInfoCircle, 
  BiCheck, 
  BiRefresh, 
  BiErrorCircle,
  BiFridge,
  BiMapPin,
  BiCrosshair,
  BiNavigation
} from 'react-icons/bi';
import { aiService } from '../../services/aiService';
import { geocodingService } from '../../services/geocodingService';

export const FOOD_CATEGORIES = [
  { value: 'chole_bhature', label: 'Chole Bhature' },
  { value: 'dal_makhani', label: 'Dal Makhani' },
  { value: 'idli', label: 'Idli' },
  { value: 'chapati', label: 'Chapati' },
  { value: 'samosa', label: 'Samosa' },
  { value: 'masala_dosa', label: 'Masala Dosa' },
  { value: 'dhokla', label: 'Dhokla' },
  { value: 'pakode', label: 'Pakode' },
  { value: 'kadai_paneer', label: 'Kadai Paneer' },
  { value: 'fried_rice', label: 'Fried Rice' },
  { value: 'pav_bhaji', label: 'Pav Bhaji' },
  { value: 'butter_naan', label: 'Butter Naan' },
  { value: 'momos', label: 'Momos' },
  { value: 'burger', label: 'Burger' },
  { value: 'kaathi_rolls', label: 'Kaathi Rolls' },
  { value: 'pizza', label: 'Pizza' },
  { value: 'white_rice', label: 'White Rice' },
  { value: 'biryani', label: 'Biryani' },
  { value: 'other', label: 'Other / Not Listed' },
];

const formatCategoryName = (val) => {
  if (!val) return '';
  const match = FOOD_CATEGORIES.find(c => c.value.toLowerCase() === val.toLowerCase());
  if (match) return match.label;
  return val.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
};

const PostFoodForm = ({ onSubmit, isLoading }) => {
  const [formData, setFormData] = useState({
    foodType: '',
    predictedCategory: null,
    storageCondition: 'ambient',
    hoursSinceCooked: '1.0',
    quantity: '',
    unit: 'kg',
    pickupLocation: '',
    pickupLat: null,
    pickupLng: null,
    expiryTime: '',
    notes: '',
    image: null,
  });

  const [imagePreview, setImagePreview] = useState(null);
  const [selectedDropdown, setSelectedDropdown] = useState('');
  const [customFoodType, setCustomFoodType] = useState('');
  const [isCategoryConfirmed, setIsCategoryConfirmed] = useState(false);
  const [validationError, setValidationError] = useState('');

  // Geocoding and Location State
  const [addressSuggestions, setAddressSuggestions] = useState([]);
  const [isGeocoding, setIsGeocoding] = useState(false);
  const [isDetectingGps, setIsDetectingGps] = useState(false);
  const [geocodedStatus, setGeocodedStatus] = useState(null); // null | 'verified' | 'manual'
  const [gpsPermissionNotice, setGpsPermissionNotice] = useState(null);

  // AI Classification state
  const [aiState, setAiState] = useState({
    status: 'idle', // 'idle' | 'analyzing' | 'suggested' | 'error'
    suggestedClass: null,
    suggestedDisplayName: null,
    confidence: null,
    alternatives: [],
    disclaimer: null,
    errorMessage: null,
  });

  const handleChange = (e) => {
    const { id, value } = e.target;
    setFormData(prev => ({ ...prev, [id]: value }));
  };

  // Automatic Address Geocoding Handlers
  const handleLocationChange = async (e) => {
    const val = e.target.value;
    setFormData(prev => ({ ...prev, pickupLocation: val }));
    setGeocodedStatus(null);

    if (val.trim().length >= 3) {
      setIsGeocoding(true);
      try {
        const results = await geocodingService.searchAddress(val);
        setAddressSuggestions(results);
      } catch {
        setAddressSuggestions([]);
      } finally {
        setIsGeocoding(false);
      }
    } else {
      setAddressSuggestions([]);
    }
  };

  const handleSelectSuggestion = (sug) => {
    setFormData(prev => ({
      ...prev,
      pickupLocation: sug.display_name,
      pickupLat: sug.lat,
      pickupLng: sug.lon
    }));
    setAddressSuggestions([]);
    setGeocodedStatus('verified');
  };

  const handleDetectGpsLocation = async () => {
    setGpsPermissionNotice(null);
    if (!('geolocation' in navigator)) {
      setGpsPermissionNotice('Geolocation is not supported by your browser. Please type your pickup address below.');
      return;
    }

    if (navigator.permissions && navigator.permissions.query) {
      try {
        const perm = await navigator.permissions.query({ name: 'geolocation' });
        if (perm.state === 'denied') {
          setGpsPermissionNotice('Location permission is blocked in browser settings. Enable Location access in the address bar or enter your address manually.');
          return;
        }
      } catch {
        // Proceed to standard prompt
      }
    }

    setIsDetectingGps(true);
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const { latitude, longitude } = pos.coords;
        try {
          const rev = await geocodingService.reverseGeocode(latitude, longitude);
          const addr = rev?.display_name || `Near (${latitude.toFixed(4)}, ${longitude.toFixed(4)})`;
          setFormData(prev => ({
            ...prev,
            pickupLocation: addr,
            pickupLat: latitude,
            pickupLng: longitude
          }));
          setGeocodedStatus('verified');
        } catch {
          setFormData(prev => ({
            ...prev,
            pickupLocation: `Current Location (${latitude.toFixed(4)}, ${longitude.toFixed(4)})`,
            pickupLat: latitude,
            pickupLng: longitude
          }));
          setGeocodedStatus('verified');
        } finally {
          setIsDetectingGps(false);
          setAddressSuggestions([]);
        }
      },
      (err) => {
        console.warn('GPS permission/signal error:', err.message);
        if (err.code === 1) {
          setGpsPermissionNotice('Location permission was denied. Allow location access or type your pickup address to select from OpenStreetMap suggestions.');
        } else {
          setGpsPermissionNotice('Unable to detect device GPS signal. Please type your pickup address manually.');
        }
        setIsDetectingGps(false);
      },
      { enableHighAccuracy: true, timeout: 8000 }
    );
  };

  // Image upload & automatic classification
  const handleImageChange = async (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;

    if (!file.type.startsWith('image/')) {
      alert('Please upload a valid image file (JPG, PNG, WebP).');
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      alert('Image size exceeds 10MB limit. Please upload a smaller image.');
      return;
    }

    const previewUrl = URL.createObjectURL(file);
    setImagePreview(previewUrl);
    setFormData(prev => ({ ...prev, image: file }));

    // Reset previous classification
    setAiState({
      status: 'analyzing',
      suggestedClass: null,
      suggestedDisplayName: null,
      confidence: null,
      alternatives: [],
      disclaimer: null,
      errorMessage: null,
    });
    setValidationError('');

    try {
      const result = await aiService.classifyFoodImage(file);
      const displayName = result.suggested_display_name || formatCategoryName(result.suggested_class);
      
      setAiState({
        status: 'suggested',
        suggestedClass: result.suggested_class,
        suggestedDisplayName: displayName,
        confidence: result.confidence,
        alternatives: result.alternatives || [],
        disclaimer: result.disclaimer || 'Food category suggestion only. Does NOT assess food safety or freshness.',
        errorMessage: null,
      });

      // We do NOT auto-confirm without user interaction, but store predictedCategory
      setFormData(prev => ({
        ...prev,
        predictedCategory: result.suggested_class,
      }));
    } catch (err) {
      console.warn('AI classification failed or timed out:', err);
      setAiState({
        status: 'error',
        suggestedClass: null,
        suggestedDisplayName: null,
        confidence: null,
        alternatives: [],
        disclaimer: null,
        errorMessage: 'Unable to detect food category automatically. Please choose or enter your category manually below.',
      });
    }
  };

  // User accepts the AI suggestion
  const handleAcceptSuggestion = () => {
    if (!aiState.suggestedClass) return;
    const name = aiState.suggestedDisplayName;
    setFormData(prev => ({
      ...prev,
      foodType: name,
      predictedCategory: aiState.suggestedClass,
    }));
    setSelectedDropdown(aiState.suggestedClass);
    setCustomFoodType('');
    setIsCategoryConfirmed(true);
    setValidationError('');
  };

  // User accepts one of the alternative suggestions
  const handleSelectAlternative = (altClass, altName) => {
    setFormData(prev => ({
      ...prev,
      foodType: altName,
      predictedCategory: aiState.suggestedClass, // keeps the original top prediction as reference
    }));
    setSelectedDropdown(altClass);
    setCustomFoodType('');
    setIsCategoryConfirmed(true);
    setValidationError('');
  };

  // User selects from manual dropdown
  const handleDropdownChange = (e) => {
    const val = e.target.value;
    setSelectedDropdown(val);
    setValidationError('');

    if (val === 'other') {
      // User will enter custom category
      setFormData(prev => ({ ...prev, foodType: customFoodType }));
      setIsCategoryConfirmed(Boolean(customFoodType.trim()));
    } else if (val) {
      const cat = FOOD_CATEGORIES.find(c => c.value === val);
      const name = cat ? cat.label : val;
      setFormData(prev => ({ ...prev, foodType: name }));
      setCustomFoodType('');
      setIsCategoryConfirmed(true);
    } else {
      setFormData(prev => ({ ...prev, foodType: '' }));
      setIsCategoryConfirmed(false);
    }
  };

  // User types custom food type
  const handleCustomTypeChange = (e) => {
    const val = e.target.value;
    setCustomFoodType(val);
    setFormData(prev => ({ ...prev, foodType: val }));
    setIsCategoryConfirmed(Boolean(val.trim()));
    if (val.trim()) {
      setValidationError('');
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!formData.foodType || !formData.foodType.trim() || !isCategoryConfirmed) {
      setValidationError('Please select or confirm your food category before submitting the donation.');
      const el = document.getElementById('category-section');
      if (el) el.scrollIntoView({ behavior: 'smooth' });
      return;
    }

    setValidationError('');
    onSubmit(formData);
  };

  return (
    <Card className="max-w-2xl mx-auto p-6 md:p-8">
      <form onSubmit={handleSubmit} className="space-y-6">
        
        {/* Photo Upload Zone */}
        <div>
          <label className="block mb-2 text-sm font-medium text-gray-700">
            Food Photo (Triggers AI Category Suggestion)
          </label>
          
          <label 
            htmlFor="foodPhoto" 
            className="border-2 border-dashed border-gray-300 rounded-xl p-6 flex flex-col items-center justify-center text-gray-500 hover:bg-gray-50 transition-colors cursor-pointer bg-gray-50/50"
          >
            {imagePreview ? (
              <div className="flex flex-col items-center gap-3">
                <img 
                  src={imagePreview} 
                  alt="Upload preview" 
                  className="w-36 h-36 object-cover rounded-xl shadow-xs border border-gray-200" 
                />
                <span className="text-xs font-semibold text-primary-600 flex items-center gap-1">
                  <BiRefresh size={16} /> Click to choose a different photo
                </span>
                <span className="text-[11px] text-gray-400">
                  {formData.image?.name}
                </span>
              </div>
            ) : (
              <>
                <BiImageAdd size={40} className="mb-2 text-primary-500" />
                <p className="text-sm font-medium text-center text-gray-700">
                  Click to upload or drag and drop food photo
                </p>
                <p className="text-xs mt-1 text-gray-400">
                  PNG, JPG, JPEG up to 10MB • Auto-classifies with 18-class model
                </p>
              </>
            )}
            
            <input 
              type="file" 
              id="foodPhoto" 
              accept="image/*" 
              className="hidden" 
              onChange={handleImageChange} 
            />
          </label>
        </div>

        {/* AI Model Suggestion Box */}
        {aiState.status === 'analyzing' && (
          <div className="p-4 bg-blue-50 border border-blue-200 rounded-xl animate-pulse flex items-center gap-3 text-blue-800">
            <div className="animate-spin rounded-full h-5 w-5 border-2 border-blue-600 border-t-transparent shrink-0" />
            <div className="text-sm">
              <p className="font-bold">AI Analyzing Food Photo...</p>
              <p className="text-xs text-blue-600">Running MobileNetV2 18-class classification model</p>
            </div>
          </div>
        )}

        {aiState.status === 'suggested' && (
          <div className="p-5 bg-gradient-to-br from-emerald-50 via-teal-50 to-white border border-emerald-200 rounded-2xl shadow-xs space-y-4">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-2">
                <span className="px-2 py-0.5 bg-emerald-600 text-white text-[11px] font-bold rounded-md uppercase tracking-wider">
                  AI Model Suggestion
                </span>
                <span className="text-xs font-semibold text-emerald-800">
                  {(aiState.confidence * 100).toFixed(1)}% confidence
                </span>
              </div>
              <BiInfoCircle size={18} className="text-emerald-700" title="Model suggests a visual category" />
            </div>

            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white p-3.5 rounded-xl border border-emerald-100 shadow-2xs">
              <div>
                <p className="text-xs text-gray-500">Top Predicted Category:</p>
                <p className="text-xl font-extrabold text-gray-900">{aiState.suggestedDisplayName}</p>
                <p className="text-[11px] font-mono text-gray-400">Class ID: {aiState.suggestedClass}</p>
              </div>
              
              <Button
                type="button"
                onClick={handleAcceptSuggestion}
                className="shrink-0 bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-2 px-4 rounded-xl text-xs flex items-center gap-1.5 shadow-xs"
              >
                <BiCheck size={18} />
                <span>Accept Suggestion</span>
              </Button>
            </div>

            {/* Alternatives (if any) */}
            {aiState.alternatives && aiState.alternatives.length > 0 && (
              <div>
                <p className="text-xs font-semibold text-gray-600 mb-1.5">Alternative likely matches:</p>
                <div className="flex flex-wrap gap-2">
                  {aiState.alternatives.map((alt) => (
                    <button
                      key={alt.class_name}
                      type="button"
                      onClick={() => handleSelectAlternative(alt.class_name, alt.display_name)}
                      className="text-xs px-2.5 py-1 bg-white hover:bg-emerald-100 text-gray-700 hover:text-emerald-900 border border-emerald-200 rounded-lg transition-colors font-medium flex items-center gap-1"
                    >
                      <span>{alt.display_name}</span>
                      <span className="text-[10px] text-gray-400">({(alt.confidence * 100).toFixed(1)}%)</span>
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Crucial Freshness & Safety Disclaimer */}
            <div className="p-3 bg-amber-50/80 border border-amber-200 rounded-xl text-xs text-amber-900 flex items-start gap-2">
              <BiInfoCircle size={18} className="text-amber-700 shrink-0 mt-0.5" />
              <div>
                <p className="font-bold">Category Suggestion Notice:</p>
                <p className="text-[11px] text-amber-800 leading-relaxed mt-0.5">
                  This model only predicts visual food category from 18 trained classes. It does <strong>NOT</strong> assess food freshness, expiry date, or safety. Donor confirmation is required before submitting.
                </p>
              </div>
            </div>
          </div>
        )}

        {aiState.status === 'error' && (
          <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-900 flex items-start gap-2.5">
            <BiErrorCircle size={20} className="text-amber-600 shrink-0 mt-0.5" />
            <div>
              <p className="font-bold">AI Suggestion Offline or Inconclusive</p>
              <p className="text-amber-800 mt-0.5">{aiState.errorMessage}</p>
            </div>
          </div>
        )}

        {/* Category Confirmation & Manual Selection Section */}
        <div id="category-section" className="space-y-4 pt-2">
          <div className="flex items-center justify-between">
            <label htmlFor="foodCategorySelect" className="text-sm font-bold text-gray-800 flex items-center gap-1.5">
              <span>Food Category Confirmation</span>
              <span className="text-red-500">*</span>
            </label>
            {isCategoryConfirmed ? (
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 bg-emerald-100 text-emerald-800 rounded-full text-xs font-bold">
                <BiCheckCircle size={14} /> Confirmed: {formData.foodType}
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 bg-amber-100 text-amber-800 rounded-full text-xs font-medium">
                Action required: confirm or select
              </span>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="foodCategorySelect" className="block text-xs font-medium text-gray-600 mb-1">
                Select from 18 categories or Other:
              </label>
              <select
                id="foodCategorySelect"
                value={selectedDropdown}
                onChange={handleDropdownChange}
                className="w-full px-3 py-2 bg-white border border-gray-300 shadow-xs rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="">-- Choose Category --</option>
                {FOOD_CATEGORIES.map(cat => (
                  <option key={cat.value} value={cat.value}>
                    {cat.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="confirmedCategoryDisplay" className="block text-xs font-medium text-gray-600 mb-1">
                Donor-Confirmed Category:
              </label>
              <input
                id="confirmedCategoryDisplay"
                type="text"
                readOnly
                value={formData.foodType}
                placeholder="Accept AI suggestion or pick above"
                className={`w-full px-3 py-2 border shadow-xs rounded-xl text-sm font-bold ${
                  formData.foodType 
                    ? 'bg-emerald-50 text-emerald-950 border-emerald-300' 
                    : 'bg-gray-100 text-gray-500 border-gray-200'
                }`}
              />
            </div>
          </div>

          {/* Custom Food Item description if 'other' is chosen */}
          {selectedDropdown === 'other' && (
            <div className="p-3 bg-gray-50 border border-gray-200 rounded-xl space-y-1">
              <label htmlFor="customFoodType" className="block text-xs font-semibold text-gray-700">
                Specify Unlisted Food Item Name *
              </label>
              <input
                id="customFoodType"
                type="text"
                placeholder="e.g. Hakka Noodles, Mixed Fruit Bowl, Veg Korma"
                value={customFoodType}
                onChange={handleCustomTypeChange}
                required
                className="w-full px-3 py-2 bg-white border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <p className="text-[11px] text-gray-400">
                Our model is specialized for 18 categories; unlisted dishes will be labeled with your custom entry.
              </p>
            </div>
          )}

          {validationError && (
            <p className="text-xs font-bold text-red-600 flex items-center gap-1">
              <BiErrorCircle size={15} /> {validationError}
            </p>
          )}
        </div>

        {/* Phase 8: Storage Condition & Preparation Details for Algorithmic Freshness */}
        <div className="p-4 bg-gray-50/80 border border-gray-200 rounded-2xl space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-gray-700 flex items-center gap-1.5">
              <BiFridge size={16} className="text-primary-600" />
              <span>Storage & Preparation (Freshness Calibration)</span>
            </span>
            <span className="text-[11px] text-gray-500 font-medium">Heuristic decay model</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="storageCondition" className="block text-xs font-medium text-gray-700 mb-1">
                Thermal Storage Environment:
              </label>
              <select
                id="storageCondition"
                value={formData.storageCondition}
                onChange={handleChange}
                className="w-full px-3 py-2 bg-white border border-gray-300 shadow-2xs rounded-xl text-xs font-semibold focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="ambient">Ambient Room Temp (20°C–28°C)</option>
                <option value="refrigerated">Chilled / Refrigerated (≤ 4°C) — 65% decay reduction</option>
                <option value="hot_insulated">Hot Insulated Container (≥ 60°C) — thermal safety</option>
              </select>
            </div>

            <div>
              <label htmlFor="hoursSinceCooked" className="block text-xs font-medium text-gray-700 mb-1">
                When was this food cooked / prepared?
              </label>
              <select
                id="hoursSinceCooked"
                value={formData.hoursSinceCooked}
                onChange={handleChange}
                className="w-full px-3 py-2 bg-white border border-gray-300 shadow-2xs rounded-xl text-xs font-semibold focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="0.5">Freshly prepared (&lt; 1 hour ago)</option>
                <option value="1.5">1–2 hours ago</option>
                <option value="3.0">2–4 hours ago</option>
                <option value="5.0">4–6 hours ago</option>
                <option value="8.0">More than 6 hours ago</option>
              </select>
            </div>
          </div>
          
          <p className="text-[11px] text-gray-400 italic">
            * Calibrates our logistical perishability formula. Cold storage slows decay kinetics; ambient temperatures accelerate triage urgency.
          </p>
        </div>

        {/* Quantity & Unit Row */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="flex gap-4">
            <div className="flex-1">
              <Input 
                id="quantity" 
                label="Quantity" 
                type="number" 
                min="1" 
                required 
                value={formData.quantity}
                onChange={handleChange}
              />
            </div>
            <div className="w-28 flex flex-col">
              <label htmlFor="unit" className="mb-1 text-sm font-medium text-gray-700">Unit</label>
              <select 
                id="unit" 
                className="px-3 py-2 bg-white border border-gray-300 shadow-sm rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
                value={formData.unit}
                onChange={handleChange}
              >
                <option value="kg">kg</option>
                <option value="plates">plates</option>
                <option value="liters">liters</option>
              </select>
            </div>
          </div>

          <Input 
            id="expiryTime" 
            label="Estimated Expiry Time" 
            type="datetime-local" 
            required 
            value={formData.expiryTime}
            onChange={handleChange}
          />
        </div>

        {/* Pickup Location with Automatic Geocoding and GPS Detection */}
        <div className="relative">
          <div className="flex items-center justify-between mb-1">
            <label htmlFor="pickupLocation" className="text-sm font-medium text-gray-700 flex items-center gap-1.5">
              <BiMapPin className="text-emerald-600" size={16} />
              <span>Pickup Location (Auto-Geocoded)</span>
              <span className="text-red-500">*</span>
            </label>
            <button
              type="button"
              onClick={handleDetectGpsLocation}
              disabled={isDetectingGps}
              className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 hover:text-emerald-800 bg-emerald-50 hover:bg-emerald-100 px-2.5 py-1 rounded-lg border border-emerald-200 transition-colors cursor-pointer"
            >
              <BiCrosshair className={isDetectingGps ? "animate-spin" : ""} size={14} />
              <span>{isDetectingGps ? "Acquiring GPS..." : "Detect Current Location"}</span>
            </button>
          </div>

          <input
            id="pickupLocation"
            name="pickupLocation"
            type="text"
            required
            placeholder="Type pickup address (e.g., 124 Market Road, Anna Nagar, Chennai)..."
            value={formData.pickupLocation}
            onChange={handleLocationChange}
            className="w-full px-3.5 py-2.5 bg-white border border-gray-300 shadow-xs rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500"
          />

          {/* Autocomplete Geocoding Suggestions Dropdown */}
          {addressSuggestions.length > 0 && (
            <div className="absolute z-30 left-0 right-0 mt-1 bg-white border border-gray-200 rounded-xl shadow-xl overflow-hidden divide-y divide-gray-100">
              <div className="bg-gray-50 px-3 py-1.5 text-[11px] font-bold text-gray-500 uppercase tracking-wider flex items-center justify-between">
                <span>Select Pinpointed Location</span>
                <span className="text-emerald-600 font-normal">OpenStreetMap Geocoder</span>
              </div>
              {addressSuggestions.map((sug, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => handleSelectSuggestion(sug)}
                  className="w-full text-left px-3.5 py-2.5 hover:bg-emerald-50/80 transition-colors flex items-start gap-2.5 cursor-pointer"
                >
                  <BiNavigation className="text-emerald-600 mt-0.5 shrink-0" size={16} />
                  <div>
                    <p className="text-xs font-semibold text-gray-900 line-clamp-1">{sug.display_name}</p>
                    <p className="text-[10px] text-gray-500 font-mono mt-0.5">
                      GPS: {Number(sug.lat).toFixed(4)}, {Number(sug.lon).toFixed(4)} • {sug.type || "address"}
                    </p>
                  </div>
                </button>
              ))}
            </div>
          )}

          {/* Permission Denied / GPS Notice */}
          {gpsPermissionNotice && (
            <div className="mt-2 flex items-center gap-2 p-2.5 bg-amber-50 border border-amber-200 rounded-lg text-xs text-amber-900">
              <BiErrorCircle className="text-amber-600 shrink-0" size={16} />
              <span>{gpsPermissionNotice}</span>
            </div>
          )}

          {/* Verified Geocoded Coordinates Badge */}
          {formData.pickupLat && formData.pickupLng && (
            <div className="mt-2 flex items-center gap-2 p-2 bg-emerald-50/70 border border-emerald-200/80 rounded-lg text-xs text-emerald-800">
              <BiCheckCircle className="text-emerald-600 shrink-0" size={16} />
              <div className="flex-1 font-mono text-[11px]">
                <span className="font-semibold text-emerald-900">Geocoded Coordinates: </span>
                <span>{Number(formData.pickupLat).toFixed(4)}° N, {Number(formData.pickupLng).toFixed(4)}° E</span>
                <span className="text-gray-500 ml-1.5">(Dynamic Haversine matching enabled)</span>
              </div>
            </div>
          )}
        </div>

        <div>
          <label htmlFor="notes" className="block mb-1 text-sm font-medium text-gray-700">
            Additional Notes & Handling (Optional)
          </label>
          <textarea
            id="notes"
            rows="3"
            className="w-full px-3 py-2 bg-white border border-gray-300 shadow-sm rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 resize-none"
            placeholder="Special storage, allergen warnings, or temperature requirements..."
            value={formData.notes}
            onChange={handleChange}
          ></textarea>
        </div>

        <div className="pt-4 border-t border-gray-100 flex items-center justify-between">
          <div className="text-xs text-gray-400">
            {formData.predictedCategory && (
              <span>Model Reference: <span className="font-mono text-gray-600">{formData.predictedCategory}</span></span>
            )}
          </div>
          
          <Button 
            type="submit" 
            disabled={isLoading} 
            className="w-full md:w-auto px-8"
          >
            {isLoading ? 'Processing...' : 'Submit Donation'}
          </Button>
        </div>
      </form>
    </Card>
  );
};

export default PostFoodForm;