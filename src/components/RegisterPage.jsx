import React, { useState } from "react";
import { Link } from "react-router-dom";
import { User, Mail, Eye, EyeOff } from "lucide-react";
import "./RegisterPage.css";

export default function RegisterPage() {
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [formData, setFormData] = useState({
    firstName: "",
    lastName: "",
    email: "",
    password: "",
    confirmPassword: "",
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // TODO: connect to your auth API
    console.log("Register submitted:", formData);
  };

  return (
    <div className="rp">
      <div className="rp-card">
        {/* Heading */}
        <h1 className="rp-title">Create Your Account</h1>
        <p className="rp-subtext">
          Join StudySystem AI and get the best project recommendations
        </p>

        {/* Form */}
        <form className="rp-form" onSubmit={handleSubmit}>
          <div className="rp-field">
            <label htmlFor="firstName" className="rp-label">
              First Name
            </label>
            <div className="rp-input-wrap">
              <User size={16} className="rp-input-icon" />
              <input
                id="firstName"
                name="firstName"
                type="text"
                placeholder="Enter your first name"
                value={formData.firstName}
                onChange={handleChange}
                className="rp-input"
                required
              />
            </div>
          </div>

          <div className="rp-field">
            <label htmlFor="lastName" className="rp-label">
              Last Name
            </label>
            <div className="rp-input-wrap">
              <User size={16} className="rp-input-icon" />
              <input
                id="lastName"
                name="lastName"
                type="text"
                placeholder="Enter your last name"
                value={formData.lastName}
                onChange={handleChange}
                className="rp-input"
                required
              />
            </div>
          </div>

          <div className="rp-field">
            <label htmlFor="email" className="rp-label">
              Email
            </label>
            <div className="rp-input-wrap">
              <Mail size={16} className="rp-input-icon" />
              <input
                id="email"
                name="email"
                type="email"
                placeholder="Enter your email"
                value={formData.email}
                onChange={handleChange}
                className="rp-input"
                autoComplete="email"
                required
              />
            </div>
          </div>

          <div className="rp-field">
            <label htmlFor="password" className="rp-label">
              Password
            </label>
            <div className="rp-input-wrap">
              <input
                id="password"
                name="password"
                type={showPassword ? "text" : "password"}
                placeholder="Create password"
                value={formData.password}
                onChange={handleChange}
                className="rp-input rp-input-no-left-icon"
                autoComplete="new-password"
                required
              />
              <button
                type="button"
                className="rp-input-toggle"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
          </div>

          <div className="rp-field">
            <label htmlFor="confirmPassword" className="rp-label">
              Confirm Password
            </label>
            <div className="rp-input-wrap">
              <input
                id="confirmPassword"
                name="confirmPassword"
                type={showConfirmPassword ? "text" : "password"}
                placeholder="Confirm password"
                value={formData.confirmPassword}
                onChange={handleChange}
                className="rp-input rp-input-no-left-icon"
                autoComplete="new-password"
                required
              />
              <button
                type="button"
                className="rp-input-toggle"
                onClick={() => setShowConfirmPassword((prev) => !prev)}
                aria-label={
                  showConfirmPassword ? "Hide password" : "Show password"
                }
              >
                {showConfirmPassword ? (
                  <EyeOff size={16} />
                ) : (
                  <Eye size={16} />
                )}
              </button>
            </div>
          </div>

          <button type="submit" className="rp-btn rp-btn-primary">
            Register
          </button>
        </form>

        {/* Login link */}
        <p className="rp-footer-text">
          Already have an account?{" "}
          <Link to="/login" className="rp-link rp-link-strong">
            Login
          </Link>
        </p>
      </div>
    </div>
  );
}