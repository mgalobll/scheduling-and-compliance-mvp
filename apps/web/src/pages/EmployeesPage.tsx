import { useEffect, useState } from "react";
import type { EmployeeRead, RoleRead } from "@scheduler/shared";
import { api } from "../lib/api";
import { useWorkspace } from "../lib/workspace";

export function EmployeesPage() {
  const { selectedLocationId, selectedOrgId } = useWorkspace();
  const [employees, setEmployees] = useState<EmployeeRead[]>([]);
  const [roles, setRoles] = useState<RoleRead[]>([]);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [maxHours, setMaxHours] = useState("40");
  const [selectedRoleId, setSelectedRoleId] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function loadEmployees() {
    if (!selectedLocationId) {
      setEmployees([]);
      return;
    }
    const nextEmployees = await api.listEmployees(selectedLocationId);
    setEmployees(nextEmployees);
  }

  useEffect(() => {
    void loadEmployees().catch((nextError) =>
      setError(nextError instanceof Error ? nextError.message : "Unable to load employees."),
    );
  }, [selectedLocationId]);

  useEffect(() => {
    if (!selectedOrgId) {
      setRoles([]);
      setSelectedRoleId("");
      return;
    }
    api
      .listRoles(selectedOrgId)
      .then((nextRoles) => {
        setRoles(nextRoles);
        setSelectedRoleId(nextRoles[0]?.id ?? "");
      })
      .catch((nextError) =>
        setError(nextError instanceof Error ? nextError.message : "Unable to load roles."),
      );
  }, [selectedOrgId]);

  async function handleCreateEmployee() {
    if (!selectedLocationId) {
      setError("Select a location first.");
      return;
    }
    setError(null);
    const employee = await api.createEmployee(selectedLocationId, {
      full_name: fullName,
      email: email || null,
      phone: null,
      is_active: true,
      max_hours_per_week: Number(maxHours) || null,
    });
    if (selectedRoleId) {
      await api.replaceEmployeeRoles(employee.id, { role_ids: [selectedRoleId] });
    }
    setFullName("");
    setEmail("");
    setMaxHours("40");
    await loadEmployees();
  }

  async function handleDeleteEmployee(employeeId: string) {
    await api.deleteEmployee(employeeId);
    await loadEmployees();
  }

  return (
    <div className="page-stack">
      <section className="panel">
        <div className="panel-header">
          <h1>Employees</h1>
        </div>
        <div className="form-grid compact-grid">
          <label className="field">
            <span>Full name</span>
            <input onChange={(event) => setFullName(event.target.value)} value={fullName} />
          </label>
          <label className="field">
            <span>Email</span>
            <input onChange={(event) => setEmail(event.target.value)} type="email" value={email} />
          </label>
          <label className="field">
            <span>Max hours</span>
            <input
              onChange={(event) => setMaxHours(event.target.value)}
              type="number"
              value={maxHours}
            />
          </label>
          <label className="field">
            <span>Role</span>
            <select
              onChange={(event) => setSelectedRoleId(event.target.value)}
              value={selectedRoleId}
            >
              <option value="">Unassigned</option>
              {roles.map((role) => (
                <option key={role.id} value={role.id}>
                  {role.name}
                </option>
              ))}
            </select>
          </label>
          <button
            className="primary-button"
            disabled={!selectedLocationId || !fullName.trim()}
            onClick={() => void handleCreateEmployee()}
            type="button"
          >
            Add employee
          </button>
        </div>
        {error ? <p className="error-text">{error}</p> : null}
      </section>
      <section className="panel">
        <div className="panel-header">
          <h2>Roster</h2>
          <span className="muted">{employees.length} employees</span>
        </div>
        <div className="table-list">
          {employees.map((employee) => (
            <article className="table-row" key={employee.id}>
              <div>
                <strong>{employee.full_name}</strong>
                <p className="muted">
                  {employee.email ?? "No email"} · {employee.max_hours_per_week ?? "No"} hour cap
                </p>
              </div>
              <button
                className="secondary-button"
                onClick={() => void handleDeleteEmployee(employee.id)}
                type="button"
              >
                Remove
              </button>
            </article>
          ))}
          {employees.length === 0 ? <p className="muted">No employees for this location yet.</p> : null}
        </div>
      </section>
    </div>
  );
}
