import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import {
  GraduationCap,
  Building2,
  BookOpen,
  ArrowRight,
  ShieldCheck,
} from "lucide-react";

import "./AcademicInfoPage.css";


const API_URL = "http://127.0.0.1:8000";


const STEPS = [
  {
    number: 1,
    title: "Personal Information",
    description: "Tell us about your academic details",
  },
  {
    number: 2,
    title: "AI Interview",
    description: "Answer a few smart questions",
  },
  {
    number: 3,
    title: "Recommendations",
    description: "Get your perfect project ideas",
  },
];


export default function AcademicInfoPage() {

  const navigate = useNavigate();


  // -------------------------------------------------------
  // State
  // -------------------------------------------------------

  const [universities, setUniversities] = useState([]);

  const [degrees, setDegrees] = useState([]);


  const [formData, setFormData] = useState({
    universityId: "",
    degreeId: "",
  });


  const [loadingUniversities, setLoadingUniversities] =
    useState(true);

  const [loadingDegrees, setLoadingDegrees] =
    useState(false);

  const [submitting, setSubmitting] =
    useState(false);

  const [error, setError] =
    useState("");


  // -------------------------------------------------------
  // Load Universities
  // -------------------------------------------------------

  useEffect(() => {

    const loadUniversities = async () => {

      try {

        setLoadingUniversities(true);

        setError("");


        const response = await fetch(
          `${API_URL}/api/universities`
        );


        if (!response.ok) {

          throw new Error(
            "Failed to load universities"
          );

        }


        const data = await response.json();


        setUniversities(data);

      } catch (err) {

        console.error(
          "University loading error:",
          err
        );


        setError(
          "Unable to load universities. Please make sure the backend is running."
        );

      } finally {

        setLoadingUniversities(false);

      }

    };


    loadUniversities();

  }, []);


  // -------------------------------------------------------
  // University Change
  // -------------------------------------------------------

  const handleUniversityChange = async (e) => {

    const universityId = e.target.value;


    setFormData({
      universityId: universityId,
      degreeId: "",
    });


    setDegrees([]);

    setError("");


    if (!universityId) {
      return;
    }


    try {

      setLoadingDegrees(true);


      const response = await fetch(
        `${API_URL}/api/universities/${universityId}/degrees`
      );


      if (!response.ok) {

        throw new Error(
          "Failed to load degrees"
        );

      }


      const data = await response.json();


      setDegrees(data);

    } catch (err) {

      console.error(
        "Degree loading error:",
        err
      );


      setError(
        "Unable to load degree programmes."
      );

    } finally {

      setLoadingDegrees(false);

    }

  };


  // -------------------------------------------------------
  // Degree Change
  // -------------------------------------------------------

  const handleDegreeChange = (e) => {

    setFormData((previousData) => ({
      ...previousData,
      degreeId: e.target.value,
    }));

  };


  // -------------------------------------------------------
  // Start Interview
  // -------------------------------------------------------

  const handleSubmit = async (e) => {

    e.preventDefault();


    if (
      !formData.universityId ||
      !formData.degreeId
    ) {

      setError(
        "Please select both your university and degree."
      );

      return;

    }


    try {

      setSubmitting(true);

      setError("");


      // ---------------------------------------------------
      // Create User + Interview Session in Database
      // ---------------------------------------------------

      const response = await fetch(
        `${API_URL}/api/interview/start`,
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify({
            university_id:
              Number(formData.universityId),

            degree_id:
              Number(formData.degreeId),
          }),
        }
      );


      if (!response.ok) {

        const errorData =
          await response.json();

        throw new Error(
          errorData.detail ||
          "Unable to start interview"
        );

      }


      const data =
        await response.json();


      // ---------------------------------------------------
      // Context needed by AI Interview
      // ---------------------------------------------------

      const interviewContext = {

        userId:
          data.user_id,

        sessionId:
          data.session_id,


        universityId:
          data.university.id,

        universityName:
          data.university.name,


        degreeId:
          data.degree.id,

        degreeName:
          data.degree.name,

      };


      // ---------------------------------------------------
      // Save temporarily in browser session
      // ---------------------------------------------------

      sessionStorage.setItem(
        "academicInfo",
        JSON.stringify(interviewContext)
      );


      console.log(
        "Interview started:",
        interviewContext
      );


      // ---------------------------------------------------
      // Navigate to AI Interview Page
      // ---------------------------------------------------

      navigate(
        "/interview",
        {
          state: interviewContext,
        }
      );


    } catch (err) {

      console.error(
        "Interview start error:",
        err
      );


      setError(
        err.message ||
        "Unable to start the interview. Please try again."
      );


    } finally {

      setSubmitting(false);

    }

  };


  // -------------------------------------------------------
  // UI
  // -------------------------------------------------------

  return (

    <div className="aip">


      {/* ================= HEADER ================= */}

      <header className="aip-header">

        <div className="aip-logo">

          <GraduationCap
            size={22}
            className="aip-logo-icon"
          />

          <span>

            StudySystem{" "}

            <span className="aip-logo-accent">
              AI
            </span>

          </span>

        </div>

      </header>


      {/* ================= MAIN ================= */}

      <main className="aip-main">


        {/* ================= LEFT SIDEBAR ================= */}

        <aside className="aip-sidebar">


          <h2 className="aip-sidebar-title">

            AI Project Interview

          </h2>


          <p className="aip-sidebar-subtitle">

            Help us understand you better

          </p>


          <ul className="aip-steps">


            {STEPS.map((step) => (

              <li
                key={step.number}

                className={
                  "aip-step" +
                  (
                    step.number === 1
                      ? " aip-step-active"
                      : ""
                  )
                }
              >


                <span className="aip-step-number">

                  {step.number}

                </span>


                <div>

                  <div className="aip-step-title">

                    {step.title}

                  </div>


                  <div className="aip-step-desc">

                    {step.description}

                  </div>

                </div>


              </li>

            ))}


          </ul>


          <div className="aip-info-box">


            <div className="aip-info-title">

              <ShieldCheck size={15} />

              Why we ask these?

            </div>


            <p className="aip-info-text">

              This helps our AI understand your
              academic background and generate
              project recommendations based on
              your interests, practical skills,
              technical strengths, and career goals.

            </p>


          </div>


        </aside>


        {/* ================= RIGHT CONTENT ================= */}

        <section className="aip-content">


          <div className="aip-content-inner">


            <div className="aip-form-col">


              <h1 className="aip-title">

                Tell us about yourself

              </h1>


              <p className="aip-subtitle">

                Please provide your academic
                information to get started.

              </p>


              <form
                className="aip-form"
                onSubmit={handleSubmit}
              >


                {/* ================= UNIVERSITY ================= */}

                <div className="aip-field">


                  <label
                    htmlFor="university"
                    className="aip-label"
                  >

                    University

                  </label>


                  <div className="aip-input-wrap">


                    <Building2
                      size={20}
                      className="aip-input-icon"
                    />


                    <select

                      id="university"

                      name="university"

                      value={
                        formData.universityId
                      }

                      onChange={
                        handleUniversityChange
                      }

                      className="aip-input"

                      required

                      disabled={
                        loadingUniversities ||
                        submitting
                      }

                    >


                      <option value="">

                        {
                          loadingUniversities
                            ? "Loading universities..."
                            : "Select your university"
                        }

                      </option>


                      {universities.map(
                        (university) => (

                          <option

                            key={
                              university.id
                            }

                            value={
                              university.id
                            }

                          >

                            {
                              university.name
                            }

                          </option>

                        )
                      )}


                    </select>


                  </div>


                </div>


                {/* ================= DEGREE ================= */}

                <div className="aip-field">


                  <label
                    htmlFor="degree"
                    className="aip-label"
                  >

                    Degree / Program

                  </label>


                  <div className="aip-input-wrap">


                    <BookOpen
                      size={20}
                      className="aip-input-icon"
                    />


                    <select

                      id="degree"

                      name="degree"

                      value={
                        formData.degreeId
                      }

                      onChange={
                        handleDegreeChange
                      }

                      className="aip-input"

                      required

                      disabled={
                        !formData.universityId ||
                        loadingDegrees ||
                        submitting
                      }

                    >


                      <option value="">

                        {
                          !formData.universityId

                            ? "Select university first"

                            : loadingDegrees

                            ? "Loading degree programmes..."

                            : "Select your degree programme"
                        }

                      </option>


                      {degrees.map(
                        (degree) => (

                          <option

                            key={
                              degree.id
                            }

                            value={
                              degree.id
                            }

                          >

                            {
                              degree.name
                            }

                          </option>

                        )
                      )}


                    </select>


                  </div>


                </div>


                {/* ================= ERROR ================= */}

                {error && (

                  <p
                    style={{
                      color: "#dc2626",
                      fontSize: "14px",
                      marginTop: "-5px",
                      marginBottom: "5px",
                    }}
                  >

                    {error}

                  </p>

                )}


                {/* ================= SUBMIT ================= */}

                <button

                  type="submit"

                  className="aip-btn aip-btn-primary"

                  disabled={
                    !formData.universityId ||
                    !formData.degreeId ||
                    submitting
                  }

                >


                  {
                    submitting
                      ? "Starting Interview..."
                      : "Submit & Continue"
                  }


                  {!submitting && (

                    <ArrowRight size={16} />

                  )}


                </button>


              </form>


            </div>


            {/* ================= ILLUSTRATION ================= */}

            <div className="aip-illustration-col">


              <img

                src="/assets/grad-cap-illustration.png"

                alt="Graduation cap and books illustration"

                className="aip-illustration-img"

              />


            </div>


          </div>


        </section>


      </main>


    </div>

  );

}