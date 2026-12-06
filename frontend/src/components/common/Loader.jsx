import React from 'react';
import { BiLoaderAlt } from 'react-icons/bi';

const Loader = ({ className = '', size = 24 }) => {
  return (
    <div className={`flex justify-center items-center ${className}`}>
      <BiLoaderAlt className="animate-spin text-primary-500" size={size} />
    </div>
  );
};

export default Loader;
