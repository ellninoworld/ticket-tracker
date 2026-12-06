import { useEffect, useState } from "react";
import { listTickets } from "../Api";
import { useAuth } from "../AuthContext";

export default function TicketsPage() {
  const { user, signOut } = useAuth();
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    listTickets()
      .then(setTickets)
      .catch((err) => {
        // An expired login token means the user must log in again.
        if (err.status === 401) signOut();
        else setError(err.message);
      })
      .finally(() => setLoading(false));
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <main className="card">
      <header className="topbar">
        <div>
          <h1>Tickets</h1>
          <p className="muted">
            {user.name} ({user.role})
          </p>
        </div>
        <button type="button" className="secondary" onClick={signOut}>
          Log out
        </button>
      </header>

      {loading && <p>Loading tickets...</p>}
      {error && <p className="error" role="alert">{error}</p>}
      {!loading && !error && tickets.length === 0 && (
        <p className="muted">No tickets yet.</p>
      )}

      {tickets.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Title</th>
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
                <td>{ticket.title}</td>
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