import { render, screen } from "@testing-library/react";
import { ViolationPanel } from "../ViolationPanel";

describe("ViolationPanel", () => {
  it("renders violation message and fix actions", () => {
    render(
      <ViolationPanel
        violations={[
          {
            id: "violation-1",
            week_id: "week-1",
            severity: "warning",
            rule_key: "MEAL_BREAK_AFTER_HOURS",
            employee_id: "employee-1",
            shift_ids: ["shift-1"],
            message: "Shift exceeds configured meal-break threshold.",
            details: {},
            suggested_fix_types: ["shorten_shift"],
          },
        ]}
      />,
    );

    expect(screen.getByText("MEAL_BREAK_AFTER_HOURS")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "shorten_shift" })).toBeInTheDocument();
  });
});

