import { apiClient } from './api';

export const uploadService = {
  uploadImage: async (file, category = 'donations') => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await apiClient.post('/uploads/image', formData, {
      params: { category },
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  }
};
