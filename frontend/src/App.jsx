import { useEffect } from 'react';
import { BrowserRouter, Route, Routes, useLocation } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { VelaProvider } from './context/VelaContext';
import { ProtectedRoute } from './components/ProtectedRoute';
import { Navbar } from './components/Navbar';
import { Footer } from './components/Footer';
import { AppLayout } from './layouts/AppLayout';
import { LandingPage } from './pages/LandingPage';
import { ProjectRoadmapPage } from './pages/ProjectRoadmapPage';
import { ExploreCareersPage } from './pages/careers/ExploreCareersPage';
import { CareerDetailPage } from './pages/careers/CareerDetailPage';
import { CareerRoadmap12Page } from './pages/careers/CareerRoadmap12Page';
import { CareerMonthPage } from './pages/careers/CareerMonthPage';
import { CareerProjectsPage } from './pages/careers/CareerProjectsPage';
import { CareerDashboardPage } from './pages/careers/CareerDashboardPage';
import { CareerComparePage } from './pages/careers/CareerComparePage';
import { ScoringPage } from './pages/ScoringPage';
import { LoginPage, RegisterPage } from './pages/AuthPages';
import { DashboardPage } from './pages/DashboardPage';
import { ResumeBuilderPage } from './pages/ResumeBuilderPage';
import { ResumeAnalyserPage } from './pages/ResumeAnalyserPage';
import { JobsPage } from './pages/JobsPage';
import { SkillGapPage } from './pages/SkillGapPage';
import { RoadmapPage } from './pages/RoadmapPage';
import { ProgressPage } from './pages/ProgressPage';
import { ProfilePage } from './pages/ProfilePage';

function ScrollManager() {
  const { pathname, hash } = useLocation();
  useEffect(() => {
    if (hash) {
      const target = document.getElementById(hash.replace('#', ''));
      if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        return;
      }
    }
    window.scrollTo({ top: 0, behavior: 'auto' });
  }, [pathname, hash]);
  return null;
}

function PublicShell({ children }) {
  return (
    <div className="flex min-h-screen flex-col bg-white text-[#0B1628]">
      <Navbar />
      <main className="flex-1">{children}</main>
      <Footer />
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <VelaProvider>
          <ScrollManager />
          <Routes>
            <Route
              path="/"
              element={
                <PublicShell>
                  <LandingPage />
                </PublicShell>
              }
            />
            <Route
              path="/scoring"
              element={
                <PublicShell>
                  <ScoringPage />
                </PublicShell>
              }
            />
            <Route
              path="/build-roadmap"
              element={
                <PublicShell>
                  <ProjectRoadmapPage />
                </PublicShell>
              }
            />
            <Route
              path="/careers"
              element={
                <PublicShell>
                  <ExploreCareersPage />
                </PublicShell>
              }
            />
            <Route
              path="/careers/compare"
              element={
                <PublicShell>
                  <CareerComparePage />
                </PublicShell>
              }
            />
            <Route
              path="/careers/:slug"
              element={
                <PublicShell>
                  <CareerDetailPage />
                </PublicShell>
              }
            />
            <Route
              path="/careers/:slug/roadmap"
              element={
                <PublicShell>
                  <CareerRoadmap12Page />
                </PublicShell>
              }
            />
            <Route
              path="/careers/:slug/months/:monthNumber"
              element={
                <PublicShell>
                  <CareerMonthPage />
                </PublicShell>
              }
            />
            <Route
              path="/careers/:slug/projects"
              element={
                <PublicShell>
                  <CareerProjectsPage />
                </PublicShell>
              }
            />
            <Route
              path="/login"
              element={
                <PublicShell>
                  <LoginPage />
                </PublicShell>
              }
            />
            <Route
              path="/register"
              element={
                <PublicShell>
                  <RegisterPage />
                </PublicShell>
              }
            />

            {/* Protected Application Routes */}
            <Route
              element={
                <ProtectedRoute>
                  <AppLayout />
                </ProtectedRoute>
              }
            >
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/career-dashboard" element={<CareerDashboardPage />} />
              <Route path="/resume-builder" element={<ResumeBuilderPage />} />
              <Route path="/resume-analyser" element={<ResumeAnalyserPage />} />
              <Route path="/jobs" element={<JobsPage />} />
              <Route path="/job-matching" element={<JobsPage />} />
              <Route path="/skill-gap" element={<SkillGapPage />} />
              <Route path="/roadmap" element={<RoadmapPage />} />
              <Route path="/learning-roadmap" element={<RoadmapPage />} />
              <Route path="/progress" element={<ProgressPage />} />
              <Route path="/profile" element={<ProfilePage />} />
            </Route>

            <Route
              path="*"
              element={
                <PublicShell>
                  <LandingPage />
                </PublicShell>
              }
            />
          </Routes>
        </VelaProvider>
      </BrowserRouter>
    </AuthProvider>
  );
}
