import { z } from "zod";

export const presets = {
  gentle: { label: "Khởi động", focus: 15, rest: 5 },
  standard: { label: "Cân bằng", focus: 25, rest: 5 },
  deep: { label: "Tập trung lâu", focus: 40, rest: 10 },
} as const;
const preset = z.enum(["gentle", "standard", "deep"]);
const mode = z.enum(["warm", "neutral", "cool"]);
const count = z.number().int().nonnegative();
const schedule = z.object({ preset, rounds: z.number().int().min(1).max(4) });
const voiceStyle = z.enum(["male", "female"]);
const profileSettings = z.strictObject({
  childName: z.string().trim().max(60), voice: voiceStyle, speed: z.number().int().min(70).max(140),
});
const reminderSettings = z.strictObject({
  posture_bad_seconds: z.number().int().min(5).max(120),
  phone_seconds: z.number().int().min(3).max(120),
  alert_gap_s: z.number().int().min(5).max(300),
  calibrate_on_study_start: z.boolean(),
});
const studyLightSettings = z.strictObject({
  study_mode: mode, study_brightness: z.number().int().min(1).max(100),
  study_light_on_start: z.boolean(), auto_light: z.boolean(),
});
const funSettings = z.strictObject({
  daily_limit_min: z.number().int().min(0).max(600),
  volume: z.number().int().min(0).max(100),
  allow_in_study: z.boolean(),
});
export const preferences = z.discriminatedUnion("group", [
  z.object({ group: z.literal("profile"), changes: profileSettings.partial() }),
  z.object({ group: z.literal("rules"), changes: reminderSettings.partial() }),
  z.object({ group: z.literal("lamp"), changes: studyLightSettings.partial() }),
  z.object({ group: z.literal("fun"), changes: funSettings.partial() }),
]).refine(({ changes }) => Object.keys(changes).length > 0);
export type Preferences = z.infer<typeof preferences>;
export type SettingsGroup = Preferences["group"];
const lampFields = z.object({
  power: z.boolean().optional(),
  brightness: z.number().int().min(1).max(100).optional(),
  mode: mode.optional(),
}).refine((value) => Object.keys(value).length > 0);
export const commandBody = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal("lamp"), value: lampFields }),
  z.object({ kind: z.literal("study"), value: z.boolean() }),
  z.object({ kind: z.literal("schedule"), value: schedule }),
  z.object({ kind: z.literal("profile"), value: z.string().trim().max(60) }),
  z.object({ kind: z.literal("voice"), value: voiceStyle }),
  z.object({ kind: z.literal("preferences"), value: preferences }),
  z.object({ kind: z.literal("message"), value: z.string().trim().min(1).max(160) }),
]);
export const commandRequest = z.object({ id: z.uuid(), body: commandBody });
export const snapshot = z.object({
  lamp: z.object({
    connected: z.boolean(), power: z.boolean(), brightness: z.number().int().min(0).max(100),
    mode, estimated: z.boolean(), simulated: z.boolean(),
  }),
  camera: z.boolean(), microphone: z.boolean(), ai: z.boolean(),
  study: z.object({
    plan: schedule,
    phase: z.enum(["idle", "focus", "rest"]),
    round: count, totalRounds: count,
    endsAt: z.number().nonnegative().nullable(),
    sampledAt: z.number().nonnegative(),
  }),
  settings: z.object({
    childName: z.string().max(60), voice: voiceStyle, speed: profileSettings.shape.speed.optional(),
    rules: reminderSettings.extend({
      posture_bad_seconds: count, phone_seconds: count, alert_gap_s: count,
    }).optional(),
    lamp: studyLightSettings.optional(),
    fun: funSettings.optional(),
  }),
  days: z.array(z.object({
    date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
    minutes: count, posture: count, phone: count,
  })).max(7),
  activity: z.array(z.object({
    at: z.number().nonnegative(),
    kind: z.enum(["study_start", "study_end", "pomodoro_rest", "pomodoro_focus", "posture", "phone"]),
  })).max(20),
});
export const syncRequest = z.object({
  snapshot,
  ack: z.object({ id: z.uuid(), ok: z.boolean(), message: z.string().max(180) }).nullable(),
});
export type Snapshot = z.infer<typeof snapshot>;
export type Command = z.infer<typeof commandBody>;
export type Plan = z.infer<typeof schedule>;
export type CommandStatus = "pending" | "sent" | "done" | "failed" | "expired" | "unknown";
export type Dashboard = {
  snapshot: Snapshot | null;
  lastSeen: string | null;
  online: boolean;
  commands: { id: string; status: CommandStatus; message: string | null }[];
};
