import { useEffect, useState } from "react";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";

// Static JSON files served from /public
const DATA_URL = "/processed_sessions.json";
const BLOCKED_IPS_URL = "/blocked_ips.json";

const CPC = 5.0;
const COLORS = ["#22c55e", "#ef4444"];

export default function ProofOfValueDashboard() {
  const [sessions, setSessions] = useState([]);
  const [blockedIps, setBlockedIps] = useState([]);

  useEffect(() => {
    fetch(DATA_URL)
      .then((res) => res.json())
      .then(setSessions)
      .catch(console.error);

    fetch(BLOCKED_IPS_URL)
      .then((res) => res.json())
      .then(setBlockedIps)
      .catch(console.error);
  }, []);

  // ---- Metrics ----
  const totalTraffic = sessions.length;

  const bots = sessions.filter((s) => s.verdict === "Bot");
  const suspicious = sessions.filter((s) => s.verdict === "Suspicious");
  const valid = sessions.filter((s) => s.verdict === "Valid");

  const moneySaved = bots.reduce((sum, s) => sum + (s.clicks || 0) * CPC, 0);

  const fakeFormFillsBlocked = bots.filter(
    (s) => s.form_submitted === true,
  ).length;

  const chartData = [
    { name: "Valid", value: valid.length },
    { name: "Malicious", value: bots.length + suspicious.length },
  ];

  const recentThreats = bots.slice(-5).reverse();

  return (
    <div style={{ padding: 24, fontFamily: "sans-serif" }}>
      <h1 style={{ fontSize: 28, fontWeight: "bold" }}>
        CHEQ Proof of Value Dashboard
      </h1>

      {/* KPI Cards */}
      <div style={{ display: "flex", gap: 16, marginTop: 24 }}>
        <Kpi label="Traffic Analyzed" value={totalTraffic} />
        <Kpi label="Money Saved" value={`$${moneySaved.toFixed(2)}`} />
        <Kpi label="Blocked IPs" value={blockedIps.length} />
        <Kpi label="Fake Form Fills Blocked" value={fakeFormFillsBlocked} />
      </div>

      {/* Chart */}
      <div style={{ marginTop: 40 }}>
        <h2>Traffic Quality</h2>
        <div style={{ width: 400, height: 250 }}>
          <ResponsiveContainer>
            <PieChart>
              <Pie data={chartData} dataKey="value" label>
                {chartData.map((_, i) => (
                  <Cell key={i} fill={COLORS[i]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Recent Threats */}
      <div style={{ marginTop: 40 }}>
        <h2>Recent Mitigated Threats</h2>

        {recentThreats.length === 0 && <p>No threats yet.</p>}

        {recentThreats.map((t, i) => (
          <div
            key={i}
            style={{
              border: "1px solid #ddd",
              padding: 12,
              marginTop: 8,
              display: "flex",
              justifyContent: "space-between",
            }}
          >
            <div>
              <div style={{ fontFamily: "monospace" }}>{t.ip_address}</div>
              <div style={{ fontSize: 12, color: "#666" }}>
                {new Date(t.timestamp).toLocaleString()}
              </div>
            </div>
            <span style={{ color: "red", fontWeight: "bold" }}>BOT</span>
          </div>
        ))}
      </div>
    </div>
  );
}

// Simple KPI component
function Kpi({ label, value }) {
  return (
    <div
      style={{
        border: "1px solid #ddd",
        padding: 16,
        width: 200,
      }}
    >
      <div style={{ fontSize: 12, color: "#666" }}>{label}</div>
      <div style={{ fontSize: 22, fontWeight: "bold" }}>{value}</div>
    </div>
  );
}
