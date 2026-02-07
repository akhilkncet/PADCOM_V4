import React, { useState } from 'react';

interface SettingsState {
  notifications: boolean;
  darkMode: boolean;
  autoAnalysis: boolean;
  saveResults: boolean;
  confidenceThreshold: number;
}

const Settings: React.FC = () => {
  const [settings, setSettings] = useState<SettingsState>({
    notifications: true,
    darkMode: false,
    autoAnalysis: true,
    saveResults: true,
    confidenceThreshold: 90,
  });

  const handleToggle = (setting: keyof SettingsState) => {
    setSettings((prev) => ({
      ...prev,
      [setting]: !prev[setting],
    }));
  };

  const handleThresholdChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const value = parseInt(event.target.value);
    setSettings((prev) => ({
      ...prev,
      confidenceThreshold: value,
    }));
  };

  return (
    <div className="space-y-8 animate-fade-in">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
          <p className="text-medical-slate mt-1">Customize your diagnostic preferences</p>
        </div>
      </div>

      <div className="grid gap-6">
        {/* Notification Settings Card */}
        <div className="bg-white shadow-sm rounded-2xl border border-medical-border overflow-hidden">
          <div className="bg-gradient-to-r from-medical-primary/5 to-medical-accent/5 px-6 py-4 border-b border-medical-border">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-white rounded-lg shadow-sm">
                <svg className="h-5 w-5 text-medical-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
                </svg>
              </div>
              <h2 className="text-lg font-semibold text-gray-900">Preferences</h2>
            </div>
          </div>
          <div className="p-6 space-y-6">
            {/* Notifications */}
            <div className="flex items-start justify-between p-4 rounded-xl hover:bg-medical-light/30 transition-colors">
              <div className="flex-1">
                <div className="flex items-center space-x-2">
                  <h3 className="text-base font-semibold text-gray-900">
                    Notifications
                  </h3>
                  {settings.notifications && (
                    <span className="px-2 py-0.5 bg-medical-success/10 text-medical-success text-xs font-medium rounded-full">
                      Active
                    </span>
                  )}
                </div>
                <p className="text-sm text-medical-slate mt-1">
                  Receive notifications about analysis results and updates
                </p>
              </div>
              <button
                type="button"
                onClick={() => handleToggle('notifications')}
                className={`${
                  settings.notifications
                    ? 'bg-gradient-to-r from-medical-primary to-medical-accent'
                    : 'bg-gray-200'
                } relative inline-flex h-7 w-12 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-all duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-medical-primary focus:ring-offset-2 ml-4`}
              >
                <span
                  className={`${
                    settings.notifications ? 'translate-x-5' : 'translate-x-0'
                  } pointer-events-none inline-block h-6 w-6 transform rounded-full bg-white shadow-lg ring-0 transition duration-200 ease-in-out`}
                />
              </button>
            </div>

            {/* Dark Mode */}
            <div className="flex items-start justify-between p-4 rounded-xl hover:bg-medical-light/30 transition-colors">
              <div className="flex-1">
                <div className="flex items-center space-x-2">
                  <h3 className="text-base font-semibold text-gray-900">Dark Mode</h3>
                  {settings.darkMode && (
                    <span className="px-2 py-0.5 bg-medical-success/10 text-medical-success text-xs font-medium rounded-full">
                      Active
                    </span>
                  )}
                </div>
                <p className="text-sm text-medical-slate mt-1">
                  Enable dark mode for comfortable viewing in low-light conditions
                </p>
              </div>
              <button
                type="button"
                onClick={() => handleToggle('darkMode')}
                className={`${
                  settings.darkMode ? 'bg-gradient-to-r from-medical-primary to-medical-accent' : 'bg-gray-200'
                } relative inline-flex h-7 w-12 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-all duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-medical-primary focus:ring-offset-2 ml-4`}
              >
                <span
                  className={`${
                    settings.darkMode ? 'translate-x-5' : 'translate-x-0'
                  } pointer-events-none inline-block h-6 w-6 transform rounded-full bg-white shadow-lg ring-0 transition duration-200 ease-in-out`}
                />
              </button>
            </div>

            {/* Auto Analysis */}
            <div className="flex items-start justify-between p-4 rounded-xl hover:bg-medical-light/30 transition-colors">
              <div className="flex-1">
                <div className="flex items-center space-x-2">
                  <h3 className="text-base font-semibold text-gray-900">
                    Auto Analysis
                  </h3>
                  {settings.autoAnalysis && (
                    <span className="px-2 py-0.5 bg-medical-success/10 text-medical-success text-xs font-medium rounded-full">
                      Active
                    </span>
                  )}
                </div>
                <p className="text-sm text-medical-slate mt-1">
                  Automatically analyze images immediately after upload
                </p>
              </div>
              <button
                type="button"
                onClick={() => handleToggle('autoAnalysis')}
                className={`${
                  settings.autoAnalysis ? 'bg-gradient-to-r from-medical-primary to-medical-accent' : 'bg-gray-200'
                } relative inline-flex h-7 w-12 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-all duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-medical-primary focus:ring-offset-2 ml-4`}
              >
                <span
                  className={`${
                    settings.autoAnalysis ? 'translate-x-5' : 'translate-x-0'
                  } pointer-events-none inline-block h-6 w-6 transform rounded-full bg-white shadow-lg ring-0 transition duration-200 ease-in-out`}
                />
              </button>
            </div>

            {/* Save Results */}
            <div className="flex items-start justify-between p-4 rounded-xl hover:bg-medical-light/30 transition-colors">
              <div className="flex-1">
                <div className="flex items-center space-x-2">
                  <h3 className="text-base font-semibold text-gray-900">
                    Save Results
                  </h3>
                  {settings.saveResults && (
                    <span className="px-2 py-0.5 bg-medical-success/10 text-medical-success text-xs font-medium rounded-full">
                      Active
                    </span>
                  )}
                </div>
                <p className="text-sm text-medical-slate mt-1">
                  Automatically save analysis results for future reference
                </p>
              </div>
              <button
                type="button"
                onClick={() => handleToggle('saveResults')}
                className={`${
                  settings.saveResults ? 'bg-gradient-to-r from-medical-primary to-medical-accent' : 'bg-gray-200'
                } relative inline-flex h-7 w-12 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-all duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-medical-primary focus:ring-offset-2 ml-4`}
              >
                <span
                  className={`${
                    settings.saveResults ? 'translate-x-5' : 'translate-x-0'
                  } pointer-events-none inline-block h-6 w-6 transform rounded-full bg-white shadow-lg ring-0 transition duration-200 ease-in-out`}
                />
              </button>
            </div>
          </div>
        </div>

        {/* Confidence Threshold Card */}
        <div className="bg-white shadow-sm rounded-2xl border border-medical-border overflow-hidden">
          <div className="bg-gradient-to-r from-medical-primary/5 to-medical-accent/5 px-6 py-4 border-b border-medical-border">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-white rounded-lg shadow-sm">
                <svg className="h-5 w-5 text-medical-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              </div>
              <h2 className="text-lg font-semibold text-gray-900">Analysis Threshold</h2>
            </div>
          </div>
          <div className="p-6">
            <div className="space-y-4">
              <div>
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-base font-semibold text-gray-900">
                    Confidence Threshold
                  </h3>
                  <div className="flex items-center space-x-2">
                    <span className="text-2xl font-bold bg-gradient-to-r from-medical-primary to-medical-accent bg-clip-text text-transparent">
                      {settings.confidenceThreshold}%
                    </span>
                  </div>
                </div>
                <p className="text-sm text-medical-slate mb-4">
                  Set the minimum confidence level required for positive detection
                </p>
                <div className="relative pt-1">
                  <input
                    type="range"
                    min="50"
                    max="100"
                    value={settings.confidenceThreshold}
                    onChange={handleThresholdChange}
                    className="w-full h-2 bg-gradient-to-r from-medical-light to-medical-border rounded-full appearance-none cursor-pointer slider"
                    style={{
                      background: `linear-gradient(to right, rgb(99, 102, 241) 0%, rgb(236, 72, 153) ${settings.confidenceThreshold - 50}%, rgb(226, 232, 240) ${settings.confidenceThreshold - 50}%, rgb(226, 232, 240) 100%)`
                    }}
                  />
                  <div className="flex justify-between text-xs text-medical-slate mt-2">
                    <span>50%</span>
                    <span>75%</span>
                    <span>100%</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Settings; 