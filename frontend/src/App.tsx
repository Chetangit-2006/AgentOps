
import { useEffect, useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

type Metrics = {
  total_evaluations: number;
  passed: number;
  failed: number;
  success_rate_percent: number;
};

type MethodMetric = {
  total: number;
  passed: number;
  failed: number;
  success_rate_percent: number;
};

type MethodAnalytics = {
  exact: MethodMetric;
  semantic: MethodMetric;
  ai_judge: MethodMetric;
};

type Evaluation = {
  id: number;
  expected: string;
  actual: string;
  passed: boolean | number;
  score: number;
  evaluation_method?: string;
  created_at: string;
};

type Health = {
  status: string;
  timestamp: string;
};

type EvaluationResult = Evaluation;

type Tab = "overview" | "evaluations" | "monitoring";

function App() {
  const [activeTab, setActiveTab] = useState<Tab>("overview");

  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [methodAnalytics, setMethodAnalytics] =
    useState<MethodAnalytics | null>(null);

  const [evaluations, setEvaluations] = useState<Evaluation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [health, setHealth] = useState<Health | null>(null);

  // Evaluation form state
  const [expected, setExpected] = useState("");
  const [actual, setActual] = useState("");

  const [evaluationMethod, setEvaluationMethod] =
    useState<"exact" | "semantic" | "ai_judge">("semantic");

  const [threshold, setThreshold] = useState(0.8);

  const [evaluationResult, setEvaluationResult] =
    useState<EvaluationResult | null>(null);

  const [submitting, setSubmitting] = useState(false);
  const [evaluationError, setEvaluationError] = useState("");

  // Load dashboard information
  async function loadDashboard() {
    try {
      setError("");

      const [
        metricsResponse,
        evaluationsResponse,
        healthResponse,
        analyticsResponse,
      ] = await Promise.all([
        fetch(`${API_URL}/metrics`),
        fetch(`${API_URL}/evaluations?limit=10`),
        fetch(`${API_URL}/health`),
        fetch(`${API_URL}/analytics/methods`),
      ]);

      if (
        !metricsResponse.ok ||
        !evaluationsResponse.ok ||
        !healthResponse.ok ||
        !analyticsResponse.ok
      ) {
        throw new Error("The backend returned an error.");
      }

      const metricsData: Metrics = await metricsResponse.json();

      const evaluationsData: {
        evaluations: Evaluation[];
      } = await evaluationsResponse.json();

      const healthData: Health = await healthResponse.json();

      const analyticsData: MethodAnalytics =
        await analyticsResponse.json();

      setMetrics(metricsData);
      setEvaluations(evaluationsData.evaluations);
      setHealth(healthData);
      setMethodAnalytics(analyticsData);
    } catch {
      setError(
        "Unable to connect to AgentOps API. Make sure the backend is running."
      );
    } finally {
      setLoading(false);
    }
  }

  // Submit a new evaluation
  async function runEvaluation() {
    if (!expected.trim() || !actual.trim()) {
      setEvaluationError(
        "Please enter both expected and actual answers."
      );
      return;
    }

    try {
      setSubmitting(true);
      setEvaluationError("");
      setEvaluationResult(null);

      const response = await fetch(`${API_URL}/evaluate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          expected,
          actual,
          evaluation_method: evaluationMethod,
          threshold,
        }),
      });

      const responseData = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof responseData.detail === "string"
            ? responseData.detail
            : "Evaluation failed. Please try again."
        );
      }

      setEvaluationResult(responseData as EvaluationResult);

      // Refresh dashboard after successful evaluation
      await loadDashboard();
    } catch (error) {
      setEvaluationError(
        error instanceof Error
          ? error.message
          : "Something went wrong."
      );
    } finally {
      setSubmitting(false);
    }
  }

  // Automatic dashboard refresh
  useEffect(() => {
    const initialLoad = window.setTimeout(() => {
      void loadDashboard();
    }, 0);

    const interval = window.setInterval(() => {
      void loadDashboard();
    }, 10000);

    return () => {
      window.clearTimeout(initialLoad);
      window.clearInterval(interval);
    };
  }, []);

  const methodCards = [
    {
      key: "exact",
      title: "Exact Match",
      description: "Strict answer comparison",
      icon: "≡",
      tone: "exact-tone",
    },
    {
      key: "semantic",
      title: "Semantic",
      description: "Meaning-based comparison",
      icon: "◎",
      tone: "semantic-tone",
    },
    {
      key: "ai_judge",
      title: "AI Judge",
      description: "AI-powered evaluation",
      icon: "✦",
      tone: "judge-tone",
    },
  ] as const;

  const pageContent = {
    overview: {
      eyebrow: "OBSERVABILITY / OVERVIEW",
      title: "Agent Dashboard",
      subtitle: "Monitor evaluation quality and agent reliability.",
    },
    evaluations: {
      eyebrow: "WORKSPACE / EVALUATIONS",
      title: "Agent Evaluations",
      subtitle: "Test agent responses and review evaluation results.",
    },
    monitoring: {
      eyebrow: "OBSERVABILITY / MONITORING",
      title: "System Monitoring",
      subtitle: "Monitor backend health and evaluation performance.",
    },
  };

  return (
    <div className="app-shell">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">A</div>

          <div>
            <h2>AgentOps</h2>
            <span>RELIABILITY PLATFORM</span>
          </div>
        </div>

        <p className="nav-label">WORKSPACE</p>

        <div
          className={`nav-item ${
            activeTab === "overview" ? "active" : ""
          }`}
          role="button"
          tabIndex={0}
          onClick={() => setActiveTab("overview")}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              setActiveTab("overview");
            }
          }}
        >
          <span>◫</span> Overview
        </div>

        <div
          className={`nav-item ${
            activeTab === "evaluations" ? "active" : ""
          }`}
          role="button"
          tabIndex={0}
          onClick={() => setActiveTab("evaluations")}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              setActiveTab("evaluations");
            }
          }}
        >
          <span>◎</span> Evaluations
        </div>

        <div
          className={`nav-item ${
            activeTab === "monitoring" ? "active" : ""
          }`}
          role="button"
          tabIndex={0}
          onClick={() => setActiveTab("monitoring")}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              setActiveTab("monitoring");
            }
          }}
        >
          <span>⌁</span> Monitoring
        </div>

        <div className="sidebar-bottom">
          <span className="status-dot" />
          API dashboard
          <span className="online-label">LOCAL</span>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {/* Dynamic Header */}
        <header className="topbar">
          <div>
            <p className="eyebrow">
              {pageContent[activeTab].eyebrow}
            </p>

            <h1>{pageContent[activeTab].title}</h1>

            <p className="subtitle">
              {pageContent[activeTab].subtitle}
            </p>
          </div>

          <button
            className="refresh-button"
            onClick={() => {
              setLoading(true);
              void loadDashboard();
            }}
          >
            ↻ Refresh
          </button>
        </header>

        {/* API Error */}
        {error && (
          <div className="error-banner" role="alert">
            {error}
          </div>
        )}

        {/* Loading */}
        {loading && !metrics ? (
          <div className="loading-panel">
            Loading AgentOps metrics...
          </div>
        ) : metrics ? (
          <>
            {/* OVERVIEW PAGE */}
            {activeTab === "overview" && (
              <>
                {/* Overall Metric Cards */}
                <section className="metric-grid">
                  <MetricCard
                    label="Total evaluations"
                    value={metrics.total_evaluations}
                    detail="Recorded evaluation runs"
                    icon="◷"
                  />

                  <MetricCard
                    label="Passed"
                    value={metrics.passed}
                    detail="Successful evaluations"
                    icon="✓"
                    tone="green"
                  />

                  <MetricCard
                    label="Failed"
                    value={metrics.failed}
                    detail="Evaluations needing review"
                    icon="!"
                    tone="red"
                  />

                  <MetricCard
                    label="Success rate"
                    value={`${metrics.success_rate_percent}%`}
                    detail="Overall pass percentage"
                    icon="↗"
                    tone="purple"
                  />
                </section>

                {/* Evaluation Quality */}
                <section className="content-grid">
                  <div className="panel quality-panel">
                    <div className="panel-heading">
                      <div>
                        <h2>Evaluation quality</h2>
                        <p>
                          Pass rate across recorded evaluations
                        </p>
                      </div>

                      <span className="live-badge">
                        <span className="status-dot" />
                        LIVE DATA
                      </span>
                    </div>

                    <div className="quality-number">
                      {metrics.success_rate_percent}
                      <span>%</span>
                    </div>

                    <div
                      className="progress-track"
                      role="progressbar"
                      aria-label="Evaluation success rate"
                      aria-valuenow={metrics.success_rate_percent}
                      aria-valuemin={0}
                      aria-valuemax={100}
                    >
                      <div
                        className="progress-fill"
                        style={{
                          width: `${Math.min(
                            100,
                            Math.max(
                              0,
                              metrics.success_rate_percent
                            )
                          )}%`,
                        }}
                      />
                    </div>

                    <div className="quality-footer">
                      <span>Passed: {metrics.passed}</span>
                      <span>Failed: {metrics.failed}</span>
                    </div>
                  </div>
                </section>
              </>
            )}

            {/* EVALUATIONS PAGE */}
            {activeTab === "evaluations" && (
              <>
                {/* New Evaluation Form */}
                <section className="panel evaluation-form-panel">
                  <div className="panel-heading">
                    <div>
                      <h2>Run New Evaluation</h2>
                      <p>
                        Compare an expected answer with an agent response.
                      </p>
                    </div>

                    <span className="live-badge">
                      MANUAL TEST
                    </span>
                  </div>

                  <div className="evaluation-form">
                    <div className="form-field">
                      <label htmlFor="expected">
                        Expected Answer
                      </label>

                      <textarea
                        id="expected"
                        value={expected}
                        onChange={(e) =>
                          setExpected(e.target.value)
                        }
                        placeholder="Enter the expected answer..."
                        rows={4}
                      />
                    </div>

                    <div className="form-field">
                      <label htmlFor="actual">
                        Actual Agent Answer
                      </label>

                      <textarea
                        id="actual"
                        value={actual}
                        onChange={(e) =>
                          setActual(e.target.value)
                        }
                        placeholder="Enter the agent's actual answer..."
                        rows={4}
                      />
                    </div>

                    {/* Evaluation Method Selector */}
                    <div className="form-field">
                      <label htmlFor="evaluationMethod">
                        Evaluation Method
                      </label>

                      <select
                        id="evaluationMethod"
                        value={evaluationMethod}
                        onChange={(e) =>
                          setEvaluationMethod(
                            e.target.value as
                              | "exact"
                              | "semantic"
                              | "ai_judge"
                          )
                        }
                      >
                        <option value="exact">
                          Exact Match
                        </option>

                        <option value="semantic">
                          Semantic Evaluation
                        </option>

                        <option value="ai_judge">
                          AI Judge (Gemini)
                        </option>
                      </select>
                    </div>

                    {/* Semantic Similarity Threshold */}
                    {evaluationMethod === "semantic" && (
                      <div className="form-field">
                        <label htmlFor="threshold">
                          Similarity Threshold:{" "}
                          {(threshold * 100).toFixed(0)}%
                        </label>

                        <input
                          id="threshold"
                          type="range"
                          min="0.5"
                          max="1"
                          step="0.05"
                          value={threshold}
                          onChange={(e) =>
                            setThreshold(Number(e.target.value))
                          }
                        />
                      </div>
                    )}

                    <button
                      className="run-evaluation-button"
                      onClick={() => void runEvaluation()}
                      disabled={submitting}
                    >
                      {submitting
                        ? "Evaluating..."
                        : "▶ Run Evaluation"}
                    </button>

                    {/* Evaluation Error */}
                    {evaluationError && (
                      <div
                        className="evaluation-error"
                        role="alert"
                      >
                        {evaluationError}
                      </div>
                    )}

                    {/* Evaluation Result */}
                    {evaluationResult && (
                      <div
                        className="evaluation-success"
                        role="status"
                      >
                        <strong>Evaluation Completed</strong>

                        <p>
                          Evaluation ID: #{evaluationResult.id}
                        </p>

                        <p>
                          Result:{" "}
                          <strong>
                            {evaluationResult.passed === true ||
                            evaluationResult.passed === 1
                              ? "✓ Passed"
                              : "✕ Failed"}
                          </strong>
                        </p>

                        <p>
                          Score: {evaluationResult.score}
                        </p>
                      </div>
                    )}
                  </div>
                </section>

                {/* Recent Evaluations */}
                <section className="panel table-panel">
                  <div className="panel-heading">
                    <div>
                      <h2>Recent evaluations</h2>
                      <p>
                        The latest 10 recorded evaluation results
                      </p>
                    </div>

                    <span className="record-count">
                      {evaluations.length} records
                    </span>
                  </div>

                  <div className="table-scroll">
                    <table>
                      <thead>
                        <tr>
                          <th>ID</th>
                          <th>Expected answer</th>
                          <th>Actual answer</th>
                          <th>Method</th>
                          <th>Result</th>
                          <th>Score</th>
                          <th>Created at</th>
                        </tr>
                      </thead>

                      <tbody>
                        {evaluations.map((evaluation) => {
                          const passed =
                            evaluation.passed === true ||
                            evaluation.passed === 1;

                          return (
                            <tr key={evaluation.id}>
                              <td className="id-cell">
                                #{evaluation.id}
                              </td>

                              <td>{evaluation.expected}</td>

                              <td>{evaluation.actual}</td>

                              <td>
                                {evaluation.evaluation_method
                                  ?.replace("_", " ")
                                  .toUpperCase() ?? "—"}
                              </td>

                              <td>
                                <span
                                  className={`result-badge ${
                                    passed ? "passed" : "failed"
                                  }`}
                                >
                                  {passed
                                    ? "✓ Passed"
                                    : "✕ Failed"}
                                </span>
                              </td>

                              <td>{evaluation.score}</td>

                              <td className="date-cell">
                                {evaluation.created_at
                                  ? new Date(
                                      evaluation.created_at.replace(
                                        " ",
                                        "T"
                                      ) +
                                        (evaluation.created_at.endsWith(
                                          "Z"
                                        )
                                          ? ""
                                          : "Z")
                                    ).toLocaleString()
                                  : "—"}
                              </td>
                            </tr>
                          );
                        })}

                        {evaluations.length === 0 && (
                          <tr>
                            <td
                              colSpan={7}
                              className="empty-state"
                            >
                              No evaluations yet. Run your first
                              evaluation above.
                            </td>
                          </tr>
                        )}
                      </tbody>
                    </table>
                  </div>
                </section>
              </>
            )}

            {/* MONITORING PAGE */}
            {activeTab === "monitoring" && (
              <>
                {/* System Status */}
                <section className="content-grid">
                  <div className="panel system-panel">
                    <div className="panel-heading">
                      <div>
                        <h2>System status</h2>
                        <p>
                          Dashboard connection overview
                        </p>
                      </div>

                      <span className="system-icon">⌘</span>
                    </div>

                    <div className="system-row">
                      <span>FastAPI backend</span>

                      <span
                        className={
                          health?.status === "healthy"
                            ? "healthy"
                            : "neutral"
                        }
                      >
                        ●{" "}
                        {health?.status === "healthy"
                          ? "Healthy"
                          : "Unavailable"}
                      </span>
                    </div>

                    <div className="system-row">
                      <span>Health check</span>

                      <span className="neutral">
                        {health?.timestamp
                          ? new Date(
                              health.timestamp
                            ).toLocaleTimeString()
                          : "Waiting..."}
                      </span>
                    </div>

                    <div className="system-row">
                      <span>Auto-refresh</span>

                      <span className="neutral">
                        10 seconds
                      </span>
                    </div>
                  </div>

                  <div className="panel quality-panel">
                    <div className="panel-heading">
                      <div>
                        <h2>Overall reliability</h2>
                        <p>
                          Agent evaluation success rate
                        </p>
                      </div>

                      <span className="live-badge">
                        LIVE DATA
                      </span>
                    </div>

                    <div className="quality-number">
                      {metrics.success_rate_percent}
                      <span>%</span>
                    </div>

                    <div
                      className="progress-track"
                      role="progressbar"
                      aria-label="Overall reliability"
                      aria-valuenow={metrics.success_rate_percent}
                      aria-valuemin={0}
                      aria-valuemax={100}
                    >
                      <div
                        className="progress-fill"
                        style={{
                          width: `${Math.min(
                            100,
                            Math.max(
                              0,
                              metrics.success_rate_percent
                            )
                          )}%`,
                        }}
                      />
                    </div>

                    <div className="quality-footer">
                      <span>Passed: {metrics.passed}</span>
                      <span>Failed: {metrics.failed}</span>
                    </div>
                  </div>
                </section>

                {/* Overall Monitoring Metrics */}
                <section className="metric-grid">
                  <MetricCard
                    label="Total evaluations"
                    value={metrics.total_evaluations}
                    detail="Total recorded runs"
                    icon="◷"
                  />

                  <MetricCard
                    label="Passed"
                    value={metrics.passed}
                    detail="Successful runs"
                    icon="✓"
                    tone="green"
                  />

                  <MetricCard
                    label="Failed"
                    value={metrics.failed}
                    detail="Failed runs"
                    icon="!"
                    tone="red"
                  />

                  <MetricCard
                    label="Success rate"
                    value={`${metrics.success_rate_percent}%`}
                    detail="Overall pass percentage"
                    icon="↗"
                    tone="purple"
                  />
                </section>

                {/* Method-wise Analytics */}
                <section className="panel analytics-panel">
                  <div className="panel-heading">
                    <div>
                      <h2>Evaluation method analytics</h2>
                      <p>
                        Compare the performance of each evaluation strategy.
                      </p>
                    </div>

                    <span className="live-badge">
                      <span className="status-dot" />
                      LIVE ANALYTICS
                    </span>
                  </div>

                  <div className="method-analytics-grid">
                    {methodCards.map((method) => {
                      const data = methodAnalytics?.[method.key];

                      const successRate =
                        data?.success_rate_percent ?? 0;

                      return (
                        <div
                          className="method-card"
                          key={method.key}
                        >
                          <div className="method-card-header">
                            <div
                              className={`method-icon ${method.tone}`}
                            >
                              {method.icon}
                            </div>

                            <span className="method-total">
                              {data?.total ?? 0} runs
                            </span>
                          </div>

                          <h3>{method.title}</h3>

                          <p className="method-description">
                            {method.description}
                          </p>

                          <div className="method-rate">
                            <strong>
                              {successRate.toFixed(2)}%
                            </strong>

                            <span>success rate</span>
                          </div>

                          <div
                            className="method-progress-track"
                            role="progressbar"
                            aria-label={`${method.title} success rate`}
                            aria-valuenow={successRate}
                            aria-valuemin={0}
                            aria-valuemax={100}
                          >
                            <div
                              className={`method-progress-fill ${method.tone}`}
                              style={{
                                width: `${Math.min(
                                  100,
                                  Math.max(0, successRate)
                                )}%`,
                              }}
                            />
                          </div>

                          <div className="method-stats">
                            <span>
                              <span className="method-pass-dot" />
                              Passed: {data?.passed ?? 0}
                            </span>

                            <span>
                              <span className="method-fail-dot" />
                              Failed: {data?.failed ?? 0}
                            </span>
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  {/* Method comparison */}
                  <div className="method-comparison">
                    <h3>Evaluation volume comparison</h3>

                    {methodCards.map((method) => {
                      const data = methodAnalytics?.[method.key];

                      const total =
                        (methodAnalytics?.exact.total ?? 0) +
                        (methodAnalytics?.semantic.total ?? 0) +
                        (methodAnalytics?.ai_judge.total ?? 0);

                      const percentage =
                        total > 0
                          ? ((data?.total ?? 0) / total) * 100
                          : 0;

                      return (
                        <div
                          className="comparison-row"
                          key={method.key}
                        >
                          <div className="comparison-label">
                            <span>{method.title}</span>
                            <strong>{data?.total ?? 0}</strong>
                          </div>

                          <div className="comparison-track">
                            <div
                              className={`comparison-fill ${method.tone}`}
                              style={{
                                width: `${percentage}%`,
                              }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </section>
              </>
            )}

            {/* Footer */}
            <footer className="page-footer">
              AgentOps
              <span>•</span>
              Local development environment
              <span>•</span>
              Refreshes every 10 seconds
            </footer>
          </>
        ) : (
          <div className="loading-panel">
            No metrics available. Check the backend and refresh.
          </div>
        )}
      </main>
    </div>
  );
}

// Metric Card Component
type MetricCardProps = {
  label: string;
  value: string | number;
  detail: string;
  icon: string;
  tone?: string;
};

function MetricCard({
  label,
  value,
  detail,
  icon,
  tone = "",
}: MetricCardProps) {
  return (
    <div className="metric-card">
      <div className={`metric-icon ${tone}`}>
        {icon}
      </div>

      <p className="metric-label">
        {label}
      </p>

      <div className="metric-value">
        {value}
      </div>

      <p className="metric-detail">
        {detail}
      </p>
    </div>
  );
}

export default App;
