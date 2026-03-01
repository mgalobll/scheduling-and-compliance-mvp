import { render, screen } from "@testing-library/react";
import { ScheduleGrid } from "../ScheduleGrid";

describe("ScheduleGrid", () => {
  it("renders shift cards", () => {
    render(
      <ScheduleGrid
        shifts={[
          {
            id: "shift-1",
            week_id: "week-1",
            role_id: "role-1",
            role_name: "Cashier",
            employee_id: "employee-1",
            employee_name: "Jordan Lee",
            start_dt: "2026-03-02T14:00:00.000Z",
            end_dt: "2026-03-02T22:00:00.000Z",
            notes: null,
          },
        ]}
      />,
    );

    expect(screen.getByText("Cashier")).toBeInTheDocument();
    expect(screen.getByText("Jordan Lee")).toBeInTheDocument();
  });
});

