import React from 'react';
import { Link } from 'react-router-dom';

const Dashboard: React.FC = () => {
  const stats = [
    { 
      name: 'Total Analyses', 
      value: '1,234',
      change: '+12.5%',
      icon: (
        <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
        </svg>
      ),
      color: 'from-medical-primary to-indigo-600'
    },
    { 
      name: 'Brain Tumor Scans', 
      value: '856',
      change: '+8.2%',
      icon: (
        <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
        </svg>
      ),
      color: 'from-medical-accent to-pink-600'
    },
    { 
      name: 'Pneumonia Scans', 
      value: '378',
      change: '+15.3%',
      icon: (
        <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
        </svg>
      ),
      color: 'from-purple-500 to-medical-primary'
    },
    { 
      name: 'Bone Fracture Scans', 
      value: '245',
      change: '+18.7%',
      icon: (
        <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
        </svg>
      ),
      color: 'from-orange-500 to-amber-600'
    },
    { 
      name: 'Success Rate', 
      value: '98.5%',
      change: '+2.1%',
      icon: (
        <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
      color: 'from-emerald-500 to-green-600'
    },
  ];

  const recentAnalyses = [
    {
      id: 1,
      type: 'Brain Tumor',
      date: '2024-01-15',
      result: 'Negative',
      confidence: '98.2%',
    },
    {
      id: 2,
      type: 'Pneumonia',
      date: '2024-01-15',
      result: 'Positive',
      confidence: '95.7%',
    },
    {
      id: 3,
      type: 'Brain Tumor',
      date: '2024-01-14',
      result: 'Negative',
      confidence: '97.1%',
    },
  ];

  return (
    <div className="space-y-8 animate-fade-in">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard Overview</h1>
          <p className="text-medical-slate mt-1">Monitor your diagnostic analytics in real-time</p>
        </div>
        <div className="flex space-x-3">
          <Link
            to="/brain-tumor"
            className="group relative inline-flex items-center px-6 py-3 rounded-xl font-medium text-white shadow-lg shadow-medical-primary/30 hover:shadow-xl hover:shadow-medical-primary/40 transition-all duration-200 overflow-hidden"
          >
            <div className="absolute inset-0 bg-gradient-to-r from-medical-primary to-medical-accent"></div>
            <div className="absolute inset-0 bg-gradient-to-r from-medical-accent to-medical-primary opacity-0 group-hover:opacity-100 transition-opacity"></div>
            <svg className="relative h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            <span className="relative">Brain Scan</span>
          </Link>
          <Link
            to="/pneumonia"
            className="group relative inline-flex items-center px-6 py-3 rounded-xl font-medium text-medical-primary border-2 border-medical-primary hover:bg-medical-primary hover:text-white transition-all duration-200"
          >
            <svg className="h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            <span>Chest X-Ray</span>
          </Link>
          <Link
            to="/bone-fracture"
            className="group relative inline-flex items-center px-6 py-3 rounded-xl font-medium text-orange-600 border-2 border-orange-500 hover:bg-orange-500 hover:text-white transition-all duration-200"
          >
            <svg className="h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            <span>Bone X-Ray</span>
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
        {stats.map((stat) => (
          <div
            key={stat.name}
            className="group relative bg-white rounded-2xl shadow-sm hover:shadow-xl transition-all duration-300 overflow-hidden border border-medical-border hover:scale-105 cursor-pointer"
          >
            <div className="absolute top-0 right-0 w-32 h-32 transform translate-x-8 -translate-y-8">
              <div className={`absolute inset-0 bg-gradient-to-br ${stat.color} opacity-10 rounded-full blur-2xl group-hover:opacity-20 transition-opacity`}></div>
            </div>
            <div className="relative p-6">
              <div className="flex items-center justify-between mb-4">
                <div className={`p-3 rounded-xl bg-gradient-to-br ${stat.color} shadow-lg`}>
                  <div className="text-white">{stat.icon}</div>
                </div>
                <span className="text-xs font-semibold text-medical-success bg-medical-success/10 px-2 py-1 rounded-full">
                  {stat.change}
                </span>
              </div>
              <dt className="text-sm font-medium text-medical-slate mb-1">
                {stat.name}
              </dt>
              <dd className="text-3xl font-bold bg-gradient-to-r from-gray-900 to-gray-700 bg-clip-text text-transparent">
                {stat.value}
              </dd>
            </div>
          </div>
        ))}
      </div>

      <div className="bg-white rounded-2xl shadow-sm border border-medical-border overflow-hidden">
        <div className="bg-gradient-to-r from-medical-primary/5 to-medical-accent/5 px-6 py-5 border-b border-medical-border">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-white rounded-lg shadow-sm">
                <svg className="h-5 w-5 text-medical-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h2 className="text-lg font-semibold text-gray-900">Recent Analyses</h2>
            </div>
            <button className="text-sm font-medium text-medical-primary hover:text-medical-dark transition-colors">
              View All →
            </button>
          </div>
        </div>
        <div className="divide-y divide-medical-border">
          {recentAnalyses.map((analysis, idx) => (
            <div key={analysis.id} className="px-6 py-5 hover:bg-medical-light/30 transition-colors group">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <div className="relative">
                    <div
                      className={`h-12 w-12 rounded-xl flex items-center justify-center font-semibold text-lg shadow-lg ${
                        analysis.result === 'Positive'
                          ? 'bg-gradient-to-br from-medical-error to-red-600 text-white'
                          : 'bg-gradient-to-br from-medical-success to-green-600 text-white'
                      }`}
                    >
                      {analysis.result === 'Positive' ? '!' : '✓'}
                    </div>
                    <div className={`absolute -bottom-1 -right-1 h-4 w-4 rounded-full border-2 border-white ${
                      idx === 0 ? 'bg-medical-success animate-pulse' : 'bg-medical-slate'
                    }`}></div>
                  </div>
                  <div>
                    <h3 className="text-base font-semibold text-gray-900 group-hover:text-medical-primary transition-colors">
                      {analysis.type} Analysis
                    </h3>
                    <div className="flex items-center space-x-2 mt-1">
                      <svg className="h-4 w-4 text-medical-slate" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                      </svg>
                      <p className="text-sm text-medical-slate">{analysis.date}</p>
                    </div>
                  </div>
                </div>
                <div className="flex items-center space-x-4">
                  <div className="text-right">
                    <span
                      className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold ${
                        analysis.result === 'Positive'
                          ? 'bg-medical-error/10 text-medical-error'
                          : 'bg-medical-success/10 text-medical-success'
                      }`}
                    >
                      {analysis.result}
                    </span>
                    <div className="text-sm text-medical-slate mt-1 font-medium">
                      Confidence: {analysis.confidence}
                    </div>
                  </div>
                  <button className="p-2 hover:bg-medical-light rounded-lg transition-colors">
                    <svg className="h-5 w-5 text-medical-slate" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Dashboard; 