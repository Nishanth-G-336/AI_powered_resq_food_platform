import React, { useState } from 'react';
import PostFoodForm from '../../components/donor/PostFoodForm';
import FreshnessResultCard from '../../components/donor/FreshnessResultCard';
import { donorService } from '../../services/donorService';

const PostFoodPage = () => {
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [freshnessData, setFreshnessData] = useState(null);
  const [donation, setDonation] = useState(null);

  const handleSubmit = async (formData) => {
    setIsSubmitting(true);
    try {
      const response = await donorService.postDonation(formData);
      if (response.success) {
        setResult(response.aiResult);
        setFreshnessData(response.freshnessResult);
        setDonation(response.donation);
      }
    } catch (error) {
      console.error('Error posting donation:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-4 animate-in fade-in duration-300">
      {!result ? (
        <>
          <div className="mb-8">
            <h1 className="text-2xl font-bold text-gray-900">Post Food Donation</h1>
            <p className="text-gray-500 mt-1">
              Fill in the details below. Our AI categorizes your food photo, computes scientific perishability decay, and matches nearby NGOs.
            </p>
          </div>
          <PostFoodForm onSubmit={handleSubmit} isLoading={isSubmitting} />
        </>
      ) : (
        <div className="pt-8">
          <FreshnessResultCard 
            aiResult={result} 
            freshnessData={freshnessData} 
            donation={donation} 
          />
        </div>
      )}
    </div>
  );
};

export default PostFoodPage;
