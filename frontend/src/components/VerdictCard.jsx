export function VerdictCard({ result }) {
  const confidence = Math.round((result.confidence || 0) * 100);
  const riskTone = result.risk_score >= 75 ? "high" : result.risk_score >= 45 ? "medium" : "low";
  const reliability = result.model_reliability;

  return (
    <div className={`panel verdict-panel ${riskTone}`}>
      <p className="eyebrow">ML Verdict</p>
      <h2>{result.verdict}</h2>
      <p className="verdict-subtitle">
        Sample ID: {result.sample_id}
        {result.decision_source === "hybrid_evidence_ml" ? " | Hybrid ML + evidence decision" : ""}
      </p>
      {reliability?.warning && (
        <div className="reliability-note">
          <strong>{reliability.level === "limited-validation" ? "Operational, limited validation" : "Prototype ML"}</strong>
          <span>{reliability.warning}</span>
        </div>
      )}
      <div className="verdict-grid">
        <div>
          <span>Adjusted confidence</span>
          <strong>{confidence}%</strong>
        </div>
        <div>
          <span>Risk score</span>
          <strong>{result.risk_score}</strong>
        </div>
        <div>
          <span>Model</span>
          <strong>{result.model_name}</strong>
        </div>
        {result.ml_verdict && (
          <div>
            <span>ML prediction</span>
            <strong>{result.ml_verdict}</strong>
          </div>
        )}
        <div>
          <span>Inference</span>
          <strong>{result.inference_time_ms} ms</strong>
        </div>
        {reliability && (
          <div>
            <span>Training rows</span>
            <strong>{reliability.row_count}</strong>
          </div>
        )}
      </div>
    </div>
  );
}
