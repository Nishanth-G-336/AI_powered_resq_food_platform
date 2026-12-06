import { apiClient } from './api';

export const aiService = {
  classifyFoodImage: async (imageFile) => {
    const formData = new FormData();
    formData.append('file', imageFile);

    const response = await apiClient.post('/ai/classify-food', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 20000, // 20s allowance for ML forward pass
    });
    return response.data;
  },

  estimateFreshness: async (freshnessPayload) => {
    const response = await apiClient.post('/ai/estimate-freshness', freshnessPayload, {
      timeout: 10000,
    });
    return response.data;
  }
};
