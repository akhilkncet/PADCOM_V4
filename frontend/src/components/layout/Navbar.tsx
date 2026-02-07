import React from 'react';
import { Link } from 'react-router-dom';

const Navbar: React.FC = () => {
  return (
    <nav className="bg-white/80 backdrop-blur-md border-b border-medical-border shadow-sm sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center">
            <Link to="/" className="flex items-center group">
              <div className="relative">
                <div className="absolute inset-0 bg-gradient-to-r from-medical-primary to-medical-accent rounded-lg blur opacity-30 group-hover:opacity-50 transition"></div>
                <div className="relative bg-gradient-to-r from-medical-primary to-medical-accent p-2 rounded-lg">
                  <svg className="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
                  </svg>
                </div>
              </div>
              <div className="ml-3">
                <span className="text-xl font-bold bg-gradient-to-r from-medical-primary to-medical-accent bg-clip-text text-transparent">PADCOM</span>
                <span className="block text-xs text-medical-slate">Advanced Diagnostics</span>
              </div>
            </Link>
          </div>
          <div className="flex items-center space-x-3">
            <button className="relative p-2 rounded-xl hover:bg-medical-light text-medical-slate hover:text-medical-primary transition-all duration-200">
              <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
              </svg>
              <span className="absolute top-1 right-1 h-2 w-2 bg-medical-accent rounded-full animate-pulse"></span>
            </button>
            <div className="flex items-center space-x-2 bg-medical-light rounded-xl px-3 py-2">
              <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-medical-primary to-medical-accent flex items-center justify-center text-white text-sm font-semibold">
                AD
              </div>
              <div className="hidden md:block">
                <div className="text-xs font-medium text-gray-900">Dr. Admin</div>
                <div className="text-xs text-medical-slate">Radiologist</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar; 