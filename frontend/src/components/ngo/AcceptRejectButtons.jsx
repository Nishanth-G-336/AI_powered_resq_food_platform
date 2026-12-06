import React from 'react';
import Button from '../common/Button';

const AcceptRejectButtons = ({ onAccept, onReject, isProcessing }) => {
  return (
    <div className="flex gap-3 mt-4">
      <Button 
        type="button"
        className="flex-1 bg-white text-red-600 border border-red-200 hover:bg-red-50"
        onClick={onReject}
        disabled={isProcessing}
      >
        Reject Match
      </Button>
      <Button 
        type="button"
        className="flex-1 bg-green-600 hover:bg-green-700 text-white"
        onClick={onAccept}
        disabled={isProcessing}
      >
        Accept Donation
      </Button>
    </div>
  );
};

export default AcceptRejectButtons;
