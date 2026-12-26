import { Plugin } from "@opencode/plugin"
import { readFile, writeFile, mkdir } from "node:fs/promises"
import { join } from "node:path"
import { decide } from "./guard.js"

// Phase guard. Writes .exercise/guard-health.json on setup so doctor/status
// can distinguish "plugin loaded" from prompt-only operation. Any state or
// decision error fails closed for edit/shell.
export default Plugin.define({
  id: "exercise-guard",
  async setup(ctx) {
    const root = ctx.location.directory
    try {
      await mkdir(join(root, ".exercise"), { recursive: true })
      await writeFile(join(root, ".exercise/guard-health.json"), JSON.stringify({
        plugin: "exercise-guard", loaded_at: new Date().toISOString(), root,
      }, null, 2) + "\n")
    } catch {}
    await ctx.permission.hook("evaluate", async (event) => {
      try {
        let state = {}
        try {
          state = JSON.parse(await readFile(join(root, ".exercise/state.json"), "utf8"))
        } catch {
          state = { phase: "research" }
        }
        const verdict = decide(state, event, { root })
        if (verdict) {
          event.effect = verdict.effect
          if (verdict.message) event.message = verdict.message
        }
      } catch (error) {
        if (event.action === "edit" || event.action === "shell") {
          event.effect = "deny"
          event.message = `exercise-guard failed closed: ${error?.message || error}`
        }
      }
    })
  },
})
