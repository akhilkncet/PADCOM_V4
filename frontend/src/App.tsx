import React, { Suspense, lazy } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/layout/Navbar';
import Sidebar from './components/layout/Sidebar';
import Dashboard from './pages/Dashboard';
import Settings from './pages/Settings';
import LoadingScreen from './components/LoadingScreen';
import './App.css';

// Lazy load the pages
const BrainTumorAnalysis = lazy(() => import('./pages/BrainTumorAnalysis'));
const PneumoniaAnalysis = lazy(() => import('./pages/PneumoniaAnalysis'));
const BoneFractureDetection = lazy(() => import('./pages/BoneFractureDetection'));

const App: React.FC = () => {
  return (
    <Router>
      <div className="min-h-screen bg-gradient-to-br from-medical-background via-white to-medical-light/50">
        <div className="fixed inset-0 overflow-hidden pointer-events-none">
          <div className="absolute -top-40 -right-40 w-80 h-80 bg-medical-primary/5 rounded-full blur-3xl"></div>
          <div className="absolute top-1/2 -left-40 w-80 h-80 bg-medical-accent/5 rounded-full blur-3xl"></div>
          <div className="absolute -bottom-40 right-1/3 w-80 h-80 bg-purple-500/5 rounded-full blur-3xl"></div>
        </div>
        <Navbar />
        <div className="flex relative">
          <Sidebar />
          <main className="flex-1 p-8 max-w-7xl mx-auto w-full">
            <Suspense fallback={<LoadingScreen />}>
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/brain-tumor" element={<BrainTumorAnalysis />} />
                <Route path="/pneumonia" element={<PneumoniaAnalysis />} />
                <Route path="/bone-fracture" element={<BoneFractureDetection />} />
                <Route path="/settings" element={<Settings />} />
              </Routes>
            </Suspense>
          </main>
        </div>
      </div>
    </Router>
  );
};

export default App;