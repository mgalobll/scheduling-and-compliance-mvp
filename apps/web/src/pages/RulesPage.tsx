import { useEffect, useState } from "react";
import type { ReplaceRulesInput } from "@scheduler/shared";
import { api } from "../lib/api";
import { useWorkspace } from "../lib/workspace";

const defaultRules: ReplaceRulesInput = {
  rules: [
    { rule_key: "MIN_REST_HOURS", config: { hours: 10 } },
    { rule_key: "MAX_HOURS_PER_WEEK", config: { hours: 40 } },
    { rule_key: "MEAL_BREAK_AFTER_HOURS", config: { hours: 6 } },
    { rule_key: "OVERLAPPING_SHIFTS", config: {} },
  ],
};

export function RulesPage() {
  const { selectedLocationId } = useWorkspace();
  const [rules, setRules] = useState<ReplaceRulesInput>(defaultRules);
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    if (!selectedLocationId) {
      return;
    }
    api.listRules(selectedLocationId).then((nextRules) => {
      if (nextRules.length === 0) {
        setRules(defaultRules);
        return;
      }
      setRules({ rules: nextRules });
    });
  }, [selectedLocationId]);

  async function saveRules() {
    if (!selectedLocationId) {
      return;
    }
    await api.replaceRules(selectedLocationId, rules);
    setMessage("Rules saved.");
  }

  return (
    <div className="page-stack">
      <section className="panel">
        <div className="panel-header">
          <h1>Rules</h1>
        </div>
        <div className="form-grid">
          {rules.rules.map((rule, index) => (
            <label className="field" key={rule.rule_key}>
              <span>{rule.rule_key}</span>
              <input
                disabled={rule.rule_key === "OVERLAPPING_SHIFTS"}
                onChange={(event) => {
                  const value = Number(event.target.value);
                  setRules((current) => ({
                    rules: current.rules.map((item, itemIndex) =>
                      itemIndex === index ? { ...item, config: { hours: value } } : item,
                    ),
                  }));
                }}
                type="number"
                value={Number(rule.config.hours ?? 0)}
              />
            </label>
          ))}
          <button className="primary-button" onClick={() => void saveRules()} type="button">
            Save rules
          </button>
          {message ? <p className="muted">{message}</p> : null}
        </div>
      </section>
    </div>
  );
}
