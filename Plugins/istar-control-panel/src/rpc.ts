import { Rpc } from "@opencode/plugin/rpc"

/**
 * Read-only view of the local Istar-Control activity status.
 *
 * The contract deliberately exposes no method that injects input, approves an
 * action or grants authority. It is an observer, not a control surface.
 */
const statusOutput = {
  type: "object",
  properties: {
    server: { type: "string", maxLength: 64 },
    state: {
      type: "string",
      enum: ["active", "completed", "failed", "idle", "unknown"],
    },
    action: { type: ["string", "null"], maxLength: 32 },
    operation: { type: ["string", "null"], maxLength: 32 },
    hwnd: { type: ["integer", "null"], minimum: 1 },
    title: { type: ["string", "null"], maxLength: 200 },
    updated_at: { type: ["number", "null"], minimum: 0 },
    pid: { type: ["integer", "null"], minimum: 1 },
    age_seconds: { type: ["number", "null"], minimum: 0 },
    stale: { type: "boolean" },
  },
  required: [
    "server",
    "state",
    "action",
    "operation",
    "hwnd",
    "title",
    "updated_at",
    "pid",
    "age_seconds",
    "stale",
  ],
  additionalProperties: false,
} as const

const statusInput = {
  type: "object",
  properties: {},
  additionalProperties: false,
} as const

const updatedEvent = {
  type: "object",
  properties: {
    state: { type: "string", enum: ["active", "completed", "failed", "idle", "unknown"] },
    action: { type: ["string", "null"], maxLength: 32 },
    title: { type: ["string", "null"], maxLength: 200 },
  },
  required: ["state", "action", "title"],
  additionalProperties: false,
} as const

export const IstarControl = Rpc.define({
  id: "istar-control",
  methods: {
    status: {
      input: statusInput,
      output: statusOutput,
    },
  },
  events: {
    updated: {
      schema: updatedEvent,
    },
  },
})
