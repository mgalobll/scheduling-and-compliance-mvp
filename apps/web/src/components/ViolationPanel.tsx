import type { ViolationRecord } from "@scheduler/shared";

type ViolationPanelProps = {
  violations: ViolationRecord[];
  onApplyFix?: (violationId: string, fixType: string) => void;
};

export function ViolationPanel({ violations, onApplyFix }: ViolationPanelProps) {
  return (
    <div className="panel">
      <div className="panel-header">
        <h2>Violations</h2>
      </div>
      {violations.length === 0 ? (
        <p className="muted">No violations found.</p>
      ) : (
        <div className="violation-list">
          {violations.map((violation) => (
            <article className={`violation ${violation.severity}`} key={violation.id}>
              <div>
                <p className="eyebrow">{violation.severity}</p>
                <h3>{violation.rule_key}</h3>
                <p>{violation.message}</p>
              </div>
              {violation.suggested_fix_types.length > 0 ? (
                <div className="fix-actions">
                  {violation.suggested_fix_types.map((fixType) => (
                    <button
                      className="secondary-button"
                      key={fixType}
                      onClick={() => onApplyFix?.(violation.id, fixType)}
                      type="button"
                    >
                      {fixType}
                    </button>
                  ))}
                </div>
              ) : null}
            </article>
          ))}
        </div>
      )}
    </div>
  );
}

