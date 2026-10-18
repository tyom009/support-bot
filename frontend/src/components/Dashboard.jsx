import { useEffect, useState } from 'react'

function Dashboard() {
  const [evaluation, setEvaluation] = useState(null)
  const [logs, setLogs] = useState([])
  const [runs, setRuns] = useState([])

  const [runAIndex, setRunAIndex] = useState(0)
  const [runBIndex, setRunBIndex] = useState(1)

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadDashboardData() {
      try {
        const [
          evaluationResponse,
          logsResponse,
          runsResponse,
        ] = await Promise.all([
          fetch('/api/evaluation/latest'),
          fetch('/api/logs'),
          fetch('/api/evaluation/runs'),
        ])

        if (!evaluationResponse.ok) {
          throw new Error('Could not load evaluation results')
        }

        if (!logsResponse.ok) {
          throw new Error('Could not load logs')
        }

        if (!runsResponse.ok) {
          throw new Error('Could not load evaluation runs')
        }

        const evaluationData =
          await evaluationResponse.json()

        const logsData = await logsResponse.json()
        const runsData = await runsResponse.json()

        setEvaluation(evaluationData)
        setLogs(logsData)
        setRuns(runsData)
      } catch (error) {
        console.error(error)
        setError('Could not load dashboard data.')
      } finally {
        setLoading(false)
      }
    }

    loadDashboardData()
  }, [])

  function formatScore(score) {
    if (score === null || score === undefined) {
      return 'Pending'
    }

    return `${(score * 100).toFixed(1)}%`
  }

  function formatCost(cost) {
    if (cost === null || cost === undefined) {
      return '$0.000000'
    }

    return `$${Number(cost).toFixed(6)}`
  }

  function formatDifference(scoreA, scoreB) {
    if (
      scoreA === null ||
      scoreA === undefined ||
      scoreB === null ||
      scoreB === undefined
    ) {
      return 'Pending'
    }

    const difference = (scoreB - scoreA) * 100

    if (difference > 0) {
      return `+${difference.toFixed(1)}%`
    }

    return `${difference.toFixed(1)}%`
  }

  function scoreWidth(score) {
    if (score === null || score === undefined) {
      return 0
    }

    return Math.max(0, Math.min(100, score * 100))
  }

  if (loading) {
    return (
      <div className="dashboard dashboard-state">
        <div className="dashboard-loader">
          <span />
        </div>

        <h2>Loading evaluation data</h2>

        <p>
          Collecting quality and operational metrics...
        </p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="dashboard dashboard-state">
        <div className="dashboard-error-icon">!</div>

        <h2>Dashboard unavailable</h2>

        <p>{error}</p>
      </div>
    )
  }

  const summary = evaluation.summary
  const handoff = evaluation.handoff_evaluation
  const quality = evaluation.answer_quality_evaluation

  const totalRequests = logs.length

  const withoutLlmCount = logs.filter(
    (log) => !log.llm_called,
  ).length

  const handledWithoutLlm =
    totalRequests > 0
      ? withoutLlmCount / totalRequests
      : 0

  const averageLatency =
    totalRequests > 0
      ? logs.reduce(
          (sum, log) =>
            sum + Number(log.latency_seconds || 0),
          0,
        ) / totalRequests
      : 0

  const averageCost =
    totalRequests > 0
      ? logs.reduce(
          (sum, log) =>
            sum + Number(log.cost || 0),
          0,
        ) / totalRequests
      : 0

  const runA = runs[runAIndex]
  const runB = runs[runBIndex]

  const qualityMetrics = [
    {
      name: 'Faithfulness',
      description:
        'Answers stay grounded in retrieved documentation.',
      score: quality.average_faithfulness,
    },
    {
      name: 'Answer Relevancy',
      description:
        'Answers directly address the customer question.',
      score: quality.average_answer_relevancy,
    },
    {
      name: 'Contextual Precision',
      description:
        'Retrieved context contains relevant information.',
      score: quality.average_contextual_precision,
    },
  ]

  return (
    <main className="dashboard">
      <div className="dashboard-header">
        <div>
          <div className="dashboard-title-row">
            <span className="dashboard-title-icon">
              ▦
            </span>

            <div>
              <span className="dashboard-eyebrow">
                EVALUATION SYSTEM
              </span>

              <h2>Performance Overview</h2>
            </div>
          </div>

          <p>
            Quality, routing and operational performance
            of the Plannly support assistant.
          </p>
        </div>

        <div className="latest-run">
          <span className="latest-run-dot" />

          <div>
            <strong>Latest evaluation</strong>
            <span>
              {new Date(
                evaluation.timestamp,
              ).toLocaleString()}
            </span>
          </div>
        </div>
      </div>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <span className="section-eyebrow">
              OVERVIEW
            </span>

            <h3>Evaluation summary</h3>
          </div>

          <span className="test-count">
            {summary.total_cases} test cases
          </span>
        </div>

        <div className="overview-grid">
          <div className="overview-card primary-metric">
            <div className="metric-icon">✓</div>

            <div className="metric-card-content">
              <span>Handoff Accuracy</span>

              <strong>
                {formatScore(handoff.accuracy)}
              </strong>

              <small>
                {handoff.passed}/{handoff.total} routing
                cases passed
              </small>
            </div>
          </div>

          <div className="overview-card">
            <div className="metric-icon neutral-icon">
              ◇
            </div>

            <div className="metric-card-content">
              <span>Total Test Cases</span>
              <strong>{summary.total_cases}</strong>
              <small>Golden evaluation dataset</small>
            </div>
          </div>

          <div className="overview-card">
            <div className="metric-icon neutral-icon">
              ✦
            </div>

            <div className="metric-card-content">
              <span>Answerable Cases</span>
              <strong>{summary.answerable_cases}</strong>
              <small>Require generated answers</small>
            </div>
          </div>
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <span className="section-eyebrow">
              ANSWER QUALITY
            </span>

            <h3>DeepEval metrics</h3>
          </div>

          <span
            className={`evaluation-status ${
              quality.status === 'completed'
                ? 'status-complete'
                : 'status-pending'
            }`}
          >
            <span />
            {quality.status}
          </span>
        </div>

        <div className="quality-panel">
          {qualityMetrics.map((metric) => (
            <div
              className="quality-metric"
              key={metric.name}
            >
              <div className="quality-metric-header">
                <div>
                  <strong>{metric.name}</strong>
                  <span>{metric.description}</span>
                </div>

                <strong className="quality-score">
                  {formatScore(metric.score)}
                </strong>
              </div>

              <div className="progress-track">
                <div
                  className="progress-value"
                  style={{
                    width: `${scoreWidth(
                      metric.score,
                    )}%`,
                  }}
                />
              </div>
            </div>
          ))}

          <div className="quality-footer">
            <span>
              Completed evaluations
            </span>

            <strong>
              {quality.completed}/{quality.total}
            </strong>
          </div>
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <span className="section-eyebrow">
              OPERATIONS
            </span>

            <h3>Runtime performance</h3>
          </div>
        </div>

        <div className="operational-grid">
          <div className="operational-card">
            <span className="operational-icon">◎</span>

            <div>
              <span>Total Requests</span>
              <strong>{totalRequests}</strong>
            </div>
          </div>

          <div className="operational-card">
            <span className="operational-icon">↗</span>

            <div>
              <span>Without LLM</span>

              <strong>
                {(handledWithoutLlm * 100).toFixed(1)}%
              </strong>
            </div>
          </div>

          <div className="operational-card">
            <span className="operational-icon">◷</span>

            <div>
              <span>Average Latency</span>

              <strong>
                {averageLatency.toFixed(2)}s
              </strong>
            </div>
          </div>

          <div className="operational-card">
            <span className="operational-icon">$</span>

            <div>
              <span>Average Cost</span>

              <strong>
                {formatCost(averageCost)}
              </strong>
            </div>
          </div>
        </div>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <span className="section-eyebrow">
              COMPARISON
            </span>

            <h3>Compare evaluation runs</h3>
          </div>
        </div>

        {runs.length < 2 ? (
          <div className="empty-dashboard-state">
            At least two evaluation runs are needed
            for comparison.
          </div>
        ) : (
          <>
            <div className="run-selectors">
              <div>
                <label>Run A</label>

                <select
                  value={runAIndex}
                  onChange={(event) =>
                    setRunAIndex(
                      Number(event.target.value),
                    )
                  }
                >
                  {runs.map((run, index) => (
                    <option
                      key={run.filename}
                      value={index}
                    >
                      {new Date(
                        run.timestamp,
                      ).toLocaleString()}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label>Run B</label>

                <select
                  value={runBIndex}
                  onChange={(event) =>
                    setRunBIndex(
                      Number(event.target.value),
                    )
                  }
                >
                  {runs.map((run, index) => (
                    <option
                      key={run.filename}
                      value={index}
                    >
                      {new Date(
                        run.timestamp,
                      ).toLocaleString()}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {runA && runB && (
              <div className="comparison-table-wrapper">
                <table className="comparison-table">
                  <thead>
                    <tr>
                      <th>Metric</th>
                      <th>Run A</th>
                      <th>Run B</th>
                      <th>Difference</th>
                    </tr>
                  </thead>

                  <tbody>
                    <tr>
                      <td>Handoff Accuracy</td>

                      <td>
                        {formatScore(
                          runA.handoff_evaluation
                            .accuracy,
                        )}
                      </td>

                      <td>
                        {formatScore(
                          runB.handoff_evaluation
                            .accuracy,
                        )}
                      </td>

                      <td>
                        {formatDifference(
                          runA.handoff_evaluation
                            .accuracy,
                          runB.handoff_evaluation
                            .accuracy,
                        )}
                      </td>
                    </tr>

                    <tr>
                      <td>Faithfulness</td>

                      <td>
                        {formatScore(
                          runA.answer_quality_evaluation
                            .average_faithfulness,
                        )}
                      </td>

                      <td>
                        {formatScore(
                          runB.answer_quality_evaluation
                            .average_faithfulness,
                        )}
                      </td>

                      <td>
                        {formatDifference(
                          runA.answer_quality_evaluation
                            .average_faithfulness,
                          runB.answer_quality_evaluation
                            .average_faithfulness,
                        )}
                      </td>
                    </tr>

                    <tr>
                      <td>Answer Relevancy</td>

                      <td>
                        {formatScore(
                          runA.answer_quality_evaluation
                            .average_answer_relevancy,
                        )}
                      </td>

                      <td>
                        {formatScore(
                          runB.answer_quality_evaluation
                            .average_answer_relevancy,
                        )}
                      </td>

                      <td>
                        {formatDifference(
                          runA.answer_quality_evaluation
                            .average_answer_relevancy,
                          runB.answer_quality_evaluation
                            .average_answer_relevancy,
                        )}
                      </td>
                    </tr>

                    <tr>
                      <td>Contextual Precision</td>

                      <td>
                        {formatScore(
                          runA.answer_quality_evaluation
                            .average_contextual_precision,
                        )}
                      </td>

                      <td>
                        {formatScore(
                          runB.answer_quality_evaluation
                            .average_contextual_precision,
                        )}
                      </td>

                      <td>
                        {formatDifference(
                          runA.answer_quality_evaluation
                            .average_contextual_precision,
                          runB.answer_quality_evaluation
                            .average_contextual_precision,
                        )}
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <span className="section-eyebrow">
              ACTIVITY
            </span>

            <h3>Recent requests</h3>
          </div>

          <span className="test-count">
            Latest {Math.min(logs.length, 20)}
          </span>
        </div>

        {logs.length === 0 ? (
          <div className="empty-dashboard-state">
            No request logs yet.
          </div>
        ) : (
          <div className="logs-table-wrapper">
            <table className="logs-table">
              <thead>
                <tr>
                  <th>Route</th>
                  <th>LLM</th>
                  <th>Latency</th>
                  <th>Tokens</th>
                  <th>Cost</th>
                </tr>
              </thead>

              <tbody>
                {[...logs]
                  .reverse()
                  .slice(0, 20)
                  .map((log, index) => {
                    const totalTokens =
                      (log.input_tokens || 0) +
                      (log.output_tokens || 0)

                    return (
                      <tr key={index}>
                        <td>
                          <span
                            className={`route-badge route-${log.route}`}
                          >
                            <span />
                            {log.route}
                          </span>
                        </td>

                        <td>
                          {log.llm_called ? (
                            <span className="llm-yes">
                              Yes
                            </span>
                          ) : (
                            <span className="llm-no">
                              No
                            </span>
                          )}
                        </td>

                        <td>
                          {Number(
                            log.latency_seconds || 0,
                          ).toFixed(2)}
                          s
                        </td>

                        <td>{totalTokens}</td>

                        <td>
                          {formatCost(log.cost)}
                        </td>
                      </tr>
                    )
                  })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  )
}

export default Dashboard