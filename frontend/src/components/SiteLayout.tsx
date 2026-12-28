import { Link, NavLink, Outlet } from "react-router-dom";

export default function SiteLayout() {
  return (
    <div className="site-shell">
      <header className="topbar">
        <Link className="brand" to="/" aria-label="Equicate home">
          <span className="brand-mark" aria-hidden="true">e</span>
          <span>equicate</span>
        </Link>
        <nav aria-label="Main navigation">
          <NavLink to="/dashboard">Parent space</NavLink>
          <Link className="nav-signin" to="/sign-in">Sign in</Link>
        </nav>
      </header>
      <main id="main-content"><Outlet /></main>
      <footer className="site-footer">
        <span>Equicate · Parent managed maths learning</span>
        <Link to="/settings">Account settings</Link>
      </footer>
    </div>
  );
}
