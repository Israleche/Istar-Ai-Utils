import { createSignal, onMount } from "solid-js"
import { Command, Panel, Plugin, usePlugin } from "@opencode/plugin/gui"
import type { Command as CommandItem, PanelTab } from "@opencode/plugin/gui"
import { IstarOC } from "./rpc.ts"

function textOf(value: unknown): string {
  return (value as { text?: string } | null)?.text ?? ""
}

function MemoryView() {
  const ctx = usePlugin()
  const [digest, setDigest] = createSignal("Cargando memoria…")
  const [inbox, setInbox] = createSignal("")

  onMount(() => {
    void ctx.client.rpc(IstarOC).digest({}).then((result) => setDigest(textOf(result))).catch((error) => setDigest(String(error)))
    void ctx.client.rpc(IstarOC).inbox({}).then((result) => setInbox(textOf(result))).catch(() => setInbox(""))
  })

  return (
    <div style={{ padding: "12px", "font-size": "12px", overflow: "auto" }}>
      <h3>{ctx.t("panel.title")}</h3>
      <pre style={{ "white-space": "pre-wrap", margin: "0" }}>{digest()}</pre>
      <h4>{ctx.t("panel.inbox")}</h4>
      <pre style={{ "white-space": "pre-wrap", margin: "0" }}>{inbox() || ctx.t("panel.empty")}</pre>
    </div>
  )
}

const panelTab: PanelTab = {
  id: "memory",
  get title() {
    return "IstarMemory"
  },
  closable: "compact",
  fallback: true,
}

export default Plugin.define({
  i18n: {
    en: {
      "command.open": "Open IstarMemory",
      "panel.title": "Memory digest",
      "panel.inbox": "Inbox",
      "panel.empty": "Empty",
    },
    es: {
      "command.open": "Abrir IstarMemory",
      "panel.title": "Resumen de memoria",
      "panel.inbox": "Bandeja de entrada",
      "panel.empty": "Vacía",
    },
  },
  setup(ctx) {
    ctx.add(Command, (): CommandItem => ({
      id: "open-memory",
      title: ctx.t("command.open"),
      slash: { name: "memory" },
      run: () => {
        const session = ctx.sessions.current()
        if (session) ctx.layout.open(`${ctx.id}:memory`, session)
      },
    }))

    ctx.add(Panel, {
      id: "memory",
      region: "side",
      width: "narrow",
      list: (input) => (input.open.includes(`${ctx.id}:memory`) ? [panelTab] : []),
      render: () => <MemoryView />,
    })

  },
})
