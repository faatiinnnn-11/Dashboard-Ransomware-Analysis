export function FeatureTable({ evidence }) {
  return (
    <div className="panel table-panel">
      <div className="panel-title compact">
        <div>
          <p className="eyebrow">Explainability</p>
          <h2>Top Evidence</h2>
        </div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Feature</th>
            <th>Value</th>
            <th>Importance</th>
            <th>Meaning</th>
          </tr>
        </thead>
        <tbody>
          {evidence.length ? evidence.map((item) => (
            <tr key={item.feature}>
              <td>{item.feature}</td>
              <td>{item.value}</td>
              <td>{item.model_importance ?? "-"}</td>
              <td>{item.meaning}</td>
            </tr>
          )) : (
            <tr>
              <td colSpan="4">Run an analysis to show the strongest behavioral indicators.</td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
