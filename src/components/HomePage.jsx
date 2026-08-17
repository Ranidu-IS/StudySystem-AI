import React from "react";
import { Link } from "react-router-dom";
import {
  GraduationCap,
  Users,
  FolderKanban,
  TrendingUp,
  Sparkles,
  BadgeCheck,
  UserCheck,
  ShieldCheck,
} from "lucide-react";
import "./HomePage.css";

export default function HomePage() {
  return (
    <div className="hp">
      {/* Navbar */}
      <header className="hp-navbar">
        <div className="hp-navbar-inner">
          <div className="hp-logo">
            <GraduationCap size={22} className="hp-logo-icon" />
            <span>
              StudySystem <span className="hp-logo-accent">AI</span>
            </span>
          </div>

          <nav className="hp-nav-links">
            <Link to="/">Home</Link>
            <Link to="/features">Features</Link>
            <Link to="/how-it-works">How It Works</Link>
            <Link to="/about">About</Link>
            <Link to="/contact">Contact</Link>
          </nav>
        </div>
      </header>

      {/* Hero */}
      <main className="hp-hero">
        <div className="hp-hero-inner">
          {/* Left column */}
          <div className="hp-hero-left">
            <h1 className="hp-hero-title">
              Find the Perfect Final Year Project
              <br />
              with <span className="hp-hero-title-accent">AI Assistance</span>
            </h1>

            <p className="hp-hero-subtext">
              StudySystem AI analyzes your skills, interests and goals to
              recommend the most suitable final year project topics for your
              success.
            </p>

            <div className="hp-hero-cta">
              <Link to="/get-started" className="hp-btn hp-btn-primary">
                Get Started
              </Link>
            </div>

            <div className="hp-stats">
              <div className="hp-stat">
                <Users size={20} className="hp-stat-icon" />
                <div>
                  <div className="hp-stat-value">1500+</div>
                  <div className="hp-stat-label">Students</div>
                </div>
              </div>

              <div className="hp-stat">
                <FolderKanban size={20} className="hp-stat-icon" />
                <div>
                  <div className="hp-stat-value">300+</div>
                  <div className="hp-stat-label">Projects</div>
                </div>
              </div>

              <div className="hp-stat">
                <TrendingUp size={20} className="hp-stat-icon" />
                <div>
                  <div className="hp-stat-value">95%</div>
                  <div className="hp-stat-label">Accuracy</div>
                </div>
              </div>
            </div>
          </div>

          {/* Right column */}
          <div className="hp-hero-right">
            <div className="hp-hero-illustration">
              {/* Replace this block with your own illustration / image */}
              <img
                src="/assets/lap.jpeg"
                alt="Student working on laptop"
                className="hp-illustration-img"
              />
            </div>
          </div>
        </div>

        {/* Bottom feature strip */}
        <div className="hp-feature-strip">
          <div className="hp-feature-item">
            <ShieldCheck size={20} className="hp-feature-icon" />
            <span>Smart Recommendation</span>
          </div>
          <div className="hp-feature-item">
            <Sparkles size={20} className="hp-feature-icon" />
            <span>AI Powered Analysis</span>
          </div>
          <div className="hp-feature-item">
            <UserCheck size={20} className="hp-feature-icon" />
            <span>Personalized For You</span>
          </div>
          <div className="hp-feature-item">
            <BadgeCheck size={20} className="hp-feature-icon" />
            <span>Save &amp; Compare</span>
          </div>
          <div className="hp-feature-item">
            <TrendingUp size={20} className="hp-feature-icon" />
            <span>Better Future</span>
          </div>
        </div>
      </main>
    </div>
  );
}