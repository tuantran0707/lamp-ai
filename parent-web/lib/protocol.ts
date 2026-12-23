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
export const studentFields = {
  age: "Tuổi", grade: "Lớp", interests: "Sở thích", favorite_subjects: "Môn yêu thích",
  hard_subjects: "Môn cần hỗ trợ", goals: "Mục tiêu học tập", personality: "Tính cách",
  support_style: "Cách động viên và trò chuyện", when_upset: "Cách hỗ trợ khi buồn hoặc căng thẳng",
  avoid_topics: "Chủ đề nên tránh", parent_notes: "Dặn dò thêm",
};
const studentProfile = z.partialRecord(z.enum(Object.keys(studentFields) as (keyof typeof studentFields)[]), z.string().trim().max(500));
export const timetable = z.array(z.object({
  day: z.number().int().min(0).max(6),
  time: z.string().regex(/^(?:[01]\d|2[0-3]):[0-5]\d$/),
  subject: z.string().trim().min(1).max(70),
})).max(32);
export const mediaKind = z.enum(["books", "music"]);
export const MEDIA_LIMIT = 3 * 1024 * 1024;
export const audioExtensions = [".mp3", ".ogg", ".oga", ".opus", ".flac", ".wav", ".m4a", ".aac"];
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
  z.object({ kind: z.literal("student"), value: studentProfile.refine((profile) => Object.keys(profile).length > 0) }),
  z.object({ kind: z.literal("timetable"), value: timetable }),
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
  student: studentProfile.optional(),
  timetable: timetable.optional(),
  library: z.array(z.object({
    id: z.string().max(100), kind: z.enum(["books", "music", "videos"]), title: z.string().max(140),
  })).max(60).optional(),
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
    sessions: count.optional(), conversations: count.optional(), postureQuality: count.max(100).nullable().optional(),
  })).max(7),
  activity: z.array(z.object({
    at: z.number().nonnegative(),
    kind: z.enum(["study_start", "study_end", "pomodoro_rest", "pomodoro_focus", "posture", "phone",
      "conversation", "timetable_question", "parent_message", "media", "game"]),
    detail: z.string().max(100).optional(),
  })).max(40),
});
export const syncRequest = z.object({
  snapshot,
  ack: z.object({ id: z.uuid(), ok: z.boolean(), message: z.string().max(180) }).nullable(),
});
export type Snapshot = z.infer<typeof snapshot>;
export type Command = z.infer<typeof commandBody>;
export type Plan = z.infer<typeof schedule>;
export type StudentProfile = z.infer<typeof studentProfile>;
export type TimetableEntry = z.infer<typeof timetable>[number];
export type CommandStatus = "pending" | "sent" | "done" | "failed" | "expired" | "unknown";
export const cameraNetwork = z.object({
  name: z.string().trim().min(1).max(64).regex(/^[^\x00-\x1f\x7f]+$/),
  ip: z.ipv4().refine(ip => /^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(ip)),
});
export type CameraNetwork = z.infer<typeof cameraNetwork>;
const networkList = z.array(cameraNetwork).max(24)
  .refine(list => new Set(list.map(item => item.name)).size === list.length);
export const cameraUpdate = z.object({ previous: networkList, networks: networkList });

export type Dashboard = {
  cameraNetworks: CameraNetwork[];
  cameraUrl?: string | null;
  snapshot: Snapshot | null;
  lastSeen: string | null;
  online: boolean;
  commands: { id: string; status: CommandStatus; message: string | null }[];
};
