import React from 'react';
import { BiCheck, BiClipboard, BiPackage, BiBuildingHouse } from 'react-icons/bi';

const DeliveryStepper = ({ currentStage = 'ASSIGNED' }) => {
  const steps = [
    {
      id: 'ASSIGNED',
      name: 'Assigned',
      description: 'Accepted & routed',
      icon: BiClipboard,
      order: 1
    },
    {
      id: 'PICKED_UP',
      name: 'Picked Up',
      description: 'Collected from donor',
      icon: BiPackage,
      order: 2
    },
    {
      id: 'DELIVERED',
      name: 'Delivered',
      description: 'Received by NGO',
      icon: BiBuildingHouse,
      order: 3
    }
  ];

  const getStageOrder = (stage) => {
    switch (stage) {
      case 'ASSIGNED': return 1;
      case 'PICKED_UP': return 2;
      case 'DELIVERED': return 3;
      default: return 1;
    }
  };

  const activeOrder = getStageOrder(currentStage);

  return (
    <div className="w-full bg-white rounded-2xl border border-gray-100 p-4 sm:p-6 shadow-sm">
      <div className="relative flex items-center justify-between">
        {/* Background Connecting Lines */}
        <div className="absolute left-6 right-6 top-5 -translate-y-1/2 h-1 bg-gray-200 -z-0">
          <div
            className="h-full bg-emerald-500 transition-all duration-500"
            style={{
              width: activeOrder === 1 ? '0%' : activeOrder === 2 ? '50%' : '100%'
            }}
          />
        </div>

        {/* Step Items */}
        {steps.map((step) => {
          const isCompleted = activeOrder > step.order;
          const isCurrent = activeOrder === step.order;
          const IconComponent = step.icon;

          return (
            <div key={step.id} className="relative z-10 flex flex-col items-center text-center">
              {/* Circle Marker */}
              <div
                className={`w-10 h-10 sm:w-11 sm:h-11 rounded-full flex items-center justify-center transition-all duration-300 font-bold ${
                  isCompleted
                    ? 'bg-emerald-600 text-white shadow-sm'
                    : isCurrent
                    ? 'bg-emerald-500 text-white ring-4 ring-emerald-100 shadow-md shadow-emerald-500/20'
                    : 'bg-white border-2 border-gray-300 text-gray-400'
                }`}
              >
                {isCompleted ? (
                  <BiCheck size={22} />
                ) : (
                  <IconComponent size={20} />
                )}
              </div>

              {/* Step Labels */}
              <div className="mt-2.5 max-w-[90px] sm:max-w-none">
                <p
                  className={`text-xs sm:text-sm font-bold tracking-tight ${
                    isCurrent
                      ? 'text-emerald-700'
                      : isCompleted
                      ? 'text-gray-900'
                      : 'text-gray-400'
                  }`}
                >
                  {step.name}
                </p>
                <p className="text-[11px] text-gray-400 hidden sm:block mt-0.5">
                  {step.description}
                </p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default DeliveryStepper;
