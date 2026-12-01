import { mkdir, writeFile } from "node:fs/promises";
import { createServer } from "node:http";
import { createTestPaseoDaemon } from "./test-utils/paseo-daemon.js";
import { createTestAgentClients } from "./test-utils/fake-agent-client.js";
import { DaemonClient } from "./test-utils/daemon-client.js";

const qa = "/tmp/paseo-live-updates-qa/followup";
await mkdir(`${qa}/workspace-a`, { recursive: true });
await mkdir(`${qa}/workspace-b`, { recursive: true });
const holds = new Map<string, ReturnType<typeof Promise.withResolvers<void>>>();
const daemon = await createTestPaseoDaemon({
  listen: "127.0.0.1",
  listenPort: 0,
  paseoHomeRoot: `${qa}/home`,
  agentClients: createTestAgentClients({
    beforeTurnComplete: (prompt) => {
      const key = String(prompt);
      const hold = holds.get(key) ?? Promise.withResolvers<void>();
      holds.set(key, hold);
      return hold.promise;
    },
  }),
});
const client = new DaemonClient({ url: `ws://127.0.0.1:${daemon.port}/ws`, appVersion: "0.18.2" });
await client.connect();
await client.fetchAgents({ subscribe: {} });
const agents: Record<string, string> = {};
for (const key of ["a", "b"]) {
  const agent = await client.createAgent({
    provider: "claude",
    cwd: `${qa}/workspace-${key}`,
    title: `Island QA ${key.toUpperCase()}`,
    modeId: "bypassPermissions",
  });
  agents[key] = agent.id;
  await client.sendMessage(agent.id, key);
}
const control = createServer(async (req, res) => {
  try {
    const url = new URL(req.url!, "http://127.0.0.1");
    const key = url.searchParams.get("key") ?? "a";
    if (url.pathname === "/finish") holds.get(key)?.resolve();
    if (url.pathname === "/run") {
      holds.set(key, Promise.withResolvers<void>());
      await client.sendMessage(agents[key]!, key);
    }
    const result = await client.fetchAgent({ agentId: agents[key]! });
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify(result));
  } catch (error) {
    res.statusCode = 500;
    res.end(String(error));
  }
});
await new Promise<void>((resolve) => control.listen(0, "127.0.0.1", resolve));
await writeFile(
  `${qa}/state.json`,
  JSON.stringify(
    {
      port: daemon.port,
      controlPort: (control.address() as { port: number }).port,
      pid: process.pid,
      serverId: daemon.daemon.getServerId(),
      agents,
    },
    null,
    2,
  ),
);
console.log("QA ready", daemon.port);
let closing = false;
async function close() {
  if (closing) return;
  closing = true;
  for (const hold of holds.values()) hold.resolve();
  control.close();
  await client.close();
  await daemon.close();
  process.exit(0);
}
process.on("SIGTERM", () => void close());
process.on("SIGINT", () => void close());
