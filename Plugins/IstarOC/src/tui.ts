import { Plugin } from "@opencode/plugin/tui"
import { IstarOC } from "./rpc.ts"

function textOf(value: unknown): string {
  return (value as { text?: string } | null)?.text ?? ""
}

export default Plugin.define({
  id: "istaroc.cli",
  setup(context) {
    context.keymap.layer(() => ({
      mode: "global",
      commands: [
        {
          id: "istaroc.memory",
          title: "IstarMemory: resumen",
          group: "IstarOC",
          palette: true,
          slash: { name: "memory", aliases: ["istarmemory"] },
          run: async () => {
            try {
              const result = await context.client.rpc(IstarOC).digest({})
              await context.ui.dialog.alert({ title: "IstarMemory", message: textOf(result) || "memoria vacía" })
            } catch {
              context.ui.toast.show({ title: "IstarMemory", message: "No se pudo cargar la memoria", variant: "error" })
            }
          },
        },
      ],
    }))
  },
})
