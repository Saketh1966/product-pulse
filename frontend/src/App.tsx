import { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  FileText,
  FlaskConical,
  ListChecks,
  MessageSquare,
  Sparkles,
} from "lucide-react";

interface FunnelStep {
  step: string;
  users: number;
  conversion_pct: number;
}

interface CohortRow {
  cohort: string;
  size: number;
  w0: number;
  w1: number;
  w2: number;
  w3: number | null;
  w4: number | null;
}

interface JourneyPath {
  path: string;
  users: number;
  median_min: number;
}

interface AnalyticsPayload {
  is_synthetic: boolean;
  disclaimer: string;
  kpis: {
    weekly_active_workspaces: number;
    activation_rate_pct: number;
    w4_retention_pct: number;
    nps_synthetic: number;
  };
  funnel: FunnelStep[];
  cohorts: CohortRow[];
  journey_paths: JourneyPath[];
}

interface ABResult {
  control_rate_pct: number;
  variant_rate_pct: number;
  relative_lift_pct: number;
  z_statistic: number;
  p_value: number;
  statistically_significant: boolean;
  recommendation: string;
}

interface PowerResult {
  baseline_rate_pct: number;
  target_rate_pct: number;
  sample_size_per_arm: number;
  total_sample_required: number;
}

interface RoadmapRow {
  id: string;
  title: string;
  quarter: string;
  reach: number;
  impact: number;
  confidence: number;
  effort: number;
  status: string;
  rice_score: number;
}

interface FeedbackItem {
  id: string;
  segment: string;
  theme: string;
  sentiment: string;
  quote: string;
}

export default function App() {
  const [analytics, setAnalytics] = useState<AnalyticsPayload | null>(null);
  const [abResult, setAbResult] = useState<ABResult | null>(null);
  const [powerResult, setPowerResult] = useState<PowerResult | null>(null);
  const [roadmap, setRoadmap] = useState<RoadmapRow[]>([]);
  const [feedback, setFeedback] = useState<{
    sentiments: Record<string, number>;
    items: FeedbackItem[];
  } | null>(null);
  const [prdMarkdown, setPrdMarkdown] = useState<string>("");
  const [strategyAnswer, setStrategyAnswer] = useState<string>("");

  const [ctrlVis, setCtrlVis] = useState(2500);
  const [ctrlConv, setCtrlConv] = useState(325);
  const [varVis, setVarVis] = useState(2500);
  const [varConv, setVarConv] = useState(395);

  const [baseRate, setBaseRate] = useState(0.13);
  const [mdePct, setMdePct] = useState(15);

  const [featTitle, setFeatTitle] = useState("One-Click API Key Tester");
  const [featPersona, setFeatPersona] = useState("Platform Engineer");
  const [strategyQ, setStrategyQ] = useState("Which Q1 initiative drives the highest activation lift?");

  useEffect(() => {
    void (async () => {
      const [aRes, rRes, fRes, abRes, pRes, prdRes, sRes] = await Promise.all([
        fetch("/api/v1/analytics").then((r) => r.json()),
        fetch("/api/v1/roadmap").then((r) => r.json()),
        fetch("/api/v1/feedback").then((r) => r.json()),
        fetch("/api/v1/ab-test", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            control_visitors: ctrlVis,
            control_conversions: ctrlConv,
            variant_visitors: varVis,
            variant_conversions: varConv,
            alpha: 0.05,
          }),
        }).then((r) => r.json()),
        fetch("/api/v1/experiment-design", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            baseline_rate: baseRate,
            mde_relative_pct: mdePct,
            alpha: 0.05,
            power: 0.8,
          }),
        }).then((r) => r.json()),
        fetch("/api/v1/prd/generate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            feature_title: featTitle,
            target_persona: featPersona,
            north_star_metric: "Activation Rate",
            problem_context: "42% drop-off between Signup and First API Key in synthetic funnel.",
          }),
        }).then((r) => r.json()),
        fetch("/api/v1/strategy/ask", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question: strategyQ }),
        }).then((r) => r.json()),
      ]);
      setAnalytics(aRes);
      setRoadmap(rRes.items ?? []);
      setFeedback(fRes);
      setAbResult(abRes);
      setPowerResult(pRes);
      setPrdMarkdown(prdRes.markdown ?? "");
      setStrategyAnswer(sRes.recommendation ?? "");
    })();
  }, []);

  async function runAbTest() {
    const res = await fetch("/api/v1/ab-test", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        control_visitors: ctrlVis,
        control_conversions: ctrlConv,
        variant_visitors: varVis,
        variant_conversions: varConv,
        alpha: 0.05,
      }),
    });
    setAbResult(await res.json());
  }

  async function runPowerCalc() {
    const res = await fetch("/api/v1/experiment-design", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        baseline_rate: baseRate,
        mde_relative_pct: mdePct,
        alpha: 0.05,
        power: 0.8,
      }),
    });
    setPowerResult(await res.json());
  }

  async function generatePrd() {
    const res = await fetch("/api/v1/prd/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        feature_title: featTitle,
        target_persona: featPersona,
        north_star_metric: "Activation Rate",
        problem_context: "42% drop-off between Signup and First API Key in synthetic funnel.",
      }),
    });
    const data = await res.json();
    setPrdMarkdown(data.markdown);
  }

  async function askStrategy() {
    const res = await fetch("/api/v1/strategy/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: strategyQ }),
    });
    const data = await res.json();
    setStrategyAnswer(data.recommendation);
  }

  const heatBg = (val: number | null) => {
    if (val === null) return "transparent";
    if (val >= 70) return "rgba(52, 211, 153, 0.25)";
    if (val >= 50) return "rgba(56, 189, 248, 0.22)";
    return "rgba(251, 191, 36, 0.18)";
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-badge">PP</div>
          <div>
            <h1>ProductPulse</h1>
            <p>AI-Native Product Analytics, Experimentation, RICE Prioritization & Strategy Workbench</p>
          </div>
        </div>
        <span className="pill pill-green">Backend API Connected</span>
      </header>

      <div className="synthetic-banner">
        <AlertTriangle size={15} />
        <span>
          <strong>Synthetic Demonstration Mode:</strong>{" "}
          {analytics?.disclaimer ??
            "All funnel, cohort, journey, and customer feedback figures shown below are synthetic demo data."}
        </span>
      </div>

      <section className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">Weekly Active Workspaces</div>
          <div className="kpi-value">{analytics?.kpis.weekly_active_workspaces ?? "-"}</div>
          <div className="kpi-tag">Synthetic Demo KPI</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Activation Rate (Verified Event)</div>
          <div className="kpi-value">{analytics ? `${analytics.kpis.activation_rate_pct}%` : "-"}</div>
          <div className="kpi-tag">North Star Metric</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Week-4 Retention</div>
          <div className="kpi-value">{analytics ? `${analytics.kpis.w4_retention_pct}%` : "-"}</div>
          <div className="kpi-tag">Cohort Median</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Synthetic NPS Score</div>
          <div className="kpi-value">{analytics?.kpis.nps_synthetic ?? "-"}</div>
          <div className="kpi-tag">Survey Benchmark</div>
        </div>
      </section>

      <div className="main-grid">
        <section className="panel">
          <div className="panel-head">
            <h2 className="panel-title">
              <BarChart3 size={16} color="#38bdf8" /> Onboarding Funnel & User Journeys
            </h2>
            <span className="pill pill-amber">5 Steps</span>
          </div>
          {analytics?.funnel.map((step) => (
            <div className="funnel-row" key={step.step}>
              <div className="funnel-meta">
                <span>{step.step}</span>
                <span>
                  {step.users.toLocaleString()} users ({step.conversion_pct}%)
                </span>
              </div>
              <div className="funnel-track">
                <div className="funnel-fill" style={{ width: `${step.conversion_pct}%` }} />
              </div>
            </div>
          ))}
          <table style={{ marginTop: 14 }}>
            <thead>
              <tr>
                <th>Top User Journey Path</th>
                <th>Users</th>
                <th>Median Time</th>
              </tr>
            </thead>
            <tbody>
              {analytics?.journey_paths.map((j) => (
                <tr key={j.path}>
                  <td>{j.path}</td>
                  <td>{j.users}</td>
                  <td>{j.median_min} min</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

        <section className="panel">
          <div className="panel-head">
            <h2 className="panel-title">
              <Activity size={16} color="#34d399" /> Weekly Cohort Retention Matrix (%)
            </h2>
          </div>
          <table>
            <thead>
              <tr>
                <th>Cohort</th>
                <th>Size</th>
                <th>W0</th>
                <th>W1</th>
                <th>W2</th>
                <th>W3</th>
                <th>W4</th>
              </tr>
            </thead>
            <tbody>
              {analytics?.cohorts.map((c) => (
                <tr key={c.cohort}>
                  <td>{c.cohort}</td>
                  <td>{c.size}</td>
                  {[c.w0, c.w1, c.w2, c.w3, c.w4].map((v, idx) => (
                    <td key={idx}>
                      <span className="heat-cell" style={{ background: heatBg(v) }}>
                        {v === null ? "-" : `${v}%`}
                      </span>
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </div>

      <div className="main-grid">
        <section className="panel">
          <div className="panel-head">
            <h2 className="panel-title">
              <FlaskConical size={16} color="#38bdf8" /> Frequentist A/B Test & Power Calculator
            </h2>
          </div>
          <div className="form-grid">
            <label>
              Control Visitors
              <input type="number" value={ctrlVis} onChange={(e) => setCtrlVis(Number(e.target.value))} />
            </label>
            <label>
              Control Conversions
              <input type="number" value={ctrlConv} onChange={(e) => setCtrlConv(Number(e.target.value))} />
            </label>
            <label>
              Variant Visitors
              <input type="number" value={varVis} onChange={(e) => setVarVis(Number(e.target.value))} />
            </label>
            <label>
              Variant Conversions
              <input type="number" value={varConv} onChange={(e) => setVarConv(Number(e.target.value))} />
            </label>
          </div>
          <button onClick={runAbTest}>Compute Two-Proportion Z-Test</button>
          {abResult && (
            <div className="stat-strip">
              <div>
                <strong>Lift:</strong> +{abResult.relative_lift_pct}%
              </div>
              <div>
                <strong>p-value:</strong> {abResult.p_value}
              </div>
              <div>
                <span className={`pill ${abResult.statistically_significant ? "pill-green" : "pill-amber"}`}>
                  {abResult.recommendation}
                </span>
              </div>
            </div>
          )}

          <div className="form-grid" style={{ marginTop: 14 }}>
            <label>
              Baseline Conversion Rate
              <input type="number" step="0.01" value={baseRate} onChange={(e) => setBaseRate(Number(e.target.value))} />
            </label>
            <label>
              Target MDE (% relative)
              <input type="number" value={mdePct} onChange={(e) => setMdePct(Number(e.target.value))} />
            </label>
          </div>
          <button onClick={runPowerCalc}>Calculate Required Sample Size (80% Power)</button>
          {powerResult && (
            <div className="stat-strip">
              <div>
                <strong>Per Arm:</strong> {powerResult.sample_size_per_arm.toLocaleString()}
              </div>
              <div>
                <strong>Total N:</strong> {powerResult.total_sample_required.toLocaleString()}
              </div>
              <div>
                <strong>Target Rate:</strong> {powerResult.target_rate_pct}%
              </div>
            </div>
          )}
        </section>

        <section className="panel">
          <div className="panel-head">
            <h2 className="panel-title">
              <ListChecks size={16} color="#fbbf24" /> RICE Prioritized Roadmap & Feedback
            </h2>
          </div>
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Initiative</th>
                <th>Quarter</th>
                <th>RICE</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {roadmap.map((r) => (
                <tr key={r.id}>
                  <td>{r.id}</td>
                  <td>{r.title}</td>
                  <td>{r.quarter}</td>
                  <td>
                    <strong>{r.rice_score}</strong>
                  </td>
                  <td>{r.status}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <h3 style={{ fontSize: 13, marginTop: 14, marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
            <MessageSquare size={14} color="#38bdf8" /> Synthetic Customer Feedback Signals
          </h3>
          {feedback?.items.slice(0, 3).map((fb) => (
            <div key={fb.id} style={{ fontSize: 12, padding: "6px 0", borderBottom: "1px solid #243047" }}>
              <span className={`pill ${fb.sentiment === "positive" ? "pill-green" : "pill-red"}`} style={{ marginRight: 8 }}>
                {fb.theme}
              </span>
              {fb.quote}
            </div>
          ))}
        </section>
      </div>

      <div className="main-grid">
        <section className="panel">
          <div className="panel-head">
            <h2 className="panel-title">
              <FileText size={16} color="#38bdf8" /> Interactive PRD Generator
            </h2>
          </div>
          <div className="form-grid">
            <label>
              Feature Title
              <input value={featTitle} onChange={(e) => setFeatTitle(e.target.value)} />
            </label>
            <label>
              Target Persona
              <input value={featPersona} onChange={(e) => setFeatPersona(e.target.value)} />
            </label>
          </div>
          <button onClick={generatePrd}>Generate PRD Markdown</button>
          <pre className="prd-box">{prdMarkdown}</pre>
        </section>

        <section className="panel">
          <div className="panel-head">
            <h2 className="panel-title">
              <Sparkles size={16} color="#34d399" /> AI Product Strategy Assistant
            </h2>
          </div>
          <label style={{ marginBottom: 10 }}>
            Product Question
            <input value={strategyQ} onChange={(e) => setStrategyQ(e.target.value)} />
          </label>
          <button onClick={askStrategy}>Synthesize Strategy Recommendation</button>
          <pre className="prd-box">{strategyAnswer}</pre>
        </section>
      </div>
    </div>
  );
}
