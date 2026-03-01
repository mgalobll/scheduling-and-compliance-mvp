import { useEffect, useState } from "react";
import type { EmployeeRead } from "@scheduler/shared";
import { api } from "../lib/api";
import { useWorkspace } from "../lib/workspace";

export function DashboardPage() {
  const {
    isLoading,
    organizations,
    locations,
    selectedOrgId,
    selectedLocationId,
    refreshWorkspace,
  } = useWorkspace();
  const [employees, setEmployees] = useState<EmployeeRead[]>([]);
  const [orgName, setOrgName] = useState("");
  const [locationName, setLocationName] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!selectedLocationId) {
      setEmployees([]);
      return;
    }
    api
      .listEmployees(selectedLocationId)
      .then(setEmployees)
      .catch((nextError) =>
        setError(nextError instanceof Error ? nextError.message : "Unable to load employees."),
      );
  }, [selectedLocationId]);

  async function handleCreateOrganization() {
    setError(null);
    const organization = await api.createOrg({ name: orgName });
    setMessage(`Created organization: ${organization.name}`);
    setOrgName("");
    await refreshWorkspace();
  }

  async function handleCreateLocation() {
    if (!selectedOrgId) {
      setError("Create or select an organization first.");
      return;
    }
    setError(null);
    const location = await api.createLocation(selectedOrgId, {
      name: locationName,
      timezone: "America/New_York",
    });
    await Promise.allSettled([
      api.createRole(selectedOrgId, { name: "Cashier" }),
      api.createRole(selectedOrgId, { name: "Stock" }),
    ]);
    await api.replaceRules(location.id, {
      rules: [
        { rule_key: "MIN_REST_HOURS", config: { hours: 10 } },
        { rule_key: "MAX_HOURS_PER_WEEK", config: { hours: 40 } },
        { rule_key: "MEAL_BREAK_AFTER_HOURS", config: { hours: 6 } },
        { rule_key: "OVERLAPPING_SHIFTS", config: {} },
      ],
    });
    setMessage(`Created location: ${location.name}`);
    setLocationName("");
    await refreshWorkspace();
  }

  return (
    <div className="page-stack">
      <section className="hero">
        <div>
          <p className="eyebrow">Operations</p>
          <h1>Weekly scheduling and compliance at one location.</h1>
        </div>
        <p>
          Create weeks, generate a draft schedule, validate policy rules, and publish
          when errors are resolved.
        </p>
      </section>
      {message ? <div className="flash-message">{message}</div> : null}
      {error ? <div className="error-banner">{error}</div> : null}
      <section className="stats-grid">
        <article className="panel stat-card">
          <span>Active employees</span>
          <strong>{employees.filter((employee) => employee.is_active).length}</strong>
        </article>
        <article className="panel stat-card">
          <span>Organizations</span>
          <strong>{organizations.length}</strong>
        </article>
        <article className="panel stat-card">
          <span>Locations</span>
          <strong>{locations.length}</strong>
        </article>
      </section>
      <section className="content-grid">
        <article className="panel">
          <div className="panel-header">
            <h2>Create organization</h2>
          </div>
          <div className="form-grid">
            <label className="field">
              <span>Name</span>
              <input onChange={(event) => setOrgName(event.target.value)} value={orgName} />
            </label>
            <button
              className="primary-button"
              disabled={isLoading || !orgName.trim()}
              onClick={() => void handleCreateOrganization()}
              type="button"
            >
              Create organization
            </button>
          </div>
        </article>
        <article className="panel">
          <div className="panel-header">
            <h2>Create location</h2>
          </div>
          <div className="form-grid">
            <label className="field">
              <span>Name</span>
              <input
                onChange={(event) => setLocationName(event.target.value)}
                value={locationName}
              />
            </label>
            <button
              className="primary-button"
              disabled={isLoading || !selectedOrgId || !locationName.trim()}
              onClick={() => void handleCreateLocation()}
              type="button"
            >
              Create location
            </button>
          </div>
        </article>
      </section>
    </div>
  );
}
