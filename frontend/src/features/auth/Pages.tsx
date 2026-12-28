import { FormEvent, useEffect, useState, type ReactNode } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { api } from "../../api/client";
import { FormMessage, SuccessMessage } from "../../components/FormMessage";
import type { Parent } from "../../types/api";

function AuthCard({ eyebrow, title, intro, children }: { eyebrow: string; title: string; intro: string; children: ReactNode }) {
  return <section className="form-page page-wrap"><div className="form-card"><p className="eyebrow">{eyebrow}</p><h1>{title}</h1><p className="form-intro">{intro}</p>{children}</div></section>;
}

export function SignUp() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [sent, setSent] = useState(false);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError("");
    try {
      await api<Parent>("/auth/register", { method: "POST", body: JSON.stringify({ email, password }) });
      setSent(true);
    } catch (reason) { setError(reason instanceof Error ? reason.message : "We couldn’t create your account."); }
  }
  return <AuthCard eyebrow="Parent account" title={sent ? "Check your inbox" : "A good place to begin."} intro={sent ? "We’ve sent a verification message to your email. Follow its link, then sign in to set up a learner." : "Create your account to set up and manage a learner’s maths space."}>
    {sent ? <><SuccessMessage>Verification email sent to {email}.</SuccessMessage><Link className="button button-primary full-button" to="/sign-in">Go to sign in</Link></> : <form onSubmit={submit} className="form-stack">
      {error && <FormMessage>{error}</FormMessage>}
      <label htmlFor="signup-email">Parent email</label><input id="signup-email" type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} required />
      <label htmlFor="signup-password">Password</label><input id="signup-password" type="password" autoComplete="new-password" minLength={12} value={password} onChange={(event) => setPassword(event.target.value)} required /><span className="field-hint">Use at least 12 characters.</span>
      <button className="button button-primary full-button" type="submit">Create account</button>
      <p className="form-switch">Already registered? <Link to="/sign-in">Sign in</Link></p>
    </form>}
  </AuthCard>;
}

export function SignIn({ onSignedIn }: { onSignedIn: (parent: Parent) => void }) {
  const [email, setEmail] = useState(""); const [password, setPassword] = useState(""); const [error, setError] = useState("");
  const navigate = useNavigate();
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError("");
    try { const parent = await api<Parent>("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }); onSignedIn(parent); navigate("/dashboard"); }
    catch (reason) { setError(reason instanceof Error ? reason.message : "We couldn’t sign you in."); }
  }
  return <AuthCard eyebrow="Welcome back" title="Sign in to your space." intro="Use the parent email and password for your Equicate account."><form onSubmit={submit} className="form-stack">
    {error && <FormMessage>{error}</FormMessage>}
    <label htmlFor="signin-email">Parent email</label><input id="signin-email" type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} required />
    <label htmlFor="signin-password">Password</label><input id="signin-password" type="password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} required />
    <div className="form-inline"><span /> <Link to="/forgot-password">Forgot password?</Link></div>
    <button className="button button-primary full-button" type="submit">Sign in</button>
    <p className="form-switch">New to Equicate? <Link to="/sign-up">Create a parent account</Link></p>
  </form></AuthCard>;
}

export function VerifyEmail() {
  const [params] = useSearchParams(); const [message, setMessage] = useState("Checking your verification link…"); const [error, setError] = useState(false);
  useEffect(() => { const token = params.get("token"); if (!token) { setError(true); setMessage("This verification link is missing its token."); return; } api<Parent>("/auth/verify-email", { method: "POST", body: JSON.stringify({ token }) }).then(() => setMessage("Your email is verified. You can sign in now.")).catch((reason: Error) => { setError(true); setMessage(reason.message); }); }, [params]);
  return <AuthCard eyebrow="Email verification" title="You’re nearly there." intro={message}>{error ? <FormMessage>{message}</FormMessage> : <SuccessMessage>{message}</SuccessMessage>}<Link className="button button-primary full-button" to="/sign-in">Continue to sign in</Link></AuthCard>;
}

export function ForgotPassword() {
  const [email, setEmail] = useState(""); const [message, setMessage] = useState(""); const [error, setError] = useState("");
  async function submit(event: FormEvent<HTMLFormElement>) { event.preventDefault(); setError(""); try { await api("/auth/forgot-password", { method: "POST", body: JSON.stringify({ email }) }); setMessage("If an account matches, a recovery email has been sent."); } catch (reason) { setError(reason instanceof Error ? reason.message : "Please try again."); } }
  return <AuthCard eyebrow="Account recovery" title="Find your way back." intro="Enter your parent email and we’ll send a recovery link if an account matches."><form onSubmit={submit} className="form-stack">{error && <FormMessage>{error}</FormMessage>}{message && <SuccessMessage>{message}</SuccessMessage>}<label htmlFor="recovery-email">Parent email</label><input id="recovery-email" type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} required /><button className="button button-primary full-button" type="submit">Send recovery email</button><p className="form-switch"><Link to="/sign-in">Back to sign in</Link></p></form></AuthCard>;
}

export function ResetPassword() {
  const [params] = useSearchParams(); const [password, setPassword] = useState(""); const [message, setMessage] = useState(""); const [error, setError] = useState("");
  async function submit(event: FormEvent<HTMLFormElement>) { event.preventDefault(); setError(""); try { await api<void>("/auth/reset-password", { method: "POST", body: JSON.stringify({ token: params.get("token"), new_password: password }) }); setMessage("Your password has been updated."); } catch (reason) { setError(reason instanceof Error ? reason.message : "Please try again."); } }
  return <AuthCard eyebrow="Account recovery" title="Choose a new password." intro="Use at least 12 characters for your new password."><form onSubmit={submit} className="form-stack">{error && <FormMessage>{error}</FormMessage>}{message && <SuccessMessage>{message} <Link to="/sign-in">Sign in</Link></SuccessMessage>}<label htmlFor="new-password">New password</label><input id="new-password" type="password" minLength={12} autoComplete="new-password" value={password} onChange={(event) => setPassword(event.target.value)} required /><button className="button button-primary full-button" type="submit">Update password</button></form></AuthCard>;
}
