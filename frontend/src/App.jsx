import { useMemo, useState } from "react";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const initialRegistration = { name: "", email: "", password: "" };
const initialLogin = { email: "", password: "" };
const initialPayment = {
  card_number: "",
  cvv: "",
  expiry_month: "",
  expiry_year: "",
  amount: "",
};

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "Request failed");
  }
  return data;
}

export default function App() {
  const [registration, setRegistration] = useState(initialRegistration);
  const [login, setLogin] = useState(initialLogin);
  const [payment, setPayment] = useState(initialPayment);

  const [userId, setUserId] = useState("");
  const [transactionId, setTransactionId] = useState("");
  const [otp, setOtp] = useState("");

  const [status, setStatus] = useState("");
  const [error, setError] = useState("");

  const [transactions, setTransactions] = useState([]);
  const [logs, setLogs] = useState([]);

  const apiLabel = useMemo(() => API_BASE_URL.replace("http://", "").replace("https://", ""), []);

  function resetMessages() {
    setError("");
    setStatus("");
  }

  async function registerUser(event) {
    event.preventDefault();
    resetMessages();
    try {
      const data = await apiRequest("/auth/register", {
        method: "POST",
        body: JSON.stringify(registration),
      });
      setUserId(data.user_id);
      setStatus(`Registration successful. User ID: ${data.user_id}`);
      setRegistration(initialRegistration);
    } catch (err) {
      setError(err.message);
    }
  }

  async function loginUser(event) {
    event.preventDefault();
    resetMessages();
    try {
      const data = await apiRequest("/auth/login", {
        method: "POST",
        body: JSON.stringify(login),
      });
      setUserId(data.user_id);
      setStatus(`Login successful. Active User ID: ${data.user_id}`);
      setLogin(initialLogin);
    } catch (err) {
      setError(err.message);
    }
  }

  async function initiatePayment(event) {
    event.preventDefault();
    resetMessages();

    if (!userId) {
      setError("Please register or login first to get a user ID.");
      return;
    }

    try {
      const payload = {
        ...payment,
        user_id: userId,
        expiry_month: Number(payment.expiry_month),
        expiry_year: Number(payment.expiry_year),
        amount: Number(payment.amount),
      };

      const data = await apiRequest("/payments/initiate", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      setTransactionId(data.transaction_id);
      setStatus(`${data.message} | Transaction ID: ${data.transaction_id}`);
      setPayment(initialPayment);
    } catch (err) {
      setError(err.message);
    }
  }

  async function verifyOtp(event) {
    event.preventDefault();
    resetMessages();

    try {
      const data = await apiRequest("/payments/verify-otp", {
        method: "POST",
        body: JSON.stringify({ transaction_id: transactionId, otp }),
      });
      setStatus(`Payment ${data.status}. Transaction ID: ${data.transaction_id}`);
      setOtp("");
      await refreshAdminData();
    } catch (err) {
      setError(err.message);
    }
  }

  async function refreshAdminData() {
    resetMessages();
    try {
      const txData = await apiRequest("/admin/transactions?limit=10");
      const logData = await apiRequest("/admin/logs?limit=10");
      setTransactions(txData.transactions || []);
      setLogs(logData.logs || []);
      setStatus("Admin data refreshed.");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="page">
      <div className="orb orb-a" />
      <div className="orb orb-b" />
      <header className="hero">
        <p className="chip">Secure Payment Gateway Simulator</p>
        <h1>Designing Secure Checkout for E-Commerce</h1>
        <p className="subtext">React frontend connected to FastAPI and MongoDB Atlas with OTP, tokenization, and transaction monitoring.</p>
        <div className="meta">API endpoint: {apiLabel}</div>
      </header>

      <main className="grid">
        <section className="card">
          <h2>Create Account</h2>
          <form onSubmit={registerUser}>
            <input value={registration.name} onChange={(e) => setRegistration({ ...registration, name: e.target.value })} placeholder="Full name" required />
            <input type="email" value={registration.email} onChange={(e) => setRegistration({ ...registration, email: e.target.value })} placeholder="Email" required />
            <input type="password" value={registration.password} onChange={(e) => setRegistration({ ...registration, password: e.target.value })} placeholder="Password (min 8 chars)" minLength={8} required />
            <button type="submit">Register</button>
          </form>
        </section>

        <section className="card">
          <h2>Login</h2>
          <form onSubmit={loginUser}>
            <input type="email" value={login.email} onChange={(e) => setLogin({ ...login, email: e.target.value })} placeholder="Email" required />
            <input type="password" value={login.password} onChange={(e) => setLogin({ ...login, password: e.target.value })} placeholder="Password" required />
            <button type="submit">Login</button>
          </form>
          <p className="active-user">Active User ID: <strong>{userId || "Not logged in"}</strong></p>
        </section>

        <section className="card wide">
          <h2>Initiate Payment</h2>
          <form onSubmit={initiatePayment} className="payment-grid">
            <input value={payment.card_number} onChange={(e) => setPayment({ ...payment, card_number: e.target.value })} placeholder="Card Number" minLength={13} maxLength={19} required />
            <input value={payment.cvv} onChange={(e) => setPayment({ ...payment, cvv: e.target.value })} placeholder="CVV" minLength={3} maxLength={4} required />
            <input value={payment.expiry_month} onChange={(e) => setPayment({ ...payment, expiry_month: e.target.value })} placeholder="Expiry Month" required />
            <input value={payment.expiry_year} onChange={(e) => setPayment({ ...payment, expiry_year: e.target.value })} placeholder="Expiry Year" required />
            <input value={payment.amount} onChange={(e) => setPayment({ ...payment, amount: e.target.value })} placeholder="Amount" required />
            <button type="submit">Generate OTP</button>
          </form>
        </section>

        <section className="card">
          <h2>OTP Verification</h2>
          <form onSubmit={verifyOtp}>
            <input value={transactionId} onChange={(e) => setTransactionId(e.target.value)} placeholder="Transaction ID" required />
            <input value={otp} onChange={(e) => setOtp(e.target.value)} placeholder="6-digit OTP" minLength={6} maxLength={6} required />
            <button type="submit">Verify OTP & Process</button>
          </form>
        </section>

        <section className="card">
          <h2>Admin Monitor</h2>
          <button onClick={refreshAdminData}>Refresh Transactions & Logs</button>
          <div className="admin-columns">
            <div>
              <h3>Transactions</h3>
              <ul>
                {transactions.map((tx) => (
                  <li key={tx.transaction_id}>
                    <span>{tx.transaction_id.slice(0, 8)}...</span>
                    <span>{tx.status}</span>
                    <span>{tx.amount}</span>
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h3>Logs</h3>
              <ul>
                {logs.map((item, idx) => (
                  <li key={`${item.action}-${idx}`}>
                    <span>{item.action}</span>
                    <span>{item.status}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </section>
      </main>

      {(status || error) && (
        <div className={`toast ${error ? "error" : "success"}`}>
          {error || status}
        </div>
      )}
    </div>
  );
}
