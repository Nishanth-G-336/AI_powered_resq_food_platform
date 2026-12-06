export const formatDate = (dateString) => {
  if (!dateString) return '';
  const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
  return new Date(dateString).toLocaleDateString('en-US', options);
};

export const getStatusColor = (status) => {
  switch (status) {
    case 'Posted': return 'bg-blue-100 text-blue-800 border-blue-200';
    case 'Matched': return 'bg-purple-100 text-purple-800 border-purple-200';
    case 'Picked Up': return 'bg-amber-100 text-amber-800 border-amber-200';
    case 'Delivered': return 'bg-primary-100 text-primary-800 border-primary-200';
    default: return 'bg-gray-100 text-gray-800 border-gray-200';
  }
};
