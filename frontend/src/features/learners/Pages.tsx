import { FormEvent, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../../api/client";
import { FormMessage, SuccessMessage } from "../../components/FormMessage";
import type { Learner, Parent } from "../../types/api";

export function LearnerSetup() {
  const [name, setName] = useState(""); const [classLevel, setClassLevel] = useState<Learner["class_level"]>("P4");
  const [consent, setConsent] = useState(false); const [error, setError] = useState(""); const [busy, setBusy] = useState(false);
  const navigate = useNavigate();
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(""); setBusy(true);
    try {
      const learner = await api<Learner>("/learners", { method: "POST", body: JSON.stringify({ display_name: name, class_level: classLevel }) });
      await api(`/learners/${learner.id}/consents`, { method: "POST", body: JSON.stringify({ consent_scope: "learning_and_progress" }) });
      navigate("/dashboard");
    } catch (reason) { setError(reason instanceof Error ? reason.message : "We couldn’t save this learner yet."); }
    finally { setBusy(false); }
  }
  return <section className="form-page page-wrap"><div className="form-card wide-card"><p className="eyebrow">Learner setup · step 1 of 1</p><h1>Let’s make a maths space.</h1><p className="form-intro">Add a nickname and class level. We only need a few details to get started.</p><form onSubmit={submit} className="form-stack">
    {error && <FormMessage>{error}</FormMessage>}
    <label htmlFor="learner-name">What should we call the learner?</label><input id="learner-name" value={name} onChange={(event) => setName(event.target.value)} maxLength={48} required placeholder="A nickname is fine" />
    <label htmlFor="learner-class">Current class</label><select id="learner-class" value={classLevel} onChange={(event) => setClassLevel(event.target.value as Learner["class_level"])}><option value="P4">Primary 4</option><option value="P5">Primary 5</option><option value="P6">Primary 6</option></select>
    <div className="consent-box"><p className="consent-title">Parent consent</p><p>Equicate stores this learner profile and learning activity so you can manage their space and see progress. You can withdraw consent from the dashboard at any time.</p><label className="check-label"><input type="checkbox" checked={consent} onChange={(event) => setConsent(event.target.checked)} required /> I’m the parent or guardian, and I agree to this learner using Equicate.</label></div>
    <button className="button button-primary full-button" type="submit" disabled={!consent || busy}>{busy ? "Saving…" : "Create learner space"}</button>
  </form></div></section>;
}

export function Dashboard({ parent }: { parent: Parent }) {
  const [learners, setLearners] = useState<Learner[]>([]); const [error, setError] = useState(""); const [busy, setBusy] = useState(true);
  async function refresh() { setError(""); try { setLearners(await api<Learner[]>("/learners")); } catch (reason) { setError(reason instanceof Error ? reason.message : "We couldn’t load learners."); } finally { setBusy(false); } }
  useEffect(() => { void refresh(); }, []);
  async function deactivate(id: string) { try { await api(`/learners/${id}/deactivate`, { method: "POST" }); await refresh(); } catch (reason) { setError(reason instanceof Error ? reason.message : "We couldn’t update this learner."); } }
  async function withdraw(id: string) { try { await api(`/learners/${id}/consents/withdraw`, { method: "POST" }); await refresh(); } catch (reason) { setError(reason instanceof Error ? reason.message : "We couldn’t update consent."); } }
  return <section className="page-wrap dashboard-page"><div className="dashboard-heading"><div><p className="eyebrow">Parent space</p><h1>Welcome, {parent.email.split("@")[0]}.</h1><p className="form-intro">Your family’s learning spaces, all in one place.</p></div><Link to="/setup" className="button button-primary">Add a learner <span aria-hidden="true">+</span></Link></div>
    {error && <FormMessage>{error}</FormMessage>}
    <div className="section-heading"><h2>Learner spaces</h2><span>{learners.length} {learners.length === 1 ? "learner" : "learners"}</span></div>
    {busy ? <p role="status">Loading learner spaces…</p> : learners.length === 0 ? <div className="empty-card"><div className="empty-doodle">✳</div><h3>Your first learner space starts here.</h3><p>Add a nickname and class to create a parent-managed space.</p><Link to="/setup" className="text-link">Set up a learner <span aria-hidden="true">→</span></Link></div> : <div className="learner-grid">{learners.map((learner) => <article className={`learner-card ${learner.status === "deactivated" ? "is-deactivated" : ""}`} key={learner.id}><div className="learner-card-top"><div className="avatar" aria-hidden="true">{learner.display_name.slice(0, 1).toUpperCase()}</div><span className={`status-pill status-${learner.status}`}>{learner.status === "active" ? "Learning space ready" : learner.status === "deactivated" ? "Paused" : "Consent needed"}</span></div><h3>{learner.display_name}</h3><p>{learner.class_level.replace("P", "Primary ")}</p><div className="progress-placeholder"><span className="progress-icon">✦</span><div><strong>Progress coming soon</strong><small>Learning updates will appear here.</small></div></div>{learner.status !== "deactivated" && <div className="learner-actions">{learner.status === "active" && <button className="button button-quiet" onClick={() => void withdraw(learner.id)}>Withdraw consent</button>}<button className="button button-quiet" onClick={() => void deactivate(learner.id)}>Deactivate</button></div>}</article>)}</div>}
    <div className="dashboard-note"><span aria-hidden="true">✦</span><p>Every learner has their own pace. This space is here to support steady progress.</p></div>
  </section>;
}

export function AccountSettings({ parent, onSignOut }: { parent: Parent; onSignOut: () => void }) {
  const [error, setError] = useState(""); const navigate = useNavigate();
  async function signOut() { try { await api<void>("/auth/logout", { method: "POST" }); onSignOut(); navigate("/"); } catch (reason) { setError(reason instanceof Error ? reason.message : "We couldn’t sign out."); } }
  return <section className="page-wrap settings-page"><p className="eyebrow">Account settings</p><h1>Your account.</h1><p className="form-intro">Manage the parent account connected to your learner spaces.</p>{error && <FormMessage>{error}</FormMessage>}<div className="settings-card"><div><span className="settings-label">Parent email</span><p>{parent.email}</p></div><div><span className="settings-label">Email status</span><p>{parent.email_verified_at ? <span className="verified-label">Verified</span> : "Verification pending"}</p></div><div><span className="settings-label">Password</span><p><Link to="/forgot-password">Change or reset password</Link></p></div><button className="button button-secondary" onClick={() => void signOut()}>Sign out</button></div><SuccessMessage>Parent controls stay with you. You can manage each learner from the parent space.</SuccessMessage></section>;
}
