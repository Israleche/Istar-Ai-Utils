import { Plugin } from "@opencode/plugin"
import { IstarControl } from "./rpc.js"
import { readStatus, type ControlStatus } from "./status.js"

const POLL_INTERVAL_MS = 2000

/** Everything an `updated` subscriber can observe, including the time-based stale flag. */
function signature(status: ControlStatus): string {
  return `${status.state}:${status.stale}:${status.action ?? ""}:${status.title ?? ""}`
}

/**
 * Server part of the Istar-Control companion surfaces.
 *
 * It reads the local status file published by the Istar-Control MCP server and
 * exposes it read-only over plugin RPC. It opens no network port, injects no
 * input and cannot grant or revoke authority: the MCP server remains the only
 * place where actions are performed.
 */
export default Plugin.define({
  id: "opencode-istar-control-panel",
  async setup(ctx) {
    let previous = signature(readStatus())

    const registration = await ctx.rpc.register(IstarControl, {
      status: async () => readStatus(),
    })

    const timer = setInterval(() => {
      const status = readStatus()
      const current = signature(status)
      if (current === previous) return
      previous = current
      void registration.events
        .emit("updated", {
          state: status.state,
          action: status.action,
          title: status.title,
        })
        .catch(() => {
          // Event delivery is best effort; clients resynchronise on demand.
        })
    }, POLL_INTERVAL_MS)
    // The plugin must not keep the server process alive on its own.
    timer.unref()

    return async () => {
      clearInterval(timer)
      await registration.dispose()
    }
  },
})
