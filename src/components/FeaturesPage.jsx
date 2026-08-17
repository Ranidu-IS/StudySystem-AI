import React from "react";
import { Link, useLocation } from "react-router-dom";
import {
  GraduationCap,
  Brain,
  User,
  BarChart3,
  FileText,
  MessageSquareHeart,
} from "lucide-react";
import "./FeaturesPage.css";

const NAV_LINKS = [
  { label: "Home", to: "/" },
  { label: "Features", to: "/features" },
  { label: "How It Works", to: "/how-it-works" },
  { label: "About", to: "/about" },
  { label: "Contact", to: "/contact" },
];

const FEATURES = [
  {
    icon: Brain,
    color: "fp-icon-blue",
    title: "AI-Powered Recommendation",
    description:
      "Our machine learning models analyze your profile and recommend the most suitable projects for you.",
  },
  {
    icon: User,
    color: "fp-icon-green",
    title: "Personalized For You",
    description:
      "Results are personalized based on your skills, interests, academic background and career goals.",
  },
  {
    icon: BarChart3,
    color: "fp-icon-purple",
    title: "Smart Analytics",
    description:
      "Get insights on trending technologies, popular domains and project success statistics.",
  },
  {
    icon: FileText,
    color: "fp-icon-teal",
    title: "Detailed Project Info",
    description:
      "Each topic comes with description, required skills, technologies, AI techniques and more.",
  },
  {
    icon: MessageSquareHeart,
    color: "fp-icon-pink",
    title: "Feedback System",
    description:
      "Rate and give feedback to improve recommendations for future students.",
  },
];

export default function FeaturesPage() {
  const location = useLocation();

  return (
    <div className="fp">
      {/* Navbar */}
      <header className="fp-navbar">
        <div className="fp-navbar-inner">
          <div className="fp-logo">
            <GraduationCap size={22} className="fp-logo-icon" />
            <span>
              StudySystem <span className="fp-logo-accent">AI</span>
            </span>
          </div>

          <nav className="fp-nav-links">
            {NAV_LINKS.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className={
                  location.pathname === link.to
                    ? "fp-nav-link fp-nav-link-active"
                    : "fp-nav-link"
                }
              >
                {link.label}
              </Link>
            ))}
          </nav>
        </div>
      </header>

      {/* Page content */}
      <main className="fp-main">
        <h1 className="fp-title">Features</h1>
        <p className="fp-subtitle">
          Powerful features designed to help you find the perfect final year
          project
        </p>

        <div className="fp-grid">
          {FEATURES.map((feature) => {
            const Icon = feature.icon;
            return (
              <div className="fp-card" key={feature.title}>
                <div className={`fp-card-icon ${feature.color}`}>
                  <Icon size={24} />
                </div>
                <h3 className="fp-card-title">{feature.title}</h3>
                <p className="fp-card-desc">{feature.description}</p>
              </div>
            );
          })}
        </div>
      </main>
    </div>
  );
}