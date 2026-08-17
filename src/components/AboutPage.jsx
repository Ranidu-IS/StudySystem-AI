import React from "react";
import { Link, useLocation } from "react-router-dom";
import { GraduationCap, Eye, Target, Heart } from "lucide-react";
import "./AboutPage.css";

const NAV_LINKS = [
  { label: "Home", to: "/" },
  { label: "Features", to: "/features" },
  { label: "How It Works", to: "/how-it-works" },
  { label: "About", to: "/about" },
  { label: "Contact", to: "/contact" },
];

const VALUE_CARDS = [
  {
    icon: Eye,
    title: "Our Vision",
    description:
      "To become the most trusted AI platform for academic project guidance worldwide.",
  },
  {
    icon: Target,
    title: "Our Mission",
    description:
      "Empowering students with intelligent recommendations for innovative and impactful projects.",
  },
  {
    icon: Heart,
    title: "Our Values",
    description:
      "Accuracy, Transparency, Innovation and Student Success are at the heart of what we do.",
  },
];

const STATS = [
  { value: "2026", label: "Founded" },
  { value: "10K+", label: "Recommendations" },
  { value: "95%", label: "Student Satisfaction" },
  { value: "24/7", label: "Support" },
];

export default function AboutPage() {
  const location = useLocation();

  return (
    <div className="ap">
      {/* Navbar */}
      <header className="ap-navbar">
        <div className="ap-navbar-inner">
          <div className="ap-logo">
            <GraduationCap size={22} className="ap-logo-icon" />
            <span>
              StudySystem <span className="ap-logo-accent">AI</span>
            </span>
          </div>

          <nav className="ap-nav-links">
            {NAV_LINKS.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className={
                  location.pathname === link.to
                    ? "ap-nav-link ap-nav-link-active"
                    : "ap-nav-link"
                }
              >
                {link.label}
              </Link>
            ))}
          </nav>
        </div>
      </header>

      {/* Page content */}
      <main className="ap-main">
        <div className="ap-intro">
          <div className="ap-intro-text">
            <h1 className="ap-title">About StudySystem AI</h1>
            <p className="ap-paragraph">
              StudySystem AI was created with a simple mission: help students
              find the most suitable and innovative final year project topics
              using artificial intelligence.
            </p>
            <p className="ap-paragraph">
              We understand that choosing the right project is one of the
              most important decisions for a final year student. That's why
              we combine machine learning, expert knowledge and real-world
              data to provide accurate, relevant and personalized
              recommendations.
            </p>
          </div>

          <div className="ap-intro-image">
            {/* Replace with your own illustration / image if you have one */}
            <img
              src="/assets/about-team.png"
              alt="Students collaborating on a laptop"
              className="ap-intro-img"
            />
          </div>
        </div>

        {/* Vision / Mission / Values cards */}
        <div className="ap-cards">
          {VALUE_CARDS.map((card) => {
            const Icon = card.icon;
            return (
              <div className="ap-card" key={card.title}>
                <div className="ap-card-icon">
                  <Icon size={22} />
                </div>
                <h3 className="ap-card-title">{card.title}</h3>
                <p className="ap-card-desc">{card.description}</p>
              </div>
            );
          })}
        </div>

        {/* Stats strip */}
        <div className="ap-stats">
          {STATS.map((stat) => (
            <div className="ap-stat" key={stat.label}>
              <div className="ap-stat-value">{stat.value}</div>
              <div className="ap-stat-label">{stat.label}</div>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}