import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import emailjs from "@emailjs/browser";
import { GraduationCap, Mail, Phone, MapPin, Clock, Send, ShieldCheck } from "lucide-react";
import "./ContactPage.css";

// Main contact-message template (already set up)
const EMAILJS_SERVICE_ID = "service_p69466p";
const EMAILJS_TEMPLATE_ID = "template_6l6jmtn";
const EMAILJS_PUBLIC_KEY = "pqlYjA8waOXMucsaV";

// TODO: replace this with the Template ID of the new OTP template you just created
const EMAILJS_OTP_TEMPLATE_ID = "template_wiughzi";

const NAV_LINKS = [
  { label: "Home", to: "/" },
  { label: "Features", to: "/features" },
  { label: "How It Works", to: "/how-it-works" },
  { label: "About", to: "/about" },
  { label: "Contact", to: "/contact" },
];

const CONTACT_INFO = [
  {
    icon: Mail,
    label: "Email",
    lines: ["ranidu202@gmail.com"],
  },
  {
    icon: Phone,
    label: "Phone",
    lines: ["0771866202"],
  },
  {
    icon: MapPin,
    label: "Address",
    lines: ["No. 123, Education Lane,", "Colombo 07, Sri Lanka"],
  },
  {
    icon: Clock,
    label: "Working Hours",
    lines: ["Monday - Friday: 9:00 AM - 6:00 PM", "Saturday: 9:00 AM - 1:00 PM"],
  },
];

function FacebookIcon(props) {
  return (
    <svg viewBox="0 0 24 24" fill="currentColor" {...props}>
      <path d="M13.5 21v-7.5h2.5l.4-3H13.5V8.4c0-.87.24-1.46 1.5-1.46h1.6V4.3C16.3 4.2 15.4 4 14.3 4c-2.3 0-3.8 1.4-3.8 4v2.5H8v3h2.5V21h3z" />
    </svg>
  );
}

function LinkedinIcon(props) {
  return (
    <svg viewBox="0 0 24 24" fill="currentColor" {...props}>
      <path d="M6.94 8.5H3.56V20h3.38V8.5zM5.25 3.5a1.97 1.97 0 1 0 0 3.94 1.97 1.97 0 0 0 0-3.94zM20.44 20h-3.37v-5.9c0-1.4-.03-3.2-1.95-3.2-1.96 0-2.26 1.53-2.26 3.1V20H9.5V8.5h3.24v1.57h.05c.45-.86 1.56-1.77 3.21-1.77 3.43 0 4.06 2.26 4.06 5.2V20z" />
    </svg>
  );
}

// TODO: replace the Facebook "#" placeholder once you have that profile URL
const SOCIAL_LINKS = [
  { icon: FacebookIcon, href: "#", label: "Facebook" },
  {
    icon: LinkedinIcon,
    href: "https://www.linkedin.com/in/ranidu-lakshan-30b9032b7/",
    label: "LinkedIn",
  },
];

function generateOtp() {
  return Math.floor(100000 + Math.random() * 900000).toString(); // 6-digit code
}

export default function ContactPage() {
  const location = useLocation();
  const [formData, setFormData] = useState({
    name: "",
    email: "",
    subject: "",
    message: "",
  });

  // "form" -> filling the message, "otp" -> waiting for OTP entry
  const [step, setStep] = useState("form");
  const [generatedOtp, setGeneratedOtp] = useState("");
  const [otpInput, setOtpInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [statusMessage, setStatusMessage] = useState("");
  const [statusType, setStatusType] = useState(""); // "success" | "error"

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  // Step 1: user clicks "Send Message" -> generate OTP and email it to them
  const handleRequestOtp = (e) => {
    e.preventDefault();
    setIsSending(true);
    setStatusMessage("");
    setStatusType("");

    const otp = generateOtp();

    emailjs
      .send(
        EMAILJS_SERVICE_ID,
        EMAILJS_OTP_TEMPLATE_ID,
        { email: formData.email, otp },
        { publicKey: EMAILJS_PUBLIC_KEY }
      )
      .then(() => {
        setGeneratedOtp(otp);
        setStep("otp");
        setStatusMessage(`A verification code was sent to ${formData.email}.`);
        setStatusType("success");
      })
      .catch((error) => {
        console.error("EmailJS OTP error:", error);
        setStatusMessage("Could not send verification code. Please check the email and try again.");
        setStatusType("error");
      })
      .finally(() => {
        setIsSending(false);
      });
  };

  // Step 2: user enters OTP -> if correct, actually send the contact message
  const handleVerifyAndSend = (e) => {
    e.preventDefault();

    if (otpInput.trim() !== generatedOtp) {
      setStatusMessage("Incorrect code. Please check and try again.");
      setStatusType("error");
      return;
    }

    setIsSending(true);
    setStatusMessage("");
    setStatusType("");

    emailjs
      .send(EMAILJS_SERVICE_ID, EMAILJS_TEMPLATE_ID, formData, {
        publicKey: EMAILJS_PUBLIC_KEY,
      })
      .then(() => {
        setStatusMessage("Message sent successfully! We'll get back to you soon.");
        setStatusType("success");
        setFormData({ name: "", email: "", subject: "", message: "" });
        setOtpInput("");
        setGeneratedOtp("");
        setStep("form");
      })
      .catch((error) => {
        console.error("EmailJS send error:", error);
        setStatusMessage("Something went wrong sending your message. Please try again.");
        setStatusType("error");
      })
      .finally(() => {
        setIsSending(false);
      });
  };

  const handleCancelOtp = () => {
    setStep("form");
    setOtpInput("");
    setGeneratedOtp("");
    setStatusMessage("");
    setStatusType("");
  };

  return (
    <div className="cp">
      {/* Navbar */}
      <header className="cp-navbar">
        <div className="cp-navbar-inner">
          <div className="cp-logo">
            <GraduationCap size={22} className="cp-logo-icon" />
            <span>
              StudySystem <span className="cp-logo-accent">AI</span>
            </span>
          </div>

          <nav className="cp-nav-links">
            {NAV_LINKS.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className={
                  location.pathname === link.to
                    ? "cp-nav-link cp-nav-link-active"
                    : "cp-nav-link"
                }
              >
                {link.label}
              </Link>
            ))}
          </nav>
        </div>
      </header>

      {/* Page content */}
      <main className="cp-main">
        <div className="cp-grid">
          {/* Left column */}
          <div className="cp-left">
            <h1 className="cp-title">Contact Us</h1>
            <p className="cp-subtitle">
              We are here to help you.
              <br />
              Get in touch with us anytime!
            </p>

            <div className="cp-info-list">
              {CONTACT_INFO.map((item) => {
                const Icon = item.icon;
                return (
                  <div className="cp-info-item" key={item.label}>
                    <span className="cp-info-icon">
                      <Icon size={18} />
                    </span>
                    <div>
                      <div className="cp-info-label">{item.label}</div>
                      {item.lines.map((line) => (
                        <div className="cp-info-line" key={line}>
                          {line}
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="cp-social">
              <div className="cp-social-title">Follow Us</div>
              <div className="cp-social-icons">
                {SOCIAL_LINKS.map((social) => {
                  const Icon = social.icon;
                  return (
                    <a
                      href={social.href}
                      key={social.label}
                      className={`cp-social-icon ${social.className || ""}`}
                      aria-label={social.label}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      <Icon size={18} />
                    </a>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Right column — form */}
          <div className="cp-right">
            <div className="cp-form-card">
              <h2 className="cp-form-title">Send Us a Message</h2>

              {step === "form" && (
                <form className="cp-form" onSubmit={handleRequestOtp}>
                  <div className="cp-field">
                    <label htmlFor="name" className="cp-label">
                      Your Name
                    </label>
                    <input
                      id="name"
                      name="name"
                      type="text"
                      placeholder="Enter your name"
                      value={formData.name}
                      onChange={handleChange}
                      className="cp-input"
                      required
                    />
                  </div>

                  <div className="cp-field">
                    <label htmlFor="email" className="cp-label">
                      Email
                    </label>
                    <input
                      id="email"
                      name="email"
                      type="email"
                      placeholder="Enter your email"
                      value={formData.email}
                      onChange={handleChange}
                      className="cp-input"
                      required
                    />
                  </div>

                  <div className="cp-field">
                    <label htmlFor="subject" className="cp-label">
                      Subject
                    </label>
                    <input
                      id="subject"
                      name="subject"
                      type="text"
                      placeholder="Enter subject"
                      value={formData.subject}
                      onChange={handleChange}
                      className="cp-input"
                      required
                    />
                  </div>

                  <div className="cp-field">
                    <label htmlFor="message" className="cp-label">
                      Message
                    </label>
                    <textarea
                      id="message"
                      name="message"
                      placeholder="Type your message here..."
                      value={formData.message}
                      onChange={handleChange}
                      className="cp-textarea"
                      rows={5}
                      required
                    />
                  </div>

                  <button
                    type="submit"
                    className="cp-btn cp-btn-primary"
                    disabled={isSending}
                  >
                    <Send size={16} />
                    {isSending ? "Sending code..." : "Send Message"}
                  </button>

                  {statusMessage && (
                    <p className={`cp-status-message cp-status-${statusType}`}>
                      {statusMessage}
                    </p>
                  )}
                </form>
              )}

              {step === "otp" && (
                <form className="cp-form" onSubmit={handleVerifyAndSend}>
                  <div className="cp-otp-banner">
                    <ShieldCheck size={18} />
                    <span>
                      Enter the verification code we sent to{" "}
                      <strong>{formData.email}</strong>
                    </span>
                  </div>

                  <div className="cp-field">
                    <label htmlFor="otp" className="cp-label">
                      Verification Code
                    </label>
                    <input
                      id="otp"
                      name="otp"
                      type="text"
                      inputMode="numeric"
                      maxLength={6}
                      placeholder="Enter 6-digit code"
                      value={otpInput}
                      onChange={(e) =>
                        setOtpInput(e.target.value.replace(/\D/g, "").slice(0, 6))
                      }
                      className="cp-input cp-otp-input"
                      required
                    />
                  </div>

                  <button
                    type="submit"
                    className="cp-btn cp-btn-primary"
                    disabled={isSending}
                  >
                    {isSending ? "Verifying..." : "Confirm & Send"}
                  </button>

                  <button
                    type="button"
                    className="cp-btn cp-btn-outline"
                    onClick={handleCancelOtp}
                  >
                    Cancel
                  </button>

                  {statusMessage && (
                    <p className={`cp-status-message cp-status-${statusType}`}>
                      {statusMessage}
                    </p>
                  )}
                </form>
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}