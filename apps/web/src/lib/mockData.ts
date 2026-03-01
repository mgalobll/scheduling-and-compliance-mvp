import type { ShiftRecord, ViolationRecord } from "@scheduler/shared";

export const demoShifts: ShiftRecord[] = [
  {
    id: "shift-1",
    week_id: "demo-week",
    role_id: "role-cashier",
    role_name: "Cashier",
    employee_id: "emp-1",
    employee_name: "Jordan Lee",
    start_dt: "2026-03-02T14:00:00.000Z",
    end_dt: "2026-03-02T22:00:00.000Z",
    notes: null,
  },
  {
    id: "shift-2",
    week_id: "demo-week",
    role_id: "role-tech",
    role_name: "Stock",
    employee_id: "emp-2",
    employee_name: "Avery Kim",
    start_dt: "2026-03-03T17:00:00.000Z",
    end_dt: "2026-03-03T23:00:00.000Z",
    notes: null,
  },
];

export const demoViolations: ViolationRecord[] = [
  {
    id: "violation-1",
    week_id: "demo-week",
    severity: "warning",
    rule_key: "MEAL_BREAK_AFTER_HOURS",
    employee_id: "emp-1",
    shift_ids: ["shift-1"],
    message: "Shift exceeds configured meal-break threshold.",
    details: { threshold_hours: 6 },
    suggested_fix_types: ["shorten_shift"],
  },
];

