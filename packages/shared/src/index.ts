import { z } from "zod";

export const employeeInputSchema = z.object({
  full_name: z.string().min(1),
  email: z.string().email().nullable().optional(),
  phone: z.string().nullable().optional(),
  is_active: z.boolean().default(true),
  max_hours_per_week: z.number().int().nullable().optional(),
});

export const employeeReadSchema = employeeInputSchema.extend({
  id: z.string().uuid(),
  org_id: z.string().uuid(),
  location_id: z.string().uuid(),
  role_ids: z.array(z.string().uuid()).default([]),
  created_at: z.string(),
  updated_at: z.string(),
});

export const locationInputSchema = z.object({
  name: z.string().min(1),
  timezone: z.string().default("America/New_York"),
});

export const organizationReadSchema = z.object({
  id: z.string().uuid(),
  name: z.string(),
  created_at: z.string(),
  updated_at: z.string(),
});

export const locationReadSchema = locationInputSchema.extend({
  id: z.string().uuid(),
  org_id: z.string().uuid(),
  created_at: z.string(),
  updated_at: z.string(),
});

export const roleInputSchema = z.object({
  name: z.string().min(1),
});

export const roleReadSchema = roleInputSchema.extend({
  id: z.string().uuid(),
  org_id: z.string().uuid(),
  created_at: z.string(),
  updated_at: z.string(),
});

export const availabilityInputSchema = z.object({
  day_of_week: z.number().int().min(0).max(6),
  start_time: z.string(),
  end_time: z.string(),
  preference: z.enum(["available", "preferred", "unavailable"]),
});

export const employeeRoleAssignmentSchema = z.object({
  role_ids: z.array(z.string().uuid()).default([]),
});

export const coverageTargetInputSchema = z.object({
  role_id: z.string().uuid(),
  day_of_week: z.number().int().min(0).max(6),
  start_time: z.string(),
  end_time: z.string(),
  required_headcount: z.number().int().min(1),
});

export const complianceRuleInputSchema = z.object({
  rule_key: z.enum([
    "MIN_REST_HOURS",
    "MAX_HOURS_PER_WEEK",
    "MEAL_BREAK_AFTER_HOURS",
    "OVERLAPPING_SHIFTS",
  ]),
  config: z.record(z.unknown()),
});

export const replaceRulesInputSchema = z.object({
  rules: z.array(complianceRuleInputSchema),
});

export const shiftInputSchema = z.object({
  role_id: z.string().uuid(),
  employee_id: z.string().uuid().nullable().optional(),
  start_dt: z.string().datetime(),
  end_dt: z.string().datetime(),
  notes: z.string().nullable().optional(),
});

export const shiftRecordSchema = shiftInputSchema.extend({
  id: z.string(),
  week_id: z.string(),
  role_name: z.string().optional().default(""),
  employee_name: z.string().nullable().optional(),
});

export const violationRecordSchema = z.object({
  id: z.string(),
  week_id: z.string(),
  severity: z.enum(["error", "warning"]),
  rule_key: z.string(),
  employee_id: z.string().nullable(),
  shift_ids: z.array(z.string()),
  message: z.string(),
  details: z.record(z.unknown()),
  suggested_fix_types: z.array(z.string()).default([]),
});

export const scheduleWeekDetailSchema = z.object({
  id: z.string(),
  location_id: z.string(),
  week_start: z.string(),
  status: z.enum(["draft", "published"]),
  shifts: z.array(shiftRecordSchema),
  violations: z.array(violationRecordSchema),
});

export const validateResponseSchema = z.object({
  violations: z.array(violationRecordSchema),
});

export const publishResultSchema = z.object({
  status: z.enum(["draft", "published"]),
  violations: z.array(violationRecordSchema),
});

export const schedulingWeekReadSchema = z.object({
  id: z.string().uuid(),
  location_id: z.string().uuid(),
  week_start: z.string(),
  status: z.enum(["draft", "published"]),
  created_by: z.string().uuid(),
  created_at: z.string(),
  updated_at: z.string(),
});

export type EmployeeInput = z.infer<typeof employeeInputSchema>;
export type EmployeeRead = z.infer<typeof employeeReadSchema>;
export type LocationInput = z.infer<typeof locationInputSchema>;
export type OrganizationRead = z.infer<typeof organizationReadSchema>;
export type LocationRead = z.infer<typeof locationReadSchema>;
export type RoleInput = z.infer<typeof roleInputSchema>;
export type RoleRead = z.infer<typeof roleReadSchema>;
export type EmployeeAvailabilityInput = z.infer<typeof availabilityInputSchema>;
export type EmployeeRoleAssignmentInput = z.infer<typeof employeeRoleAssignmentSchema>;
export type CoverageTargetInput = z.infer<typeof coverageTargetInputSchema>;
export type ReplaceRulesInput = z.infer<typeof replaceRulesInputSchema>;
export type ShiftInput = z.infer<typeof shiftInputSchema>;
export type ShiftRecord = z.infer<typeof shiftRecordSchema>;
export type ViolationRecord = z.infer<typeof violationRecordSchema>;
export type ScheduleWeekDetail = z.infer<typeof scheduleWeekDetailSchema>;
export type SchedulingWeekRead = z.infer<typeof schedulingWeekReadSchema>;
export type ValidateResponse = z.infer<typeof validateResponseSchema>;
export type PublishResult = z.infer<typeof publishResultSchema>;
