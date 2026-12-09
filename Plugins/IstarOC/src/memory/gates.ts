import { scanLiteralSecrets } from "../secret-guard.ts"
import type { Layer } from "./layers.ts"

export type GateResult = { ok: boolean; errors: string[] }

const TOPIC = /^[a-z0-9][a-z0-9-]{0,39}$/

export function assertTopic(topic: string): void {
  if (!TOPIC.test(topic)) throw new Error("topic must be lower-case kebab-case, max 40 characters")
  if (topic === "memory") throw new Error("topic memory is reserved for the memory index")
}

function checkContent(layer: string, topic: string, content: string): string[] {
  const errors: string[] = []
  if (layer !== "user" && layer !== "machine" && layer !== "project") errors.push("layer must be user, machine or project; session and task are never persisted")
  if (!TOPIC.test(topic)) errors.push("topic must be lower-case kebab-case, max 40 characters")
  if (topic === "memory") errors.push("topic memory is reserved for the memory index")
  const lines = content.split("\n").filter((line) => line.trim().length > 0)
  if (lines.length === 0) errors.push("content is empty")
  if (lines.length > 5) errors.push("content must be at most 5 non-empty lines")
  if (lines.some((line) => line.length > 200)) errors.push("each line must be at most 200 characters")
  if (/[\u0000-\u0009\u000b-\u001f\u007f-\u009f\u2028\u2029]/.test(content)) errors.push("content contains control characters")
  if (scanLiteralSecrets(content, "memory-write").length > 0) errors.push("content contains a possible literal credential")
  return errors
}

export function validateWrite(layer: string, topic: string, content: string): GateResult {
  const errors = checkContent(layer, topic, content)
  return { ok: errors.length === 0, errors }
}

export function validateCapture(layer: string, topic: string, content: string, why: string): GateResult {
  const errors = checkContent(layer, topic, content)
  if (why.trim().length < 8) errors.push("why must explain why the fact is durable (min 8 characters)")
  if (why.length > 200) errors.push("why must be at most 200 characters")
  if (/[\u0000-\u001f\u007f-\u009f\u2028\u2029]/.test(why)) errors.push("why contains control characters")
  if (scanLiteralSecrets(why, "memory-write").length > 0) errors.push("why contains a possible literal credential")
  return { ok: errors.length === 0, errors }
}

export function validatePromote(reason: string): GateResult {
  const errors: string[] = []
  if (reason.trim().length < 12) errors.push("reason must explain stability and usefulness (min 12 characters)")
  if (reason.length > 200) errors.push("reason must be at most 200 characters")
  if (/[\u0000-\u001f\u007f-\u009f\u2028\u2029]/.test(reason)) errors.push("reason contains control characters")
  if (scanLiteralSecrets(reason, "memory-write").length > 0) errors.push("reason contains a possible literal credential")
  return { ok: errors.length === 0, errors }
}
