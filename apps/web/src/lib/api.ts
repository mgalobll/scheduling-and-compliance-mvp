import type {
  CoverageTargetInput,
  EmployeeAvailabilityInput,
  EmployeeInput,
  EmployeeRead,
  EmployeeRoleAssignmentInput,
  LocationInput,
  LocationRead,
  OrganizationRead,
  PublishResult,
  ReplaceRulesInput,
  RoleInput,
  RoleRead,
  ScheduleWeekDetail,
  SchedulingWeekRead,
  ShiftInput,
  ViolationRecord,
  ValidateResponse,
} from "@scheduler/shared";
import { supabase } from "./supabase";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const {
    data: { session },
  } = await supabase.auth.getSession();

  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(session?.access_token ? { Authorization: `Bearer ${session.access_token}` } : {}),
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    throw new Error(payload?.error?.message ?? "Request failed");
  }

  return response.json() as Promise<T>;
}

export const api = {
  listOrgs: () => request<OrganizationRead[]>("/orgs"),
  createOrg: (body: { name: string }) =>
    request<OrganizationRead>("/orgs", { method: "POST", body: JSON.stringify(body) }),
  listLocations: (orgId: string) => request<LocationRead[]>(`/orgs/${orgId}/locations`),
  createLocation: (orgId: string, body: LocationInput) =>
    request<LocationRead>(`/orgs/${orgId}/locations`, {
      method: "POST",
      body: JSON.stringify(body),
    }),
  listEmployees: (locationId: string) => request<EmployeeRead[]>(`/locations/${locationId}/employees`),
  createEmployee: (locationId: string, body: EmployeeInput) =>
    request<EmployeeRead>(`/locations/${locationId}/employees`, {
      method: "POST",
      body: JSON.stringify(body),
    }),
  updateEmployee: (employeeId: string, body: EmployeeInput) =>
    request<EmployeeRead>(`/employees/${employeeId}`, {
      method: "PUT",
      body: JSON.stringify(body),
    }),
  deleteEmployee: (employeeId: string) => request(`/employees/${employeeId}`, { method: "DELETE" }),
  getAvailability: (employeeId: string) => request(`/employees/${employeeId}/availability`),
  replaceAvailability: (employeeId: string, body: EmployeeAvailabilityInput[]) =>
    request(`/employees/${employeeId}/availability`, {
      method: "PUT",
      body: JSON.stringify(body),
    }),
  listRoles: (orgId: string) => request<RoleRead[]>(`/orgs/${orgId}/roles`),
  createRole: (orgId: string, body: RoleInput) =>
    request<RoleRead>(`/orgs/${orgId}/roles`, { method: "POST", body: JSON.stringify(body) }),
  replaceEmployeeRoles: (employeeId: string, body: EmployeeRoleAssignmentInput) =>
    request(`/employees/${employeeId}/roles`, {
      method: "PUT",
      body: JSON.stringify(body),
    }),
  listCoverageTargets: (locationId: string) =>
    request<CoverageTargetInput[]>(`/locations/${locationId}/coverage-targets`),
  replaceCoverageTargets: (locationId: string, body: CoverageTargetInput[]) =>
    request(`/locations/${locationId}/coverage-targets`, {
      method: "PUT",
      body: JSON.stringify(body),
    }),
  listRules: (locationId: string) =>
    request<ReplaceRulesInput["rules"]>(`/locations/${locationId}/rules`),
  replaceRules: (locationId: string, body: ReplaceRulesInput) =>
    request(`/locations/${locationId}/rules`, {
      method: "PUT",
      body: JSON.stringify(body),
    }),
  createWeek: (locationId: string, weekStart: string) =>
    request<SchedulingWeekRead>(`/locations/${locationId}/weeks`, {
      method: "POST",
      body: JSON.stringify({ week_start: weekStart }),
    }),
  getWeek: (weekId: string) => request<ScheduleWeekDetail>(`/weeks/${weekId}`),
  getShifts: (weekId: string) => request<ScheduleWeekDetail["shifts"]>(`/weeks/${weekId}/shifts`),
  createShift: (weekId: string, body: ShiftInput) =>
    request(`/weeks/${weekId}/shifts`, { method: "POST", body: JSON.stringify(body) }),
  updateShift: (shiftId: string, body: ShiftInput) =>
    request(`/shifts/${shiftId}`, { method: "PUT", body: JSON.stringify(body) }),
  deleteShift: (shiftId: string) => request(`/shifts/${shiftId}`, { method: "DELETE" }),
  generateWeek: (weekId: string) => request(`/weeks/${weekId}/generate`, { method: "POST" }),
  validateWeek: (weekId: string) =>
    request<ValidateResponse>(`/weeks/${weekId}/validate`, { method: "POST" }),
  publishWeek: (weekId: string) =>
    request<PublishResult>(`/weeks/${weekId}/publish`, { method: "POST" }),
  getViolations: (weekId: string) => request<ViolationRecord[]>(`/weeks/${weekId}/violations`),
  applyFix: (weekId: string, body: { violation_id: string; fix_type: string }) =>
    request(`/weeks/${weekId}/apply-fix`, {
      method: "POST",
      body: JSON.stringify(body),
    }),
};
