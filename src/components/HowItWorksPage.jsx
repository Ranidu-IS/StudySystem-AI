import React from "react";
import { Link, useLocation } from "react-router-dom";
import {
  GraduationCap,
  ClipboardList,
  Brain,
  Star,
  Bookmark,
  BarChart3,
  ShieldCheck,
  UserCheck,
} from "lucide-react";
import "./HowItWorksPage.css";

const NAV_LINKS = [
  { label: "Home", to: "/" },
  { label: "Features", to: "/features" },
  { label: "How It Works", to: "/how-it-works" },
  { label: "About", to: "/about" },
  { label: "Contact", to: "/contact" },
];

const STEPS = [
  {
    number: 1,
    icon: ClipboardList,
    color: "hiw-icon-green",
    title: "Answer Questionnaire",
    description:
      "Tell us about your skills, interests, preferred technologies and goals.",
  },
  {
    number: 2,
    icon: Brain,
    color: "hiw-icon-orange",
    title: "AI Analyzes Profile",
    description:
      "Our AI engine processes your responses using machine learning.",
  },
  {
    number: 3,
    icon: Star,
    color: "hiw-icon-purple",
    title: "Get Recommendations",
    description:
      "Receive a list of personalized project topics ranked by suitability.",
  },
  {
    number: 4,
    icon: Bookmark,
    color: "hiw-icon-teal",
    title: "Make the Best Choice",
    description:
      "Choose the perfect project, save your favorites and compare easily.",
  },
];

const TECH_ITEMS = [
  {
    icon: BarChart3,
    title: "Machine Learning Models",
    subtitle: "Classification & Prediction",
  },
  {
    icon: ShieldCheck,
    title: "Rule-Based Expert System",
    subtitle: "Knowledge & Experience",
  },
  {
    icon: UserCheck,
    title: "Content-Based Filtering",
    subtitle: "Similarity Matching",
  },
];

export default function HowItWorksPage() {
  const location = useLocation();

  return (
    <div className="hiw">
      {/* Navbar */}
      <header className="hiw-navbar">
        <div className="hiw-navbar-inner">
          <div className="hiw-logo">
            <GraduationCap size={22} className="hiw-logo-icon" />
            <span>
              StudySystem <span className="hiw-logo-accent">AI</span>
            </span>
          </div>

          <nav className="hiw-nav-links">
            {NAV_LINKS.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className={
                  location.pathname === link.to
                    ? "hiw-nav-link hiw-nav-link-active"
                    : "hiw-nav-link"
                }
              >
                {link.label}
              </Link>
            ))}
          </nav>
        </div>
      </header>

      {/* Page content */}
      <main className="hiw-main">
        <h1 className="hiw-title">How It Works</h1>
        <p className="hiw-subtitle">
          Simple steps to get your perfect project recommendation
        </p>

        {/* Steps timeline */}
        <div className="hiw-steps">
          {STEPS.map((step, index) => {
            const Icon = step.icon;
            return (
              <React.Fragment key={step.number}>
                <div className="hiw-step">
                  <div className={`hiw-step-icon ${step.color}`}>
                    <Icon size={22} />
                    <span className="hiw-step-number">{step.number}</span>
                  </div>
                  <h3 className="hiw-step-title">{step.title}</h3>
                  <p className="hiw-step-desc">{step.description}</p>
                </div>
                {index < STEPS.length - 1 && (
                  <div className="hiw-step-connector" aria-hidden="true" />
                )}
              </React.Fragment>
            );
          })}
        </div>

        {/* AI Technology panel */}
        <div className="hiw-tech-panel">
          <div className="hiw-tech-left">
            <h2 className="hiw-tech-title">Our AI Technology</h2>
            <p className="hiw-tech-desc">
              We combine Machine Learning, Rule-Based Expert Systems and
              Content-Based Filtering to deliver highly accurate and relevant
              recommendations.
            </p>

            <ul className="hiw-tech-list">
              {TECH_ITEMS.map((item) => {
                const Icon = item.icon;
                return (
                  <li className="hiw-tech-item" key={item.title}>
                    <span className="hiw-tech-item-icon">
                      <Icon size={16} />
                    </span>
                    <div>
                      <div className="hiw-tech-item-title">{item.title}</div>
                      <div className="hiw-tech-item-subtitle">
                        {item.subtitle}
                      </div>
                    </div>
                  </li>
                );
              })}
            </ul>
          </div>

          <div className="hiw-tech-right">
            {/* Replace with your own illustration / image if you have one */}
            <img
              src="/assets/ai-tech-laptop.webp"
              alt="AI technology dashboard on laptop"
              className="hiw-tech-img"
            />
          </div>
        </div>
      </main>
    </div>
  );
}