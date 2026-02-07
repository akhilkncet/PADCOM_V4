import React from 'react';
import { Link, useLocation } from 'react-router-dom';

const navigationItems = [
  {
    name: 'Dashboard',
    path: '/',
    icon: (
      <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
      </svg>
    ),
  },
  {
    name: 'Brain Tumor Analysis',
    path: '/brain-tumor',
    icon: (
      <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
      </svg>
    ),
  },
  {
    name: 'Pneumonia Analysis',
    path: '/pneumonia',
    icon: (
      <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
      </svg>
    ),
  },
  {
    name: 'Bone Fracture Detection',
    path: '/bone-fracture',
    icon: (
      <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
      </svg>
    ),
  },
  {
    name: 'Settings',
    path: '/settings',
    icon: (
      <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
      </svg>
    ),
  },
];

const Sidebar: React.FC = () => {
  const location = useLocation();

  return (
    <div className="w-72 bg-gradient-to-b from-white to-medical-light/30 border-r border-medical-border h-screen sticky top-16">
      <div className="p-6">
        <div className="mb-8">
          <div className="bg-gradient-to-br from-medical-primary/10 via-medical-accent/10 to-medical-primary/10 rounded-2xl p-4 border border-medical-primary/20">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-medical-slate">Active Session</span>
              <span className="h-2 w-2 bg-medical-success rounded-full animate-pulse"></span>
            </div>
            <div className="text-2xl font-bold text-gray-900">24</div>
            <div className="text-xs text-medical-slate">Scans this week</div>
          </div>
        </div>
        
        <div className="space-y-2">
          {navigationItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`group flex items-center space-x-3 p-4 rounded-xl transition-all duration-200 ${
                location.pathname === item.path
                  ? 'bg-gradient-to-r from-medical-primary to-medical-accent text-white shadow-lg shadow-medical-primary/30 scale-105'
                  : 'text-medical-slate hover:bg-white hover:shadow-md hover:scale-105 hover:text-medical-primary'
              }`}
            >
              <div className={`${
                location.pathname === item.path ? 'text-white' : 'text-medical-primary group-hover:scale-110 transition-transform'
              }`}>
                {item.icon}
              </div>
              <span className="font-medium text-sm">{item.name}</span>
              {location.pathname === item.path && (
                <div className="ml-auto">
                  <div className="h-2 w-2 bg-white rounded-full"></div>
                </div>
              )}
            </Link>
          ))}
        </div>

        <div className="mt-8 p-4 bg-gradient-to-br from-medical-accent/10 to-medical-primary/10 rounded-2xl border border-medical-accent/20">
          <div className="flex items-start space-x-3">
            <div className="flex-shrink-0">
              <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-medical-accent to-medical-accent/80 flex items-center justify-center">
                <svg className="h-5 w-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
            </div>
            <div>
              <h4 className="text-sm font-semibold text-gray-900 mb-1">Quick Tips</h4>
              <p className="text-xs text-medical-slate leading-relaxed">Upload high-resolution images for best analysis results.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Sidebar; 