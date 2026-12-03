
import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [form, setForm] = useState({
    from_city: "Chennai",
    destination: "Goa",
    flight_date: "2027-01-15",
    time_preference: "morning",
    check_in: "2027-01-15",
    check_out: "2027-01-18",
    guests: 2,
    budget: 10000,
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [agents, setAgents] = useState({
    flight: {
      status: "idle",
      message: "Waiting to start...",
    },
    hotel: {
      status: "idle",
      message: "Waiting to start...",
    },
  });

  const [activityLogs, setActivityLogs] = useState([]);

  const handleChange = (event) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const updateAgent = (agent, status, message) => {
    setAgents((previous) => ({
      ...previous,
      [agent]: {
        status,
        message,
      },
    }));
  };

  const addLog = (message) => {
    setActivityLogs((previous) => [
      ...previous,
      {
        id: Date.now() + Math.random(),
        message,
      },
    ]);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);
    setActivityLogs([]);

    setAgents({
      flight: {
        status: "idle",
        message: "Waiting to start...",
      },
      hotel: {
        status: "idle",
        message: "Waiting to start...",
      },
    });

    try {
      const response = await fetch(`${API_URL}/plan-trip/stream`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          ...form,
          guests: Number(form.guests),
          budget: Number(form.budget),
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || "Request failed.");
      }

      if (!response.body) {
        throw new Error("Streaming is not supported by this response.");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      let buffer = "";

      while (true) {
        const { value, done } = await reader.read();

        if (done) {
          break;
        }

        buffer += decoder.decode(value, {
          stream: true,
        });

        const events = buffer.split("\n\n");

        buffer = events.pop() || "";

        for (const eventText of events) {
          const dataLine = eventText
            .split("\n")
            .find((line) => line.startsWith("data: "));

          if (!dataLine) {
            continue;
          }

          const event = JSON.parse(
            dataLine.substring(6)
          );

          if (event.type === "agent_status") {
  updateAgent(
    event.agent,
    event.status,
    event.message
  );

  addLog(
    `${event.agent.toUpperCase()}: ${event.message}`
  );
}

if (event.type === "tool_start") {
  const agentName = event.agent.includes("flight")
    ? "FLIGHT"
    : event.agent.includes("hotel")
      ? "HOTEL"
      : event.agent.toUpperCase();

  addLog(
    `${agentName}: ${event.message}`
  );

  if (event.agent.includes("flight")) {
    updateAgent("flight", "running", event.message);
  }

  if (event.agent.includes("hotel")) {
    updateAgent("hotel", "running", event.message);
  }
}

if (event.type === "tool_complete") {
  addLog(
    `${event.agent.toUpperCase()}: ${event.message}`
  );
}

if (event.type === "tool_error") {
  addLog(
    `${event.agent.toUpperCase()}: Tool error - ${event.message}`
  );
}

          if (event.type === "budget_retry") {
            addLog(event.message);
          }

          if (event.type === "final_result") {
            setResult(event.data);
            addLog("Travel planning completed.");
          }

          if (event.type === "supervisor_status") {
  addLog(`SUPERVISOR: ${event.message}`);
}

if (event.type === "budget_check") {
  addLog(`BUDGET CHECK: ${event.message}`);
}

if (event.type === "budget_retry") {
  addLog(`BUDGET RETRY: ${event.message}`);
}

          if (event.type === "error") {
            throw new Error(event.message);
          }
        }
      }

      if (!result && !error) {
        // The final result is normally received through the SSE event.
        // A missing result is handled below after the stream closes.
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const renderStatus = (status) => {
    if (status === "running") return "Searching";
    if (status === "success") return "Completed";
    if (status === "not_found") return "Not Found";
    if (status === "idle") return "Waiting";
    return status;
  };

  return (
    <div className="app">
      <header className="header">
        <h1>AI Travel Planner</h1>
        <p>Multi-Agent Travel Planning System</p>
      </header>

      <main className="container">
        <section className="form-card">
          <h2>Plan Your Trip</h2>

          <form onSubmit={handleSubmit}>
            <div className="form-grid">
              <div className="form-group">
                <label>From City</label>
                <input
                  name="from_city"
                  value={form.from_city}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-group">
                <label>Destination</label>
                <input
                  name="destination"
                  value={form.destination}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-group">
                <label>Flight Date</label>
                <input
                  type="date"
                  name="flight_date"
                  value={form.flight_date}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-group">
                <label>Preferred Flight Time</label>
                <select
                  name="time_preference"
                  value={form.time_preference}
                  onChange={handleChange}
                >
                  <option value="any">Any Time</option>
                  <option value="morning">Morning</option>
                  <option value="afternoon">Afternoon</option>
                  <option value="evening">Evening</option>
                </select>
              </div>

              <div className="form-group">
                <label>Check-in</label>
                <input
                  type="date"
                  name="check_in"
                  value={form.check_in}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-group">
                <label>Check-out</label>
                <input
                  type="date"
                  name="check_out"
                  value={form.check_out}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-group">
                <label>Guests</label>
                <input
                  type="number"
                  name="guests"
                  min="1"
                  value={form.guests}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-group">
                <label>Total Budget (₹)</label>
                <input
                  type="number"
                  name="budget"
                  min="1"
                  value={form.budget}
                  onChange={handleChange}
                  required
                />
              </div>
            </div>

            <button type="submit" disabled={loading}>
              {loading ? "Planning Your Trip..." : "Plan My Trip"}
            </button>
          </form>
        </section>

        <section className="activity-section">
          <h2>Live Agent Activity</h2>

          <div className="agent-grid">
            <div className="agent-card flight-agent">
              <div className="agent-heading">
                <span>✈️</span>
                <h3>Flight Agent</h3>
              </div>

              <span className={`status ${agents.flight.status}`}>
                {renderStatus(agents.flight.status)}
              </span>

              <p>{agents.flight.message}</p>
            </div>

            <div className="agent-card hotel-agent">
              <div className="agent-heading">
                <span>🏨</span>
                <h3>Hotel Agent</h3>
              </div>

              <span className={`status ${agents.hotel.status}`}>
                {renderStatus(agents.hotel.status)}
              </span>

              <p>{agents.hotel.message}</p>
            </div>
          </div>

          {activityLogs.length > 0 && (
            <div className="activity-log">
              <h3>Activity Logs</h3>

              {activityLogs.map((log) => (
                <p key={log.id}>{log.message}</p>
              ))}
            </div>
          )}
        </section>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {result && (
          <section className="result-section">
            <h2>Travel Recommendation</h2>

            {result.status === "not_found" ? (
              <div className="error-message">
                {result.message}
              </div>
            ) : (
              <>
                <div className="result-grid">
                  <div className="result-card">
                    <h3>✈️ Flight Details</h3>
                    <p><strong>Airline:</strong> {result.flight.airline}</p>
                    <p><strong>Route:</strong> {result.flight.from} → {result.flight.to}</p>
                    <p><strong>Date:</strong> {result.flight.date}</p>
                    <p><strong>Departure:</strong> {result.flight.departure}</p>
                    <p><strong>Arrival:</strong> {result.flight.arrival}</p>
                    <p className="price">
                      ₹{Number(result.flight.price).toLocaleString("en-IN")}
                    </p>
                  </div>

                  <div className="result-card">
                    <h3>🏨 Hotel Details</h3>
                    <p><strong>Hotel:</strong> {result.hotel.hotel_name}</p>
                    <p><strong>Location:</strong> {result.hotel.location}</p>
                    <p><strong>Check-in:</strong> {result.hotel.check_in}</p>
                    <p><strong>Check-out:</strong> {result.hotel.check_out}</p>
                    <p><strong>Guests:</strong> {result.hotel.guests}</p>
                    <p className="price">
                      ₹{Number(result.hotel.total_price).toLocaleString("en-IN")}
                    </p>
                  </div>
                </div>

                <div className="budget-card">
                  <h3>Cost Breakdown</h3>

                  <p>
                    Flight Cost: ₹
                    {Number(result.cost_breakdown.flight_cost).toLocaleString("en-IN")}
                  </p>

                  <p>
                    Hotel Cost: ₹
                    {Number(result.cost_breakdown.hotel_cost).toLocaleString("en-IN")}
                  </p>

                  <hr />

                  <h2>
                    Total: ₹
                    {Number(result.cost_breakdown.total_cost).toLocaleString("en-IN")}
                  </h2>

                  <p>
                    Your Budget: ₹
                    {Number(result.budget_result.budget).toLocaleString("en-IN")}
                  </p>

                  <h3 className={
                    result.budget_result.within_budget
                      ? "success"
                      : "over-budget"
                  }>
                    {result.budget_result.within_budget
                      ? "Within Budget"
                      : "Over Budget"}
                  </h3>

                  <p>
                    {result.budget_result.within_budget
                      ? `Remaining: ₹${Number(result.budget_result.remaining_budget).toLocaleString("en-IN")}`
                      : `Over by: ₹${Number(result.budget_result.amount_over_budget).toLocaleString("en-IN")}`}
                  </p>

                  <p>Budget Retry Attempts: {result.retry_count}</p>
                </div>
              </>
            )}
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
