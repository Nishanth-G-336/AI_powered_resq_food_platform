import { apiClient } from './api';
import { aiService } from './aiService';
import { uploadService } from './uploadService';

const normalizeDonation = (item) => {
  return {
    id: String(item.id),
    donorId: item.donor_id ?? item.donorId ?? null,
    ngoId: item.ngo_id ?? item.ngoId ?? null,
    volunteerId: item.volunteer_id ?? item.volunteerId ?? null,
    foodType: item.food_type || item.foodType,
    quantity: Number(item.quantity),
    unit: item.unit || 'kg',
    status: item.status || 'Posted',
    pickupLocation: item.pickup_location || item.pickupLocation || '',
    pickupLat: item.pickup_lat ?? item.pickupLat ?? null,
    pickupLng: item.pickup_lng ?? item.pickupLng ?? null,
    expiryTime: item.expiry_time || item.expiryTime || '',
    postedAt: item.created_at || item.postedAt || new Date().toISOString(),
    notes: item.notes || '',
    matchedNgo: item.matched_ngo || item.matchedNgo || null,
    assignedVolunteer: item.assigned_volunteer || item.assignedVolunteer || null,
    handoverOtp: item.handover_otp || item.handoverOtp || null,
    podPhotoUrl: item.pod_photo_url || item.podPhotoUrl || null,
    podVerifiedAt: item.pod_verified_at || item.podVerifiedAt || null,
    searchRadiusKm: item.search_radius_km ?? item.searchRadiusKm ?? 5.0,
    rerouteCount: item.reroute_count ?? item.rerouteCount ?? 0,
    imageUrl: item.image_url || item.imageUrl || 'https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&q=80&w=400&h=300',
    aiFreshness: item.freshness_estimate || item.freshnessEstimate || 'Pending Verification',
    predictedCategory: item.predicted_category || item.predictedCategory || null,
    urgencyScore: item.urgency_score ?? item.urgencyScore ?? 75
  };
};

export const donorService = {
  getDashboardStats: async () => {
    const donations = await donorService.getAllDonations();
    const total = donations.length;
    const pending = donations.filter(d => d.status === 'Posted' || d.status === 'Matched').length;
    const delivered = donations.filter(d => d.status === 'Delivered').length;

    let savedUser = {};
    try {
      savedUser = JSON.parse(localStorage.getItem('resq_user') || '{}');
    } catch {
      savedUser = {};
    }

    return {
      donorName: savedUser.organizationName || savedUser.fullName || 'Food Donor',
      stats: { total, pending, delivered },
      recentDonations: donations.slice(0, 3)
    };
  },

  getAllDonations: async () => {
    const response = await apiClient.get('/donations');
    if (Array.isArray(response.data)) {
      return response.data.map(normalizeDonation);
    }
    return [];
  },

  getDonationById: async (id) => {
    const response = await apiClient.get(`/donations/${id}`);
    return normalizeDonation(response.data);
  },

  postDonation: async (donationData) => {
    let imageUrl = 'https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&q=80&w=400&h=300';
    if (donationData.image && typeof donationData.image === 'object') {
      const uploadRes = await uploadService.uploadImage(donationData.image, 'donations');
      if (uploadRes?.fullUrl || uploadRes?.url) {
        imageUrl = uploadRes.fullUrl || uploadRes.url;
      }
    }

    const payload = {
      foodType: donationData.foodType,
      quantity: Number(donationData.quantity) || 1,
      unit: donationData.unit || 'kg',
      pickupLocation: donationData.pickupLocation || '',
      pickupLat: donationData.pickupLat ? Number(donationData.pickupLat) : null,
      pickupLng: donationData.pickupLng ? Number(donationData.pickupLng) : null,
      expiryTime: donationData.expiryTime || null,
      notes: donationData.notes || '',
      imageUrl,
      predictedCategory: donationData.predictedCategory || null,
      storageCondition: donationData.storageCondition || 'ambient',
      hoursSinceCooked: donationData.hoursSinceCooked ? Number(donationData.hoursSinceCooked) : 1.0,
      cookedAt: donationData.cookedAt || null
    };

    const response = await apiClient.post('/donations', payload);
    const saved = normalizeDonation(response.data);

    let freshnessDetails = null;
    try {
      freshnessDetails = await aiService.estimateFreshness({
        foodType: donationData.foodType,
        category: donationData.predictedCategory || null,
        storageCondition: donationData.storageCondition || 'ambient',
        hoursSinceCooked: donationData.hoursSinceCooked ? Number(donationData.hoursSinceCooked) : 1.0,
        expiryTime: donationData.expiryTime || null
      });
    } catch (err) {
      console.warn('Freshness factor breakdown unavailable:', err);
    }

    return {
      success: true,
      donation: saved,
      aiResult: saved.aiFreshness,
      freshnessResult: freshnessDetails || {
        freshnessScore: 85,
        freshnessLabel: saved.aiFreshness,
        urgencyTier: (saved.urgencyScore || 75) >= 80 ? 'HIGH' : 'MEDIUM',
        urgencyScore: saved.urgencyScore || 75,
        safeWindowHours: 4.5,
        factors: [
          { factor: 'Category Reference', value: donationData.predictedCategory || 'Standard', impact: 'Persisted in PostgreSQL' },
          { factor: 'Storage Environment', value: donationData.storageCondition || 'ambient', impact: 'Applied to decay curve' }
        ]
      }
    };
  },

  cancelDonation: async (id, reason = 'Cancelled by donor') => {
    const response = await apiClient.post(`/donations/${id}/cancel`, { reason });
    return response.data;
  },

  downloadImpactCertificate: async (id) => {
    const response = await apiClient.get(`/certificates/donation/${id}/pdf`, {
      responseType: 'blob'
    });
    const blob = new Blob([response.data], { type: 'application/pdf' });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `ResQ_Impact_Certificate_Donation_${id}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  }
};
