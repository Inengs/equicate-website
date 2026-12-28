import { useEffect, useState } from "react";
import { Link, Navigate, Route, Routes } from "react-router-dom";
import { api } from "../api/client";
import SiteLayout from "../components/SiteLayout";
import type { Parent } from "../types/api";
import { AccountSettings, Dashboard, LearnerSetup } from "../features/learners/Pages";
import { ForgotPassword, ResetPassword, SignIn, SignUp, VerifyEmail } from "../features/auth/Pages";

function Landing() {
  return (
    <section className="landing page-wrap">
      <div className="hero-copy">
        <p className="eyebrow">Parent managed learning</p>
        <h1>Small steps.<br /><span>Big understanding.</span></h1>
        <p className="hero-lede">Equicate is a maths learning platform for Nigerian Primary 4–6 learners. Parents create learner spaces and stay in control of each account.</p>
        <div className="hero-actions">
          <Link className="button button-primary" to="/sign-up">Create a parent account <span aria-hidden="true">→</span></Link>
          <Link className="text-link" to="/sign-in">Already have an account?</Link>
        </div>
        <div className="trust-line"><span className="trust-dot" /> Built for parents and learners in Nigeria</div>
      </div>
      <div className="hero-art" aria-label="A colourful illustration of a maths notebook">
        <div className="sun-shape" />
        <div className="notebook"><div className="notebook-top"><span /> <span /> <span /></div><div className="math-symbol">+</div><div className="math-rule" /><div className="math-answer">3 <i>×</i> 4 <b>=</b> 12</div><div className="spark spark-one">✳</div><div className="spark spark-two">✦</div></div>
        <div className="floating-note">Learning,<br />with parents.</div>
      </div>
      <section className="landing-bottom" aria-label="How Equicate works">
        <article><span className="step-number">01</span><h2>Start with your family</h2><p>A parent sets up a learner profile and chooses their class.</p></article>
        <article><span className="step-number">02</span><h2>Go at a steady pace</h2><p>Learning experiences are designed to make each idea easier to follow.</p></article>
        <article><span className="step-number">03</span><h2>Keep the parent close</h2><p>Parents can manage learner details and consent from one place.</p></article>
      </section>
    </section>
  );
}

export default function App() {
  const [parent, setParent] = useState<Parent | null>(null);
  const [checked, setChecked] = useState(false);
  useEffect(() => {
    api<Parent>("/auth/me").then(setParent).catch(() => setParent(null)).finally(() => setChecked(true));
  }, []);
  if (!checked) return <div className="loading" role="status">Getting your space ready…</div>;
  return (
    <Routes>
      <Route element={<SiteLayout />}>
        <Route path="/" element={<Landing />} />
        <Route path="/sign-up" element={<SignUp />} />
        <Route path="/sign-in" element={<SignIn onSignedIn={setParent} />} />
        <Route path="/verify-email" element={<VerifyEmail />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        <Route path="/setup" element={parent ? <LearnerSetup /> : <Navigate to="/sign-in" replace />} />
        <Route path="/dashboard" element={parent ? <Dashboard parent={parent} /> : <Navigate to="/sign-in" replace />} />
        <Route path="/settings" element={parent ? <AccountSettings parent={parent} onSignOut={() => setParent(null)} /> : <Navigate to="/sign-in" replace />} />
        <Route path="*" element={<section className="page-wrap"><h1>That page isn’t here.</h1><Link to="/">Return home</Link></section>} />
      </Route>
    </Routes>
  );
}
