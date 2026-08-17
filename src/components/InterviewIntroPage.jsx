import React from "react";
import { Link } from "react-router-dom";
import {
  GraduationCap,
  Clock,
  ClipboardList,
  Brain,
  Target,
  ShieldCheck,
  ArrowRight,
} from "lucide-react";
import "./InterviewIntroPage.css";

const CHECKLIST = [
  {
    icon: ClipboardList,
    title: "Personalized Questions",
    description: "Questions tailored to your profile",
  },
  {
    icon: Brain,
    title: "AI Powered Analysis",
    description: "Advanced AI matches the best topics",
  },
  {
    icon: Target,
    title: "Accurate Recommendations",
    description: "High accuracy project suggestions",
  },
  {
    icon: ShieldCheck,
    title: "100% Private & Secure",
    description: "Your data is completely safe",
  },
];

export default function InterviewIntroPage() {
  return (
    <div className="iip">
      {/* Logo */}
      <div className="iip-logo">
        <GraduationCap size={22} className="iip-logo-icon" />
        <span>
          StudySystem <span className="iip-logo-accent">AI</span>
        </span>
      </div>

      <div className="iip-content">
        {/* Left card */}
        <div className="iip-card">
          <h1 className="iip-title">
            Welcome to your
            <br />
            AI Project Interview
          </h1>

          <p className="iip-subtext">
            I'll ask you a few questions to understand your academic
            background, technical skills and career goals.
          </p>

          <div className="iip-time-badge">
            <Clock size={14} />
            <span>Estimated Time : 5-8 Minutes</span>
          </div>

          <ul className="iip-checklist">
            {CHECKLIST.map((item) => {
              const Icon = item.icon;
              return (
                <li className="iip-checklist-item" key={item.title}>
                  <span className="iip-checklist-icon">
                    <Icon size={16} />
                  </span>
                  <div>
                    <div className="iip-checklist-title">{item.title}</div>
                    <div className="iip-checklist-desc">
                      {item.description}
                    </div>
                  </div>
                </li>
              );
            })}
          </ul>

         <Link to="/interview/academic-info" className="iip-btn">
            Start Interview
            <ArrowRight size={16} />
          </Link>
        </div>

        {/* Right illustration */}
        <div className="iip-illustration">
          {/* Replace with your own robot illustration / image */}
          <img
            src="/assets/bot.jpeg"
            alt="AI assistant robot"
            className="iip-illustration-img"
          />
        </div>
      </div>
    </div>
  );
}