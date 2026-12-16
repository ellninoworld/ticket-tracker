import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { addComment, getTicket, updateTicket } from "../api";
import { useAuth } from "../AuthContext";

const STATUSES = ["Open", "In Progress", "Resolved", "Closed"];

export default function TicketDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const isAgent = user.role === "agent";

  const [ticket, setTicket] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [version, setVersion] = useState(0); // change it to reload the ticket

  // Comment form
  const [commentText, setCommentText] = useState("");
  const [commentError, setCommentError] = useState("");

  // Agent panel
  const [status, setStatus] = useState("Open");
  const [note, setNote] = useState("");
  const [agentError, setAgentError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let ignore = false;
    getTicket(id)
      .then((data) => {
        if (ignore) return;
        setTicket(data);
        setStatus(data.status);
        setNote(data.resolution_note ?? "");
        setError("");
      })
      .catch((err) => {
        if (!ignore) setError(err.message);
      })
      .finally(() => {
        if (!ignore) setLoading(false);
      });
    return () => {
      ignore = true;
    };
  }, [id, version]);

  const reload = () => setVersion((v) => v + 1);

  async function handleComment(event) {
    event.preventDefault();
    setCommentError("");
    try {
      await addComment(id, commentText);
      setCommentText("");
      reload();
    } catch (err) {
      setCommentError(err.message);
    }
  }

  async function runUpdate(changes) {
    setAgentError("");
    setSaving(true);
    try {
      await updateTicket(id, changes);
      reload();
    } catch (err) {
      setAgentError(err.message);
    } finally {
      setSaving(false);
    }
  }

  function handleSave() {
    const changes = { status };
    if (note.trim()) changes.resolution_note = note.trim();
    runUpdate(changes);
  }

  if (loading) return <main className="card"><p>Loading...</p></main>;

  if (error) {
    return (
      <main className="card">
        <Link to="/">&larr; Back to tickets</Link>
        <p className="error" role="alert">{error}</p>
      </main>
    );
  }

  return (
    <main className="card">
      <Link to="/">&larr; Back to tickets</Link>

      <header className="spaced">
        <h1>
          #{ticket.id} {ticket.title}
        </h1>
        <p className="muted">
          <span className={`badge priority-${ticket.priority.toLowerCase()}`}>
            {ticket.priority}
          </span>{" "}
          {ticket.category} &middot; <strong>{ticket.status}</strong>
        </p>
      </header>

      <p className="description">{ticket.description}</p>

      <dl className="meta">
        <dt>Requester</dt>
        <dd>{ticket.requester_name}</dd>
        <dt>Assigned to</dt>
        <dd>{ticket.assignee_name ?? "Nobody yet"}</dd>
        <dt>Created</dt>
        <dd>{new Date(ticket.created_at).toLocaleString()}</dd>
        {ticket.resolved_at && (
          <>
            <dt>Resolved</dt>
            <dd>{new Date(ticket.resolved_at).toLocaleString()}</dd>
          </>
        )}
      </dl>

      {ticket.resolution_note && (
        <section className="note">
          <strong>Resolution note</strong>
          <p>{ticket.resolution_note}</p>
        </section>
      )}

      {isAgent && (
        <section className="panel">
          <h2>Agent actions</h2>
          <div className="row">
            <label>
              Status
              <select value={status} onChange={(e) => setStatus(e.target.value)}>
                {STATUSES.map((item) => (
                  <option key={item}>{item}</option>
                ))}
              </select>
            </label>
            {ticket.assignee_id !== user.id && (
              <button
                type="button"
                className="secondary"
                disabled={saving}
                onClick={() => runUpdate({ assignee_id: user.id })}
              >
                Assign to me
              </button>
            )}
          </div>
          <label>
            Resolution note {status === "Resolved" && "(required)"}
            <textarea value={note} onChange={(e) => setNote(e.target.value)} rows={3} />
          </label>
          {agentError && <p className="error" role="alert">{agentError}</p>}
          <button type="button" disabled={saving} onClick={handleSave}>
            {saving ? "Saving..." : "Save changes"}
          </button>
        </section>
      )}

      <section>
        <h2>Comments</h2>
        {ticket.comments.length === 0 && <p className="muted">No comments yet.</p>}
        <ul className="comments">
          {ticket.comments.map((comment) => (
            <li key={comment.id}>
              <strong>{comment.author_name}</strong>{" "}
              <span className="muted">{new Date(comment.created_at).toLocaleString()}</span>
              <p>{comment.body}</p>
            </li>
          ))}
        </ul>

        <form onSubmit={handleComment}>
          <label>
            Add a comment
            <textarea
              value={commentText}
              onChange={(e) => setCommentText(e.target.value)}
              required
              rows={3}
            />
          </label>
          {commentError && <p className="error" role="alert">{commentError}</p>}
          <button type="submit">Post comment</button>
        </form>
      </section>
    </main>
  );
}