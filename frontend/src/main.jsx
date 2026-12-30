import { useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;

function speak(text) {
  window.speechSynthesis?.cancel();
  window.speechSynthesis?.speak(new SpeechSynthesisUtterance(text));
}

async function post(path, body = {}) {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`Request failed (${res.status}). Start a new call or check the backend logs.`);
  return res.json();
}

function App() {
  const [token, setToken] = useState("");
  const [verified, setVerified] = useState(false);
  const [log, setLog] = useState([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const say = (text) => { setLog((l) => [...l, `Bot: ${text}`]); speak(text); };
  const run = (fn) => async (e) => {
    e?.preventDefault(); setError("");
    try { await fn(e); } catch (err) { setError(err.message); }
  };

  const startCall = run(async () => {
    const data = await post("/api/call/start");
    setToken(data.token); setVerified(false); setLog([]); say(data.greeting);
  });

  const verify = run(async (e) => {
    const { loan_id, code } = Object.fromEntries(new FormData(e.target));
    const data = await post("/api/call/verify", { token, loan_id, code });
    setVerified(data.verified);
    say(data.verified ? "Thank you, you are verified. How can I help?"
                      : "I could not verify you. Please try again or ask for an agent.");
  });

  async function send(question) {
      setBusy(true);
  setLog((l) => [...l, `You: ${question}`]);
  try {
    const data = await post("/api/ask", { token, question });
    say(data.answer + (data.needs_review ? " A staff member will need to review this." : ""));
  } finally {
    setBusy(false);
  }
}

  const typed = run(async (e) => {
    const form = e.target;
    const question = new FormData(form).get("question");
    form.reset();
    await send(question);
  });

  const listen = () => {
    window.speechSynthesis?.cancel();
    const mic = new Recognition();
    mic.lang = "en-IN";
    mic.onresult = (e) => run(() => send(e.results[0][0].transcript))();
    mic.onerror = () => setError("The microphone did not work. Type your question instead.");
    mic.start();
  };

  return (
    <main>
      <h1>Loan call desk</h1>
      <button onClick={startCall}disabled={busy}>
      {token ? "Start a new call" : "Start call"}</button>
      {log.map((line, i) => <p key={i}>{line}</p>)}
      {token && !verified && (
        <form onSubmit={verify}>
          <input name="loan_id" aria-label="Loan number" placeholder="Loan number" required />
          <input name="code" aria-label="Phone code" placeholder="4 digit code" type="password" pattern="[0-9]{4}" required />
          <button disabled={busy}>Verify</button>
        </form>
      )}
      {token && (
        <form onSubmit={typed}>
          <input name="question" aria-label="Question" placeholder="Ask a question" minLength={3} required />
          <button disabled={busy}>Send</button>
          {Recognition && <button type="button" onClick={listen} disabled={busy}>Speak</button>}
        </form>
      )}
      {busy && <p role="status">Bot is thinking…</p>}
      {error && <p role="alert">{error}</p>}
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
