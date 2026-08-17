import React from "react";

import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import HomePage from "./components/HomePage";
import FeaturesPage from "./components/FeaturesPage";
import HowItWorksPage from "./components/HowItWorksPage";
import AboutPage from "./components/AboutPage";
import ContactPage from "./components/ContactPage";

import InterviewIntroPage from "./components/InterviewIntroPage";
import AcademicInfoPage from "./components/AcademicInfoPage";
import AIInterview from "./components/AIInterview";


function App() {
  return (
    <BrowserRouter>

      <Routes>

        {/* =========================================
            MAIN WEBSITE
        ========================================= */}

        <Route
          path="/"
          element={<HomePage />}
        />

        <Route
          path="/features"
          element={<FeaturesPage />}
        />

        <Route
          path="/how-it-works"
          element={<HowItWorksPage />}
        />

        <Route
          path="/about"
          element={<AboutPage />}
        />

        <Route
          path="/contact"
          element={<ContactPage />}
        />


        {/* =========================================
            AI PROJECT RECOMMENDATION FLOW
        ========================================= */}

        <Route
          path="/get-started"
          element={<InterviewIntroPage />}
        />

        <Route
          path="/interview/academic-info"
          element={<AcademicInfoPage />}
        />

        {/* Optional shorter alias */}
        <Route
          path="/academic-info"
          element={<AcademicInfoPage />}
        />

        <Route
          path="/interview"
          element={<AIInterview />}
        />


        {/* =========================================
            FALLBACK
        ========================================= */}

        <Route
          path="*"
          element={
            <Navigate
              to="/"
              replace
            />
          }
        />

      </Routes>

    </BrowserRouter>
  );
}


export default App;