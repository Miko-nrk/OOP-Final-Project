const express = require("express");
const http = require("http");
const fs = require("fs");
const path = require("path");
const { WebSocketServer, WebSocket } = require("ws");

const PORT = process.env.PORT || 3000;
const DATA_FILE = path.join(__dirname, "server_data.json");


let state = { revision: 0, equipment: [], students: [], transactions: [] };

function loadState() {
  try {
    const raw = JSON.parse(fs.readFileSync(DATA_FILE, "utf-8"));
    state = {
      revision: Number(raw.revision) || 0,
      equipment: raw.equipment || [],
      students: raw.students || [],
      transactions: raw.transactions || [],
    };
    console.log(`Loaded state (revision ${state.revision}) from ${DATA_FILE}`);
  } catch {
    console.log("No saved state yet - starting empty.");
  }
}

function saveState() {
  const tmp = DATA_FILE + ".tmp";
  fs.writeFileSync(tmp, JSON.stringify(state, null, 2));
  fs.renameSync(tmp, DATA_FILE);
}


const app = express();
app.use(express.json({ limit: "1mb" }));

app.use((req, _res, next) => {
  console.log(`${new Date().toLocaleTimeString()}  ${req.method} ${req.url}`);
  next();
});

app.get("/api/health", (_req, res) => {
  res.json({ ok: true, revision: state.revision, clients: wss.clients.size });
});

// full snapshot (used by the PyQt app on start-up / reconnect)
app.get("/api/state", (_req, res) => res.json(state));

// read-only resources
app.get("/api/equipment", (req, res) => {
  let list = state.equipment;
  if (req.query.category) list = list.filter((e) => e.category === req.query.category);
  res.json(list);
});

app.get("/api/equipment/:id", (req, res) => {
  const item = state.equipment.find((e) => e.equipment_id === req.params.id);
  if (!item) return res.status(404).json({ error: "Equipment not found" });
  res.json(item);
});

app.get("/api/students", (_req, res) => res.json(state.students));

app.get("/api/transactions", (req, res) => {
  let list = state.transactions;
  if (req.query.status) list = list.filter((t) => t.status === req.query.status);
  if (req.query.student_id) list = list.filter((t) => t.student_id === req.query.student_id);
  res.json(list);
});


app.put("/api/state", (req, res) => {
  const { baseRevision, clientId, event, equipment, students, transactions } = req.body || {};

  if (![equipment, students, transactions].every(Array.isArray)) {
    return res.status(400).json({ error: "equipment, students and transactions must be arrays" });
  }
  if (baseRevision !== state.revision) {
    return res.status(409).json({ error: "Out of date", state });
  }

  state = { revision: state.revision + 1, equipment, students, transactions };
  saveState();
  broadcast({ type: "state", clientId: clientId || null, event: event || null, ...state });
  res.json({ ok: true, revision: state.revision });
});

app.use((_req, res) => res.status(404).json({ error: "Not found" }));


const server = http.createServer(app);
const wss = new WebSocketServer({ server, path: "/ws" });

function broadcast(message) {
  const text = JSON.stringify(message);
  for (const client of wss.clients) {
    if (client.readyState === WebSocket.OPEN) client.send(text);
  }
}

wss.on("connection", (socket) => {
  socket.isAlive = true;
  socket.on("pong", () => (socket.isAlive = true));
  console.log(`Client connected (${wss.clients.size} online)`);
  socket.on("close", () => console.log(`Client left (${wss.clients.size} online)`));
});


setInterval(() => {
  for (const socket of wss.clients) {
    if (!socket.isAlive) { socket.terminate(); continue; }
    socket.isAlive = false;
    socket.ping();
  }
}, 30_000);

loadState();
server.listen(PORT, () => console.log(`Equipment Hub API on http://localhost:${PORT}  (ws path: /ws)`));
