import { useEffect, useState } from "react";
import type { ScheduleWeekDetail } from "@scheduler/shared";
import { ScheduleGrid } from "../components/ScheduleGrid";
import { ViolationPanel } from "../components/ViolationPanel";
import { api } from "../lib/api";
import { useWorkspace } from "../lib/workspace";

export function SchedulePage() {
  const { selectedLocationId } = useWorkspace();
  const [week, setWeek] = useState<ScheduleWeekDetail | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const monday = getCurrentMonday();

  async function loadWeek() {
    if (!selectedLocationId) {
      setWeek(null);
      return;
    }
    const createdWeek = await api.createWeek(selectedLocationId, monday);
    const detail = await api.getWeek(createdWeek.id);
    setWeek(detail);
  }

  useEffect(() => {
    void loadWeek().catch((nextError) =>
      setError(nextError instanceof Error ? nextError.message : "Unable to load schedule."),
    );
  }, [selectedLocationId]);

  async function handleGenerate() {
    if (!week) {
      return;
    }
    await api.generateWeek(week.id);
    setMessage("Draft schedule generated.");
    await loadWeek();
  }

  async function handleValidate() {
    if (!week) {
      return;
    }
    await api.validateWeek(week.id);
    setMessage("Schedule validated.");
    await loadWeek();
  }

  async function handlePublish() {
    if (!week) {
      return;
    }
    try {
      await api.publishWeek(week.id);
      setMessage("Week published.");
      await loadWeek();
    } catch (nextError) {
      setError(nextError instanceof Error ? nextError.message : "Unable to publish.");
    }
  }

  async function handleApplyFix(violationId: string, fixType: string) {
    if (!week) {
      return;
    }
    await api.applyFix(week.id, { violation_id: violationId, fix_type: fixType });
    setMessage(`Applied fix: ${fixType}`);
    await loadWeek();
  }

  return (
    <div className="page-stack">
      <section className="toolbar panel">
        <div>
          <p className="eyebrow">Week of {formatWeekLabel(monday)}</p>
          <h1>Schedule</h1>
        </div>
        <div className="toolbar-actions">
          <button className="secondary-button" onClick={() => void handleGenerate()} type="button">
            Generate
          </button>
          <button className="secondary-button" onClick={() => void handleValidate()} type="button">
            Validate
          </button>
          <button className="primary-button" onClick={() => void handlePublish()} type="button">
            Publish
          </button>
        </div>
      </section>
      {message ? <div className="flash-message">{message}</div> : null}
      {error ? <div className="error-banner">{error}</div> : null}
      <div className="content-grid">
        <ScheduleGrid
          shifts={week?.shifts ?? []}
          onShiftClick={(shift) => setMessage(`Editing ${shift.role_name} shift`)}
        />
        <ViolationPanel
          violations={week?.violations ?? []}
          onApplyFix={(violationId, fixType) => void handleApplyFix(violationId, fixType)}
        />
      </div>
    </div>
  );
}

function getCurrentMonday() {
  const current = new Date();
  const day = current.getDay();
  const offset = day === 0 ? -6 : 1 - day;
  current.setDate(current.getDate() + offset);
  return current.toISOString().slice(0, 10);
}

function formatWeekLabel(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
  }).format(new Date(`${value}T00:00:00`));
}
