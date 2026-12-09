import { Rpc } from "@opencode/plugin/rpc"

const emptyInput = { type: "object", properties: {}, additionalProperties: false } as const
const textOutput = {
  type: "object",
  properties: { text: { type: "string" } },
  required: ["text"],
  additionalProperties: false,
} as const

const queryInput = {
  type: "object",
  properties: { query: { type: "string" }, max: { type: "integer" } },
  required: ["query"],
  additionalProperties: false,
} as const

const topicInput = {
  type: "object",
  properties: { topic: { type: "string" } },
  required: ["topic"],
  additionalProperties: false,
} as const

const promoteInput = {
  type: "object",
  properties: { topic: { type: "string" }, reason: { type: "string" } },
  required: ["topic", "reason"],
  additionalProperties: false,
} as const

/** Read-mostly contract used by the Desktop memory manager panel. */
export const IstarOC = Rpc.define({
  id: "istaroc",
  methods: {
    status: { input: emptyInput, output: textOutput },
    digest: { input: emptyInput, output: textOutput },
    recall: { input: queryInput, output: textOutput },
    inbox: { input: emptyInput, output: textOutput },
    promote: { input: promoteInput, output: textOutput },
    discard: { input: topicInput, output: textOutput },
  },
  events: {},
})
