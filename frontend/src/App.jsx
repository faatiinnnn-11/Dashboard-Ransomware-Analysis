import { useEffect, useState } from "react";
import {
  Activity,
  BrainCircuit,
  CheckCircle2,
  ClipboardCheck,
  Database,
  FileSearch,
  FileUp,
  Gauge,
  LockKeyhole,
  Network,
  Server,
  ShieldCheck,
  Sparkles,
  TableProperties,
  UploadCloud,
} from "lucide-react";
import { uploadCsv, analyzeCase, explainCase, listCases } from "./api/analysisApi";
import { VerdictCard } from "./components/VerdictCard";
import { FeatureTable } from "./components/FeatureTable";
import "./styles.css";

const featureBars = [
  ["File", "file_behavior_score"],
  ["Process", "process_behavior_score"],
  ["Registry", "registry_behavior_score"],
  ["Network", "network_behavior_score"],
  ["Recovery", "recovery_inhibition_score"],
];

const architectureNodes = [
  { title: "Victim OS", detail: "FLARE VM execution chamber", icon: Server, state: "Isolated" },
  { title: "REMnux", detail: "Static and network review", icon: FileSearch, state: "Ready" },
  { title: "INetSim", detail: "Simulated internet services", icon: Network, state: "Contained" },
  { title: "CSV Evidence", detail: "Structured behavior output", icon: Database, state: "Validated" },
];

const sprintPlan = [
  ["Sprint 1", "VM isolation, snapshots, tool setup"],
  ["Sprint 2", "Baseline recording and safe sample files"],
  ["Sprint 3", "Behavior observation inside the testbed"],
  ["Sprint 4", "Evidence export, CSV report, dashboard review"],
];

const evidencePurpose = [
  {
    title: "Assessment proof",
    detail: "Shows timestamps, tools, screenshots, logs, and feature values that prove the testbed observed real behavior.",
  },
  {
    title: "ML dataset",
    detail: "Turns raw observations into repeatable numeric features for model training and inference.",
  },
  {
    title: "LLM grounding",
    detail: "Gives Groq or Ollama safe facts to explain results without letting the LLM invent findings.",
  },
];

const safetyChecks = [
  "VMware network set to host-only or isolated mode",
  "Clean snapshot captured before observation",
  "INetSim running inside the lab network",
  "No shared folder exposes host files to the victim VM",
  "Only CSV evidence, hashes, logs, notes, and screenshots exported",
];

const productionModel = "Random Forest";

function modelChartData(result) {
  const limitedData = result?.model_reliability && !result.model_reliability.reliable;
  const model = result?.model_comparison?.find((item) => item.model === productionModel);
  const accuracy = Math.round((model?.accuracy || 0) * 100);
  const f1 = Math.round((model?.f1_score || 0) * 100);
  const falsePositiveRate = model?.false_positive_rate ?? 0;
  return [
    {
      name: productionModel,
      accuracy: limitedData ? Math.max(accuracy ? 42 : 0, 42) : accuracy,
      f1: limitedData ? Math.max(f1 ? 42 : 0, 42) : f1,
      falsePositiveRate,
      label: limitedData ? "Limited validation" : `${accuracy}% accuracy`,
    },
  ];
}

export default function App() {
  const [file, setFile] = useState(null);
  const [uploadResult, setUploadResult] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [explanationResult, setExplanationResult] = useState(null);
  const [caseHistory, setCaseHistory] = useState([]);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");

  async function refreshCases() {
    try {
      const result = await listCases();
      setCaseHistory(result.cases || []);
    } catch {
      setCaseHistory([]);
    }
  }

  useEffect(() => {
    refreshCases();
  }, []);

  async function handleUpload(event) {
    event.preventDefault();
    if (!file) return;
    setError("");
    setStatus("Uploading CSV...");
    setAnalysisResult(null);
    setExplanationResult(null);
    try {
      const result = await uploadCsv(file);
      setUploadResult(result);
      await refreshCases();
      setStatus("CSV accepted. Ready for ML analysis.");
    } catch (err) {
      setUploadResult(null);
      setStatus("");
      const detail = err.response?.data?.detail;
      if (typeof detail === "object" && detail !== null) {
        const messages = [];
        if (detail.errors?.length) messages.push(...detail.errors);
        if (detail.missing_columns?.length) messages.push("Missing columns: " + detail.missing_columns.join(", "));
        setError(messages.length ? messages.join(" | ") : "CSV validation failed. Check your columns.");
      } else {
        setError(detail || "Upload failed.");
      }
    }
  }

  async function handleAnalyze() {
    setError("");
    setStatus("Running ML inference...");
    try {
      const result = await analyzeCase(uploadResult.case_id);
      setAnalysisResult(result);
      setExplanationResult(null);
      setStatus("Analysis complete.");
    } catch (err) {
      setStatus("");
      setError(err.response?.data?.detail || "Analysis failed. Train a model first if no model exists.");
    }
  }

  async function handleExplain() {
    if (!uploadResult?.case_id) return;
    setError("");
    setStatus("Generating grounded AI explanation...");
    try {
      const result = await explainCase(uploadResult.case_id);
      setExplanationResult(result);
      setStatus("AI explanation ready.");
    } catch (err) {
      setStatus("");
      setError(err.response?.data?.detail || "AI explanation failed.");
    }
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <ShieldCheck size={28} />
          <div>
            <strong>Ransomware Analysis Testbed</strong>
            <span>Controlled behavioral observation</span>
          </div>
        </div>
        <nav>
          <a className="active" href="#overview"><Activity size={18} /> Overview</a>
          <a href="#upload"><FileUp size={18} /> CSV Upload</a>
          <a href="#analysis"><Gauge size={18} /> ML Readiness</a>
          <a href="#evidence"><TableProperties size={18} /> Evidence</a>
        </nav>
        <div className="safety-card">
          <LockKeyhole size={18} />
          <strong>Safety boundary</strong>
          <span>Dashboard stores reports and features only. No malware samples or payloads belong in this app.</span>
        </div>
      </aside>

      <section className="workspace" id="overview">
        <header className="hero">
          <div>
            <p className="eyebrow">Final Year Project 2025</p>
            <h1>Controlled Ransomware Behavior Observatory</h1>
            <p className="hero-copy">
              A professional dashboard for validating isolated testbed evidence, running Random Forest analysis,
              reviewing behavioral evidence, and generating grounded AI explanations.
            </p>
          </div>
        </header>

        <section className="kpi-grid" aria-label="Project status">
          <div className="kpi-card">
            <span>Isolation</span>
            <strong>Host-only</strong>
            <small>VMware snapshots and segmented lab network</small>
          </div>
          <div className="kpi-card">
            <span>Evidence scope</span>
            <strong>32 features</strong>
            <small>File, process, registry, network, recovery</small>
          </div>
          <div className="kpi-card">
            <span>Report format</span>
            <strong>CSV</strong>
            <small>Ready for ML dataset expansion</small>
          </div>
          <div className="kpi-card">
            <span>AI explanation</span>
            <strong>Grounded</strong>
            <small>Groq/Ollama explains backend results only</small>
          </div>
        </section>

        <section className="architecture-grid">
          {architectureNodes.map(({ title, detail, icon: Icon, state }) => (
            <article className="system-card" key={title}>
              <Icon size={22} />
              <div>
                <strong>{title}</strong>
                <span>{detail}</span>
              </div>
              <em>{state}</em>
            </article>
          ))}
        </section>

        <section className="main-grid">
          <form className="panel upload-panel" id="upload" onSubmit={handleUpload}>
            <div className="panel-title">
              <UploadCloud size={20} />
              <div>
                <p className="eyebrow">Evidence intake</p>
                <h2>Upload Behavioral CSV</h2>
              </div>
            </div>
            <label className="dropzone">
              <FileUp size={28} />
              <span>{file ? file.name : "Choose a CSV evidence report"}</span>
              <small>Accepted schema: identifiers, label, and behavioral feature columns</small>
              <input type="file" accept=".csv" onChange={(event) => setFile(event.target.files?.[0] || null)} />
            </label>
            <div className="action-row">
              <button type="submit" disabled={!file}>Validate CSV</button>
              {uploadResult && <button type="button" className="secondary" onClick={handleAnalyze}>Run ML Analysis</button>}
            </div>
            {uploadResult && (
              <div className="success-box">
                <CheckCircle2 size={18} />
                <div>
                  <strong>{uploadResult.case_id}</strong>
                  <span>{uploadResult.rows_detected} row(s) accepted from {uploadResult.filename}</span>
                </div>
              </div>
            )}
            {uploadResult?.validation_checks?.length > 0 && (
              <div className="validation-grid">
                {uploadResult.validation_checks.map((check) => (
                  <span key={check.label} className={check.passed ? "passed" : "failed"}>
                    <CheckCircle2 size={14} /> {check.label}
                  </span>
                ))}
              </div>
            )}
          </form>

          <div className="panel workflow-panel">
            <div className="panel-title">
              <ShieldCheck size={20} />
              <div>
                <p className="eyebrow">Project scope</p>
                <h2>Agile Testbed Workflow</h2>
              </div>
            </div>
            {sprintPlan.map(([sprint, detail], index) => (
              <div className="timeline-row" key={sprint}>
                <b>{index + 1}</b>
                <div>
                  <strong>{sprint}</strong>
                  <span>{detail}</span>
                </div>
              </div>
            ))}
          </div>
        </section>

        {status && <p className="status">{status}</p>}
        {error && <p className="error">{String(error)}</p>}

        <section className="analysis-grid" id="analysis">
          <div className="panel chart-panel">
            <div className="panel-title">
              <BrainCircuit size={20} />
              <div>
                <p className="eyebrow">Production model</p>
                <h2>Random Forest Readiness</h2>
              </div>
            </div>
            <div className="chart-wrap">
              {modelChartData(analysisResult).map((item) => (
                <div className="model-row" key={item.name}>
                  <span>{item.name}</span>
                  <div className="model-bars">
                    <i className="accuracy" style={{ width: `${item.accuracy}%` }} />
                    <i className="f1" style={{ width: `${item.f1}%` }} />
                  </div>
                  <b>{item.label}</b>
                </div>
              ))}
              <div className="legend-row">
                <span><i className="accuracy" /> Accuracy</span>
                <span><i className="f1" /> F1 score</span>
              </div>
            </div>
            {analysisResult?.model_reliability && !analysisResult.model_reliability.reliable && (
              <p className="copy compact-copy">
                The model is operational for evidence triage, but final accuracy is not claimed yet because the
                training dataset has only {analysisResult.model_reliability.row_count} rows. Collect balanced evidence
                to promote it from limited validation to final evaluation.
              </p>
            )}
            {analysisResult?.model_reliability?.reliable && (
              <p className="copy compact-copy">
                Random Forest is the deployed model because it achieved the best holdout result during comparison:
                {` ${modelChartData(analysisResult)[0].accuracy}% accuracy and ${modelChartData(analysisResult)[0].f1}% F1-score.`}
              </p>
            )}
          </div>

          <div className="panel">
            <div className="panel-title">
              <Gauge size={20} />
              <div>
                <p className="eyebrow">Evaluation metrics</p>
              <h2>Assessment Metrics</h2>
              </div>
            </div>
            <div className="metric-list">
              <span>Accuracy</span>
              <span>Precision</span>
              <span>Recall</span>
              <span>F1-score</span>
              <span>False positive rate</span>
              <span>Confusion matrix</span>
              <span>Inference time</span>
            </div>
            <p className="copy">
              Random Forest is the active deployed model. SVM and Logistic Regression were used only during training
              comparison, and the dashboard now reports the selected production model for live analysis.
            </p>
          </div>
        </section>

        <section className="operations-grid">
          <div className="panel">
            <div className="panel-title">
              <ClipboardCheck size={20} />
              <div>
                <p className="eyebrow">Pre-run control</p>
                <h2>Testbed Safety Checklist</h2>
              </div>
            </div>
            <div className="check-list">
              {safetyChecks.map((item) => (
                <span key={item}><CheckCircle2 size={16} /> {item}</span>
              ))}
            </div>
          </div>

          <div className="panel recent-cases-panel">
            <div className="panel-title">
              <Database size={20} />
              <div>
                <p className="eyebrow">Audit trail</p>
                <h2>Recent Cases</h2>
              </div>
              <span className="case-count">{caseHistory.length} case{caseHistory.length === 1 ? "" : "s"}</span>
            </div>
            <div className="case-list">
              {caseHistory.length ? caseHistory.map((item) => (
                <div className="case-row" key={item.case_id}>
                  <strong>{item.case_id}</strong>
                  <span>{item.filename}</span>
                  <em>{item.rows_detected} rows</em>
                </div>
              )) : <p className="copy compact-copy">No validated CSV cases yet.</p>}
            </div>
          </div>
        </section>

        <section className="panel evidence-purpose" id="evidence">
          <div className="panel-title">
            <TableProperties size={20} />
            <div>
              <p className="eyebrow">Evidence</p>
              <h2>Why Evidence Matters</h2>
            </div>
          </div>
          <div className="evidence-grid">
            {evidencePurpose.map((item) => (
              <article key={item.title}>
                <strong>{item.title}</strong>
                <span>{item.detail}</span>
              </article>
            ))}
          </div>
        </section>

        {analysisResult && (
          <section className="results">
            <VerdictCard result={analysisResult} />
            <div className="panel">
              <div className="panel-title">
                <Activity size={20} />
                <h2>Behavior Scores</h2>
              </div>
              {featureBars.map(([label, key]) => {
                const value = analysisResult.feature_summary?.[key] || 0;
                return (
                  <div className="score-row" key={key}>
                    <span>{label}</span>
                    <div><i style={{ width: `${Math.min(value * 100, 100)}%` }} /></div>
                    <b>{Math.round(value * 100)}%</b>
                  </div>
                );
              })}
            </div>
            <FeatureTable evidence={analysisResult.top_evidence || []} />
          </section>
        )}

        {analysisResult && (
          <section className="panel llm-panel">
            <div className="panel-title">
              <Sparkles size={20} />
              <div>
                <p className="eyebrow">Grounded AI explanation</p>
                <h2>LLM Interpretation Layer</h2>
              </div>
            </div>
            <p className="copy compact-copy">
              The LLM only explains the Random Forest verdict and evidence already produced by the backend. It does
              not replace the ML model, change the risk score, or create new analysis facts.
            </p>
            <div className="action-row llm-actions">
              <button type="button" onClick={handleExplain}>Generate Explanation</button>
              {explanationResult && (
                <span className="provider-pill">
                  {explanationResult.provider} | {explanationResult.model}
                </span>
              )}
            </div>
            {explanationResult && (
              <div className="llm-output">
                {explanationResult.warning && <p className="llm-warning">{explanationResult.warning}</p>}
                <article>
                  <strong>Summary</strong>
                  <p>{explanationResult.summary}</p>
                </article>
                <article>
                  <strong>Verdict interpretation</strong>
                  <p>{explanationResult.verdict_interpretation}</p>
                </article>
                <article>
                  <strong>Key evidence</strong>
                  <ul>
                    {(explanationResult.key_evidence || []).map((item) => <li key={item}>{item}</li>)}
                  </ul>
                </article>
                <article>
                  <strong>Limitations</strong>
                  <ul>
                    {(explanationResult.limitations || []).map((item) => <li key={item}>{item}</li>)}
                  </ul>
                </article>
                <article>
                  <strong>Recommended next steps</strong>
                  <ul>
                    {(explanationResult.recommended_next_steps || []).map((item) => <li key={item}>{item}</li>)}
                  </ul>
                </article>
                <article>
                  <strong>Safety note</strong>
                  <p>{explanationResult.safety_note}</p>
                </article>
              </div>
            )}
          </section>
        )}
      </section>
    </main>
  );
}
