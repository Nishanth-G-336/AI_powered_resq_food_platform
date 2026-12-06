import { DONATION_STATUS } from '../utils/constants';

// TODO: Replace with real API call later
export const MOCK_DONOR = {
  id: 'd1',
  name: 'Green Harvest Bakery',
  email: 'hello@greenharvest.com'
};

export const MOCK_DONATIONS = [
  {
    id: '1',
    foodType: 'Assorted Bread and Pastries',
    quantity: 15,
    unit: 'kg',
    status: DONATION_STATUS.POSTED,
    postedAt: '2026-10-04T08:30:00Z',
    expiryTime: '2026-10-05T08:30:00Z',
    matchedNgo: null,
    imageUrl: 'https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&q=80&w=400&h=300',
    aiFreshness: 'High'
  },
  {
    id: '2',
    foodType: 'Cooked Rice and Curry',
    quantity: 50,
    unit: 'plates',
    status: DONATION_STATUS.MATCHED,
    postedAt: '2026-10-03T18:00:00Z',
    expiryTime: '2026-10-04T12:00:00Z',
    matchedNgo: 'Hope Foundation',
    imageUrl: 'https://images.unsplash.com/photo-1512152272829-e3139592d56f?auto=format&fit=crop&q=80&w=400&h=300',
    aiFreshness: 'Medium'
  },
  {
    id: '3',
    foodType: 'Fresh Vegetables',
    quantity: 20,
    unit: 'kg',
    status: DONATION_STATUS.DELIVERED,
    postedAt: '2026-10-01T09:00:00Z',
    expiryTime: '2026-10-05T09:00:00Z',
    matchedNgo: 'City Food Bank',
    imageUrl: 'https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&q=80&w=400&h=300',
    aiFreshness: 'High'
  },
  {
    id: '4',
    foodType: 'Canned Soup',
    quantity: 100,
    unit: 'liters',
    status: DONATION_STATUS.PICKED_UP,
    postedAt: '2026-10-02T10:00:00Z',
    expiryTime: '2027-10-02T10:00:00Z',
    matchedNgo: 'Shelter Aid',
    imageUrl: 'https://images.unsplash.com/photo-1584269600464-37b1b58a9fe7?auto=format&fit=crop&q=80&w=400&h=300',
    aiFreshness: 'High'
  }
];
