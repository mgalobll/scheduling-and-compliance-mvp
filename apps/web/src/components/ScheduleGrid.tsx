import type { ShiftRecord } from "@scheduler/shared";

type ScheduleGridProps = {
  shifts: ShiftRecord[];
  onShiftClick?: (shift: ShiftRecord) => void;
};

const weekdays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export function ScheduleGrid({ shifts, onShiftClick }: ScheduleGridProps) {
  return (
    <div className="panel">
      <div className="panel-header">
        <h2>Schedule Grid</h2>
      </div>
      <div className="grid">
        {weekdays.map((day, index) => {
          const dayShifts = shifts.filter(
            (shift) => new Date(shift.start_dt).getUTCDay() === ((index + 1) % 7),
          );
          return (
            <section className="day-column" key={day}>
              <h3>{day}</h3>
              {dayShifts.length === 0 ? (
                <p className="muted">No shifts</p>
              ) : (
                dayShifts.map((shift) => (
                  <button
                    className="shift-card"
                    key={shift.id}
                    onClick={() => onShiftClick?.(shift)}
                    type="button"
                  >
                    <strong>{shift.role_name}</strong>
                    <span>{shift.employee_name ?? "Unassigned"}</span>
                    <span>
                      {formatTime(shift.start_dt)} - {formatTime(shift.end_dt)}
                    </span>
                  </button>
                ))
              )}
            </section>
          );
        })}
      </div>
    </div>
  );
}

function formatTime(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    hour: "numeric",
    minute: "2-digit",
  }).format(new Date(value));
}

