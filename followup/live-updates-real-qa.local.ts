import { mkdir, writeFile, appendFile } from "node:fs/promises";
import { createServer } from "node:http";
import pino from "pino";
import { createTestPaseoDaemon } from "./test-utils/paseo-daemon.js";
import { DaemonClient } from "./test-utils/daemon-client.js";
import { CodexAppServerAgentClient } from "./agent/providers/codex-app-server-agent.js";

const qa = "/tmp/paseo-live-updates-qa/followup/real";
await mkdir(`${qa}/workspace`, { recursive: true });
const provider = new CodexAppServerAgentClient(pino({ level: "silent" }));
const daemon = await createTestPaseoDaemon({
  listen: "127.0.0.1",
  listenPort: 0,
  paseoHomeRoot: `${qa}/home`,
  agentClients: { codex: provider },
});
const client = new DaemonClient({ url: `ws://127.0.0.1:${daemon.port}/ws`, appVersion: "0.18.2" });
await client.connect();
await client.fetchAgents({ subscribe: {} });
const agent = await client.createAgent({
  provider: "codex",
  cwd: `${qa}/workspace`,
  title: "Real Codex island QA",
  modeId: "full-access",
});
client.subscribeRawMessages((message) => {
  if (message.type === "agent_status" && message.payload.agentId === agent.id) {
    const a = message.payload.info;
    void appendFile(
      `${qa}/states.jsonl`,
      JSON.stringify({
        time: new Date().toISOString(),
        status: a.status,
        attentionReason: a.attentionReason,
        pendingPermissions: a.pendingPermissions.length,
      }) + "\n",
    );
  }
});
const control = createServer(async (req, res) => {
  try {
    if (req.url === "/run")
      await client.sendMessage(
        agent.id,
        "This is a Live Updates integration check. Execute `sleep 45` once in this empty test workspace, then reply exactly LIVE_UPDATES_OK. Do not read or write other files.",
      );
    const result = await client.fetchAgent({ agentId: agent.id });
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify(result));
  } catch (error) {
    res.statusCode = 500;
    res.end(String(error));
  }
});
await new Promise<void>((r) => control.listen(0, "127.0.0.1", r));
await writeFile(
  `${qa}/state.json`,
  JSON.stringify(
    {
      port: daemon.port,
      controlPort: (control.address() as { port: number }).port,
      pid: process.pid,
      serverId: daemon.daemon.getServerId(),
      agents: { real: agent.id },
    },
    null,
    2,
  ),
);
console.log("Real QA ready", daemon.port);
let closing = false;
async function close() {
  if (closing) return;
  closing = true;
  control.close();
  await client.close();
  await daemon.close();
  process.exit(0);
}
process.on("SIGTERM", () => void close());
process.on("SIGINT", () => void close());
