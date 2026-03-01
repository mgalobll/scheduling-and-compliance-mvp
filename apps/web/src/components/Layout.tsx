import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../lib/auth";
import { useWorkspace } from "../lib/workspace";

const links = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/employees", label: "Employees" },
  { to: "/rules", label: "Rules" },
  { to: "/schedule", label: "Schedule" },
];

export function Layout() {
  const { session, signOut } = useAuth();
  const {
    organizations,
    locations,
    selectedOrgId,
    selectedLocationId,
    setSelectedOrgId,
    setSelectedLocationId,
  } = useWorkspace();

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <p className="eyebrow">Shift Scheduling</p>
          <h1>Manager Console</h1>
        </div>
        <nav>
          {links.map((link) => (
            <NavLink
              className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
              key={link.to}
              to={link.to}
            >
              {link.label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="main-content">
        <header className="panel topbar">
          <div className="selectors">
            <label className="field">
              <span>Organization</span>
              <select
                onChange={(event) => void setSelectedOrgId(event.target.value)}
                value={selectedOrgId ?? ""}
              >
                <option value="">Select organization</option>
                {organizations.map((org) => (
                  <option key={org.id} value={org.id}>
                    {org.name}
                  </option>
                ))}
              </select>
            </label>
            <label className="field">
              <span>Location</span>
              <select
                onChange={(event) => setSelectedLocationId(event.target.value)}
                value={selectedLocationId ?? ""}
              >
                <option value="">Select location</option>
                {locations.map((location) => (
                  <option key={location.id} value={location.id}>
                    {location.name}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <div className="session-chip">
            <span>{session?.user.email}</span>
            <button className="secondary-button" onClick={() => void signOut()} type="button">
              Sign out
            </button>
          </div>
        </header>
        <Outlet />
        <footer className="footer-note">
          This tool does not constitute legal advice.
        </footer>
      </main>
    </div>
  );
}
