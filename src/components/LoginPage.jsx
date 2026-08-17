import React, { useState } from "react";
import { Link } from "react-router-dom";
import { GraduationCap, Mail, Lock, Eye, EyeOff } from "lucide-react";
import "./LoginPage.css";

export default function Loginpage() {
  const [showPassword, setShowPassword] = useState(false);
  const [formData, setFormData] = useState({
    email: "",
    password: "",
    rememberMe: false,
  });

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: type === "checkbox" ? checked : value,
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // TODO: connect to your auth API
    console.log("Login submitted:", formData);
  };

  return (
    <div className="lp">
      <div className="lp-card">
        {/* Logo */}
        <div className="lp-logo">
          <div className="lp-logo-icon-wrap">
            <GraduationCap size={28} className="lp-logo-icon" />
          </div>
          <span className="lp-logo-text">
            StudySystem <span className="lp-logo-accent">AI</span>
          </span>
        </div>

        {/* Heading */}
        <h1 className="lp-title">Welcome Back</h1>
        <p className="lp-subtext">Sign in to continue your journey</p>

        {/* Form */}
        <form className="lp-form" onSubmit={handleSubmit}>
          <div className="lp-field">
            <label htmlFor="email" className="lp-label">
              Email
            </label>
            <div className="lp-input-wrap">
              <Mail size={16} className="lp-input-icon" />
              <input
                id="email"
                name="email"
                type="email"
                placeholder="Enter your email"
                value={formData.email}
                onChange={handleChange}
                className="lp-input"
                autoComplete="email"
                required
              />
            </div>
          </div>

          <div className="lp-field">
            <label htmlFor="password" className="lp-label">
              Password
            </label>
            <div className="lp-input-wrap">
              <Lock size={16} className="lp-input-icon" />
              <input
                id="password"
                name="password"
                type={showPassword ? "text" : "password"}
                placeholder="Enter your password"
                value={formData.password}
                onChange={handleChange}
                className="lp-input"
                autoComplete="current-password"
                required
              />
              <button
                type="button"
                className="lp-input-toggle"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
          </div>

          <div className="lp-row">
            <label className="lp-checkbox-wrap">
              <input
                type="checkbox"
                name="rememberMe"
                checked={formData.rememberMe}
                onChange={handleChange}
                className="lp-checkbox"
              />
              <span>Remember Me</span>
            </label>

            <a href="#forgot-password" className="lp-link">
              Forgot Password?
            </a>
          </div>

          <button type="submit" className="lp-btn lp-btn-primary">
            Login
          </button>
        </form>

        {/* Divider */}
        <div className="lp-divider">
          <span>Or continue with</span>
        </div>

        {/* Google login */}
        <button type="button" className="lp-btn lp-btn-google">
          <GoogleIcon />
          Google
        </button>

        {/* Register link */}
        <p className="lp-footer-text">
          Don&apos;t have an account?{" "}
          <Link to="/register" className="lp-link lp-link-strong">
            Register
          </Link>
        </p>
      </div>
    </div>
  );
}

function GoogleIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true">
      <path
        fill="#FFC107"
        d="M43.6 20.5H42V20H24v8h11.3c-1.6 4.6-6 8-11.3 8-6.6 0-12-5.4-12-12s5.4-12 12-12c3 0 5.8 1.1 7.9 3l5.7-5.7C34.6 6.1 29.6 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.3-.4-3.5z"
      />
      <path
        fill="#FF3D00"
        d="M6.3 14.7l6.6 4.8C14.6 15.9 18.9 13 24 13c3 0 5.8 1.1 7.9 3l5.7-5.7C34.6 6.1 29.6 4 24 4 16.3 4 9.6 8.3 6.3 14.7z"
      />
      <path
        fill="#4CAF50"
        d="M24 44c5.5 0 10.4-1.9 14.3-5.1l-6.6-5.4C29.7 35.4 27 36 24 36c-5.3 0-9.7-3.4-11.3-8.1l-6.6 5.1C9.5 39.6 16.2 44 24 44z"
      />
      <path
        fill="#1976D2"
        d="M43.6 20.5H42V20H24v8h11.3c-.8 2.3-2.2 4.2-4.1 5.6l6.6 5.4C40.9 36.6 44 30.9 44 24c0-1.3-.1-2.3-.4-3.5z"
      />
    </svg>
  );
}