import React from 'react';

const LoadingScreen: React.FC = () => {
  return (
    <div className="fixed inset-0 bg-gradient-to-br from-white via-medical-light/30 to-white backdrop-blur-sm z-50 flex items-center justify-center animate-fade-in">
      <div className="flex flex-col items-center space-y-6">
        <div className="relative w-24 h-24">
          <div className="absolute inset-0 rounded-full bg-gradient-to-r from-medical-primary to-medical-accent opacity-20 animate-ping-slow"></div>
          <div className="absolute inset-2 rounded-full bg-gradient-to-r from-medical-accent to-medical-primary opacity-30 animate-ping"></div>
          <div className="absolute inset-3 rounded-full border-4 border-transparent bg-gradient-to-r from-medical-primary via-medical-accent to-medical-primary bg-clip-border animate-spin"></div>
          <div className="absolute inset-4 rounded-full bg-white"></div>
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="w-10 h-10 bg-gradient-to-br from-medical-primary to-medical-accent rounded-lg p-2 animate-float shadow-lg">
              <svg viewBox="0 0 24 24" fill="white">
                <path d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z"/>
              </svg>
            </div>
          </div>
        </div>
        <div className="space-y-3 text-center">
          <div className="text-2xl font-bold bg-gradient-to-r from-medical-primary to-medical-accent bg-clip-text text-transparent animate-pulse">
            PADCOM
          </div>
          <div className="flex items-center justify-center space-x-2">
            <div className="h-1.5 w-1.5 bg-medical-primary rounded-full animate-bounce"></div>
            <div className="h-1.5 w-1.5 bg-medical-accent rounded-full animate-bounce" style={{animationDelay: '150ms'}}></div>
            <div className="h-1.5 w-1.5 bg-medical-primary rounded-full animate-bounce" style={{animationDelay: '300ms'}}></div>
          </div>
          <div className="text-xs text-medical-slate">
            Initializing diagnostic environment
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoadingScreen; 