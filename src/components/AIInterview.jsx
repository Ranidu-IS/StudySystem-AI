import React, {
  useEffect,
  useRef,
  useState,
} from "react";

import {
  GraduationCap,
  Trash2,
  Send,
  Sparkles,
  CheckCircle2,
  Trophy,
  Code2,
  Target,
  Gauge,
  Lightbulb,
  ChevronDown,
  ChevronUp,
  FileText,
  ListChecks,
  Layers3,
  Wrench,
  Flag,
  TriangleAlert,
  Rocket,
} from "lucide-react";

import "./AIInterview.css";


const API_URL =
  "http://127.0.0.1:8000";


const AIInterview = () => {

  const [messages, setMessages] =
    useState([]);

  const [input, setInput] =
    useState("");

  const [loading, setLoading] =
    useState(true);

  const [sending, setSending] =
    useState(false);

  const [
    interviewComplete,
    setInterviewComplete
  ] = useState(false);

  const [
    recommendations,
    setRecommendations
  ] = useState([]);

  const [
    loadingRecommendations,
    setLoadingRecommendations
  ] = useState(false);

  const [
    selectedRecommendationId,
    setSelectedRecommendationId
  ] = useState(null);

  const [
    projectDetails,
    setProjectDetails
  ] = useState({});

  const [
    loadingDetailsId,
    setLoadingDetailsId
  ] = useState(null);

  const [error, setError] =
    useState("");


  const messagesEndRef =
    useRef(null);

  const recommendationsRef =
    useRef(null);


  // =====================================================
  // SESSION
  // =====================================================

  const storedAcademicInfo =
    sessionStorage.getItem(
      "academicInfo"
    );


  let academicInfo = null;


  try {

    academicInfo =
      storedAcademicInfo
        ? JSON.parse(
            storedAcademicInfo
          )
        : null;

  } catch (err) {

    console.error(err);

  }


  const sessionId =
    academicInfo?.sessionId;


  // =====================================================
  // CHAT AUTO SCROLL
  // =====================================================

  useEffect(() => {

    messagesEndRef.current
      ?.scrollIntoView({
        behavior: "smooth",
      });

  }, [messages, sending]);


  // =====================================================
  // LOAD RECOMMENDATIONS
  // =====================================================

  const loadRecommendations =
    async () => {

      if (!sessionId) {
        return;
      }


      try {

        setLoadingRecommendations(true);

        setError("");


        const response =
          await fetch(
            `${API_URL}/api/interview/${sessionId}/recommendations`
          );


        if (!response.ok) {

          const errorData =
            await response.json();

          throw new Error(
            errorData.detail ||
            "Unable to generate recommendations"
          );

        }


        const data =
          await response.json();


        setRecommendations(
          data.recommendations || []
        );


        setTimeout(() => {

          recommendationsRef.current
            ?.scrollIntoView({
              behavior: "smooth",
              block: "start",
            });

        }, 300);


      } catch (err) {

        console.error(err);

        setError(
          err.message ||
          "Unable to generate recommendations."
        );

      } finally {

        setLoadingRecommendations(false);

      }

    };


  // =====================================================
  // INITIALIZE
  // =====================================================

  useEffect(() => {

    const initializeInterview =
      async () => {

        if (!sessionId) {

          setError(
            "Interview session was not found."
          );

          setLoading(false);

          return;
        }


        try {

          setLoading(true);

          setError("");


          const response =
            await fetch(
              `${API_URL}/api/interview/${sessionId}/initialize`,
              {
                method: "POST",
              }
            );


          if (!response.ok) {

            const errorData =
              await response.json();

            throw new Error(
              errorData.detail ||
              "Unable to initialize interview"
            );

          }


          const data =
            await response.json();


          setMessages(
            data.messages || []
          );


          const completed =
            Boolean(
              data.interview_complete
            );


          setInterviewComplete(
            completed
          );


          if (completed) {

            setTimeout(
              loadRecommendations,
              300
            );

          }


        } catch (err) {

          console.error(err);

          setError(
            err.message ||
            "Unable to start interview."
          );

        } finally {

          setLoading(false);

        }

      };


    initializeInterview();

    // eslint-disable-next-line
  }, [sessionId]);


  // =====================================================
  // SEND ANSWER
  // =====================================================

  const sendAnswer =
    async () => {

      const answer =
        input.trim();


      if (
        !answer ||
        sending ||
        interviewComplete
      ) {

        return;

      }


      try {

        setSending(true);

        setError("");


        setMessages(
          (previous) => [
            ...previous,
            {
              id: `temp-${Date.now()}`,
              sender: "user",
              message: answer,
            },
          ]
        );


        setInput("");


        const response =
          await fetch(
            `${API_URL}/api/interview/${sessionId}/answer`,
            {
              method: "POST",

              headers: {
                "Content-Type":
                  "application/json",
              },

              body: JSON.stringify({
                answer,
              }),
            }
          );


        if (!response.ok) {

          const errorData =
            await response.json();

          throw new Error(
            errorData.detail ||
            "Unable to send answer"
          );

        }


        const data =
          await response.json();


        setMessages(
          data.messages || []
        );


        const completed =
          Boolean(
            data.interview_complete
          );


        setInterviewComplete(
          completed
        );


        if (completed) {

          setTimeout(
            loadRecommendations,
            400
          );

        }


      } catch (err) {

        console.error(err);

        setError(
          err.message ||
          "Unable to send your answer."
        );

      } finally {

        setSending(false);

      }

    };


  // =====================================================
  // PROJECT DETAILS
  // =====================================================

  const toggleProjectDetails =
    async (recommendationId) => {

      if (
        selectedRecommendationId ===
        recommendationId
      ) {

        setSelectedRecommendationId(
          null
        );

        return;
      }


      setSelectedRecommendationId(
        recommendationId
      );


      if (
        projectDetails[
          recommendationId
        ]
      ) {

        return;
      }


      try {

        setLoadingDetailsId(
          recommendationId
        );

        setError("");


        const response =
          await fetch(
            `${API_URL}/api/recommendations/${recommendationId}/details`
          );


        if (!response.ok) {

          const errorData =
            await response.json();

          throw new Error(
            errorData.detail ||
            "Unable to generate project details"
          );

        }


        const data =
          await response.json();


        setProjectDetails(
          (previous) => ({
            ...previous,

            [recommendationId]:
              data.details,
          })
        );


      } catch (err) {

        console.error(err);

        setError(
          err.message ||
          "Unable to load project details."
        );

      } finally {

        setLoadingDetailsId(
          null
        );

      }

    };


  // =====================================================
  // KEYBOARD
  // =====================================================

  const handleKeyDown =
    (event) => {

      if (
        event.key === "Enter" &&
        !event.shiftKey
      ) {

        event.preventDefault();

        sendAnswer();

      }

    };


  // =====================================================
  // RESET
  // =====================================================

  const clearChat =
    async () => {

      const confirmed =
        window.confirm(
          "Restart this interview? Current answers and recommendations will be deleted."
        );


      if (!confirmed) {
        return;
      }


      try {

        setLoading(true);

        setRecommendations([]);

        setProjectDetails({});

        setSelectedRecommendationId(
          null
        );


        const response =
          await fetch(
            `${API_URL}/api/interview/${sessionId}/reset`,
            {
              method: "DELETE",
            }
          );


        if (!response.ok) {

          throw new Error(
            "Unable to reset interview"
          );

        }


        const startResponse =
          await fetch(
            `${API_URL}/api/interview/${sessionId}/initialize`,
            {
              method: "POST",
            }
          );


        const data =
          await startResponse.json();


        setMessages(
          data.messages || []
        );

        setInterviewComplete(false);

        setInput("");


      } catch (err) {

        setError(
          err.message
        );

      } finally {

        setLoading(false);

      }

    };


  // =====================================================
  // LIST COMPONENT
  // =====================================================

  const DetailList = ({
    items,
  }) => {

    if (!items?.length) {
      return null;
    }


    return (

      <ul className="detail-list">

        {items.map(
          (item, index) => (

            <li key={index}>
              {item}
            </li>

          )
        )}

      </ul>

    );

  };


  // =====================================================
  // UI
  // =====================================================

  return (

    <div className="interview-page">


      <header className="interview-header">

        <div className="brand">

          <GraduationCap size={25} />

          <span className="brand-name">
            StudySystem
          </span>

          <span className="brand-ai">
            AI
          </span>

        </div>

        <button
          className="clear-btn"
          onClick={clearChat}
          disabled={loading}
        >

          <Trash2 size={17} />

          Clear Chat

        </button>

      </header>


      <main className="interview-container">

        <div className="chat-body">


          {loading ? (

            <div className="empty-chat">

              <div className="loading-orb">
                <Sparkles size={24} />
              </div>

              <h2>
                Preparing your interview...
              </h2>

              <p>
                StudySystem AI is getting the next question ready.
              </p>

            </div>

          ) : (

            <div className="messages-list">


              {messages.map(
                (message) => {

                  const isUser =
                    message.sender ===
                    "user";


                  return (

                    <div
                      key={message.id}
                      className={
                        isUser
                          ? "chat-message-row chat-message-row-user"
                          : "chat-message-row chat-message-row-ai"
                      }
                    >

                      <div
                        className={
                          isUser
                            ? "chat-bubble chat-bubble-user"
                            : "chat-bubble chat-bubble-ai"
                        }
                      >

                        {message.message}

                      </div>

                    </div>

                  );

                }
              )}


              {sending && (

                <div className="chat-message-row chat-message-row-ai">

                  <div className="chat-bubble chat-bubble-ai thinking-bubble">
                    <span className="thinking-dot"></span>
                    <span className="thinking-dot"></span>
                    <span className="thinking-dot"></span>
                    <span className="thinking-label">AI is thinking</span>
                  </div>

                </div>

              )}


              {interviewComplete && (

                <div className="interview-complete-card">

                  <CheckCircle2 size={24} />

                  <div>

                    <strong>
                      Interview Complete
                    </strong>

                    <p>
                      Your personalized project
                      recommendations are ready.
                    </p>

                  </div>

                </div>

              )}


              <div ref={messagesEndRef} />


              {interviewComplete && (

                <section
                  ref={recommendationsRef}
                  className="recommendations-section"
                >


                  <div className="recommendations-heading">

                    <div className="recommendations-heading-icon">
                      <Trophy size={23} />
                    </div>

                    <div>

                      <span className="recommendations-label">
                        PERSONALIZED RESULTS
                      </span>

                      <h2>
                        Your Top 5 Final Year Project Ideas
                      </h2>

                      <p>
                        Generated from your skills,
                        interests, experience and goals.
                      </p>

                    </div>

                  </div>


                  {loadingRecommendations && (

                    <div className="recommendations-loading">

                      <Sparkles size={25} />

                      <div>

                        <strong>
                          Generating personalized recommendations...
                        </strong>

                        <p>
                          AI is analyzing your profile.
                        </p>

                      </div>

                    </div>

                  )}


                  <div className="recommendation-list">


                    {recommendations.map(
                      (item) => {

                        const details =
                          projectDetails[
                            item.id
                          ];

                        const isOpen =
                          selectedRecommendationId ===
                          item.id;


                        return (

                          <article
                            key={item.id}
                            className="recommendation-card"
                          >


                            <div className="recommendation-top">

                              <div className="recommendation-rank">
                                #{item.rank_no}
                              </div>


                              <div className="recommendation-title-area">

                                <div className="recommendation-tags">

                                  <span className="domain-tag">
                                    {item.domain}
                                  </span>

                                  <span className="difficulty-tag">
                                    {item.difficulty}
                                  </span>

                                </div>

                                <h3>
                                  {item.project_title}
                                </h3>

                              </div>


                              <div className="overall-match">

                                <strong>
                                  {Math.round(
                                    Number(
                                      item.score
                                    )
                                  )}%
                                </strong>

                                <span>
                                  Overall Match
                                </span>

                              </div>

                            </div>


                            <p className="recommendation-description">
                              {item.description}
                            </p>


                            <div className="why-match">

                              <Target size={18} />

                              <div>

                                <strong>
                                  Why this matches you
                                </strong>

                                <p>
                                  {item.reason}
                                </p>

                              </div>

                            </div>


                            <div className="recommendation-details">

                              <div className="recommendation-detail-box">

                                <Code2 size={18} />

                                <div>

                                  <strong>
                                    Technologies
                                  </strong>

                                  <p>
                                    {item.required_technologies}
                                  </p>

                                </div>

                              </div>


                              <div className="recommendation-detail-box">

                                <Lightbulb size={18} />

                                <div>

                                  <strong>
                                    Skills to Learn
                                  </strong>

                                  <p>
                                    {item.skills_to_learn}
                                  </p>

                                </div>

                              </div>

                            </div>


                            <div className="score-grid">

                              <div className="score-item">

                                <span>
                                  Skill Match
                                </span>

                                <strong>
                                  {Math.round(
                                    Number(
                                      item.skill_match_score
                                    )
                                  )}%
                                </strong>

                              </div>


                              <div className="score-item">

                                <span>
                                  Interest Match
                                </span>

                                <strong>
                                  {Math.round(
                                    Number(
                                      item.interest_match_score
                                    )
                                  )}%
                                </strong>

                              </div>


                              <div className="score-item">

                                <span>
                                  Feasibility
                                </span>

                                <strong>
                                  {Math.round(
                                    Number(
                                      item.feasibility_score
                                    )
                                  )}%
                                </strong>

                              </div>


                              <div className="score-item">

                                <Gauge size={16} />

                                <span>
                                  Difficulty
                                </span>

                                <strong>
                                  {item.difficulty}
                                </strong>

                              </div>

                            </div>


                            <button
                              className="view-details-btn"

                              onClick={() =>
                                toggleProjectDetails(
                                  item.id
                                )
                              }
                            >

                              {loadingDetailsId ===
                              item.id ? (

                                <>
                                  <Sparkles size={17} />
                                  Generating Project Details...
                                </>

                              ) : isOpen ? (

                                <>
                                  <ChevronUp size={17} />
                                  Hide Project Details
                                </>

                              ) : (

                                <>
                                  <FileText size={17} />
                                  View Full Project Details
                                  <ChevronDown size={17} />
                                </>

                              )}

                            </button>


                            {isOpen && (

                              <div className="full-project-details">


                                {loadingDetailsId ===
                                item.id ? (

                                  <div className="details-loading">

                                    <Sparkles size={24} />

                                    <div>

                                      <strong>
                                        Building your detailed project plan...
                                      </strong>

                                      <p>
                                        This may take a few seconds.
                                      </p>

                                    </div>

                                  </div>

                                ) : details ? (

                                  <>


                                    <div className="project-detail-section">

                                      <div className="project-detail-title">
                                        <FileText size={19} />
                                        Problem Statement
                                      </div>

                                      <p>
                                        {details.problem_statement}
                                      </p>

                                    </div>


                                    <div className="project-detail-section">

                                      <div className="project-detail-title">
                                        <ListChecks size={19} />
                                        Project Objectives
                                      </div>

                                      <DetailList
                                        items={
                                          details.objectives
                                        }
                                      />

                                    </div>


                                    <div className="project-detail-section">

                                      <div className="project-detail-title">
                                        <Sparkles size={19} />
                                        Main Features
                                      </div>

                                      <DetailList
                                        items={
                                          details.main_features
                                        }
                                      />

                                    </div>


                                    <div className="project-detail-section">

                                      <div className="project-detail-title">
                                        <Layers3 size={19} />
                                        System Modules
                                      </div>

                                      <DetailList
                                        items={
                                          details.system_modules
                                        }
                                      />

                                    </div>


                                    <div className="project-detail-section">

                                      <div className="project-detail-title">
                                        <Wrench size={19} />
                                        Technologies
                                      </div>

                                      <DetailList
                                        items={
                                          details.technologies
                                        }
                                      />

                                    </div>


                                    <div className="project-detail-section">

                                      <div className="project-detail-title">
                                        <Target size={19} />
                                        Proposed Methodology
                                      </div>

                                      <p>
                                        {details.methodology}
                                      </p>

                                    </div>


                                    <div className="project-detail-section">

                                      <div className="project-detail-title">
                                        <Flag size={19} />
                                        Expected Outcome
                                      </div>

                                      <p>
                                        {details.expected_outcome}
                                      </p>

                                    </div>


                                    <div className="project-detail-section">

                                      <div className="project-detail-title">
                                        <TriangleAlert size={19} />
                                        Possible Challenges
                                      </div>

                                      <DetailList
                                        items={
                                          details.possible_challenges
                                        }
                                      />

                                    </div>


                                    <div className="project-detail-section">

                                      <div className="project-detail-title">
                                        <Rocket size={19} />
                                        Future Improvements
                                      </div>

                                      <DetailList
                                        items={
                                          details.future_improvements
                                        }
                                      />

                                    </div>


                                  </>

                                ) : null}


                              </div>

                            )}


                          </article>

                        );

                      }
                    )}


                  </div>


                </section>

              )}


            </div>

          )}


        </div>


        {error && (

          <div className="interview-error">
            {error}
          </div>

        )}


        <div className="message-section">

          <div className="message-box">

            <textarea
              placeholder={
                interviewComplete
                  ? "Interview completed"
                  : sending
                  ? "AI is preparing the next question..."
                  : "Type your answer here..."
              }

              value={input}

              onChange={(event) =>
                setInput(
                  event.target.value
                )
              }

              onKeyDown={
                handleKeyDown
              }

              disabled={
                loading ||
                sending ||
                interviewComplete
              }
            />

            <button
              className="send-btn"

              onClick={sendAnswer}

              disabled={
                loading ||
                sending ||
                interviewComplete ||
                !input.trim()
              }
            >

              <Send size={20} />

            </button>

          </div>

          <p className="ai-disclaimer">
            Recommendations are AI-generated
            suggestions based on your interview profile.
          </p>

        </div>


      </main>

    </div>

  );

};


export default AIInterview;