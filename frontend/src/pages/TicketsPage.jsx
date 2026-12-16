import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listTickets } from "../api";
import { useAuth } from "../AuthContext";

const STATUSES = ["Open", "In Progress", "Resolved", "Closed"];
const PRIORITIES = ["Low", "Medium", "High"];

export default function TicketsPage() {
  const { user, signOut } = useAuth();
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [priority, setPriority] = useState("");

  const isAgent = user.role === "agent";

  // Loads the tickets again every time a filter changes.
  // The 300 ms delay avoids sending a request on every key press while typing.
  useEffect(() => {
    let ignore = false;
    const timer = setTimeout(() => {
      setLoading(true);
      listTickets({ q: search, status, priority })
        .then((data) => {
          if (ignore) return;
          setTickets(data);
          setError("");
        })
        .catch((err) => {
          if (ignore) return;
          // An expired login token means the user must log in again.
          if (err.status === 401) signOut();
          else setError(err.message);
        })
        .finally(() => {
          if (!ignore) setLoading(false);
        });
    }, 300);

    return () => {
      ignore = true;
      clearTimeout(timer);
    };
  }, [search, status, priority]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <main className="card">
      <header className="topbar">
        <div>
          <h1>Tickets</h1>
          <p className="muted">
            {user.name} ({user.role})
          </p>
        </div>
        <div className="actions">
          <Link to="/tickets/new" className="button">
            New ticket
          </Link>
          <button type="button" className="secondary" onClick={signOut}>
            Log out
          </button>
        </div>
      </header>

      <div className="filters">
        <input
          type="search"
          placeholder="Search tickets..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          aria-label="Search tickets"
        />
        <select value={status} onChange={(e) => setStatus(e.target.value)} aria-label="Status">
          <option value="">All statuses</option>
          {STATUSES.map((item) => (
            <option key={item}>{item}</option>
          ))}
        </select>
        <select
          value={priority}
          onChange={(e) => setPriority(e.target.value)}
          aria-label="Priority"
        >
          <option value="">All priorities</option>
          {PRIORITIES.map((item) => (
            <option key={item}>{item}</option>
          ))}
        </select>
      </div>

      {loading && <p>Loading tickets...</p>}
      {error && <p className="error" role="alert">{error}</p>}
      {!loading && !error && tickets.length === 0 && (
        <p className="muted">No tickets found.</p>
      )}

      {tickets.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Title</th>
              {isAgent && <th>Requester</th>}
              <th>Category</th>
              <th>Priority</th>
              <th>Status</th>
              <th>Created</th>
            </tr>
          </thead>
          <tbody>
            {tickets.map((ticket) => (
              <tr key={ticket.id}>
                <td>{ticket.id}</td>
                <td>
                  <Link to={`/tickets/${ticket.id}`}>{ticket.title}</Link>
                </td>
                {isAgent && <td>{ticket.requester_name}</td>}
                <td>{ticket.category}</td>
                <td>
                  <span className={`badge priority-${ticket.priority.toLowerCase()}`}>
                    {ticket.priority}
                  </span>
                </td>
                <td>{ticket.status}</td>
                <td>{new Date(ticket.created_at).toLocaleDateString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </main>
  );
}