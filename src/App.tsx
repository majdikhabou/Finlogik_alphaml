import { useState, useEffect, lazy, Suspense } from "react";
import {
  LayoutDashboard, BarChart2, Layers, Target,
  Building2, Clock, Settings, Activity,
  Bell, X, TrendingUp, TrendingDown, Minus, Menu,
  LogIn, User, LogOut, Sun, Moon, Brain, UserPlus
} from "lucide-react";
import { useAuth } from "./hooks/useAuth";
import { getAlerts, getAllStocks, dismissAlert as dismissAlertApi } from "./services/predictionService";
import type { Alert } from "./types";

// ── Lazy pages ────────────────────────────────────────────────────────────────
const DashboardPage = lazy(() => import("./pages/Dashboard"));
const StocksPage = lazy(() => import("./pages/Stocks"));
const ComparisonPage = lazy(() => import("./pages/Comparison"));
const PredictionsPage = lazy(() => import("./pages/Predictions"));
const SectorsPage = lazy(() => import("./pages/Sectors"));
const HistoryPage = lazy(() => import("./pages/History"));
const SettingsPage = lazy(() => import("./pages/Settings"));
const ProfilePage = lazy(() => import("./pages/Profile"));
const LoginPage = lazy(() => import("./pages/Login"));
const RegisterPage = lazy(() => import("./pages/Register"));

type Page = "dashboard" | "stocks" | "comparison" | "predictions" | "sectors" | "history" | "settings" | "profile" | "login" | "register";

const NAV: { id: Page; label: string; icon: React.ElementType; protected?: boolean }[] = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "stocks", label: "Actions", icon: BarChart2 },
  { id: "comparison", label: "Comparaison", icon: Layers, protected: true },
  { id: "predictions", label: "Prédictions", icon: Target, protected: true },
  { id: "sectors", label: "Secteurs", icon: Building2 },
  { id: "history", label: "Historique", icon: Clock, protected: true },
  { id: "settings", label: "Paramètres", icon: Settings },
];

const PAGE_TITLES: Record<Page, { title: string; sub: string }> = {
  dashboard: { title: "Dashboard", sub: "Vue d'ensemble du portefeuille et métriques IA" },
  stocks: { title: "Actions", sub: "Catalogue complet des valeurs suivies" },
  comparison: { title: "Comparaison", sub: "Analyse multi-actifs personnalisée" },
  predictions: { title: "Prédictions", sub: "Prévisions IA à horizon configurable" },
  sectors: { title: "Secteurs", sub: "Performance et répartition sectorielle" },
  history: { title: "Historique", sub: "Journal de vos prédictions et comparaisons" },
  settings: { title: "Paramètres", sub: "Préférences système et compte" },
  profile: { title: "Mon Profil", sub: "Gestion des informations et de votre compte" },
  login: { title: "Connexion", sub: "Accédez à votre espace AlphaML" },
  register: { title: "Inscription", sub: "Créez votre compte AlphaML" },
};

function PageLoading() {
  return (
    <div className="flex items-center justify-center h-64">
      <div className="w-6 h-6 border-2 border-primary border-t-transparent rounded-full animate-spin" />
    </div>
  );
}

export default function App() {
  const { user, isLoggedIn, logout } = useAuth();
  const [page, setPage] = useState<Page>("dashboard");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [bellOpen, setBellOpen] = useState(false);
  const [favorites, setFavorites] = useState<string[]>([]);
  const [isDark, setIsDark] = useState<boolean>(() => {
    try { return localStorage.getItem("theme") === "dark"; } catch { return true; }
  });

  useEffect(() => {
    let mounted = true;
    getAlerts().then(data => {
      if (mounted) setAlerts(data);
    });
    getAllStocks().then(stocks => {
      if (mounted) setFavorites(stocks.filter(s => s.isFavorite).map(s => s.ticker));
    });
    return () => { mounted = false; };
  }, []);

  useEffect(() => {
    try {
      if (isDark) document.documentElement.classList.add("dark"); else document.documentElement.classList.remove("dark");
      localStorage.setItem("theme", isDark ? "dark" : "light");
    } catch (_) {}
  }, [isDark]);

  const dismissAlert = async (id: string) => {
    const updated = await dismissAlertApi(id);
    setAlerts(updated);
  };
  const dismissAll = () => setAlerts([]);

  const { title, sub } = PAGE_TITLES[page] || PAGE_TITLES.dashboard;

  const PredIcon = ({ p }: { p: string }) =>
    p === "Hausse" ? <TrendingUp size={11} className="text-success" /> :
    p === "Baisse" ? <TrendingDown size={11} className="text-danger" /> :
    <Minus size={11} className="text-warning" />;

  const renderProtectedPage = (content: React.ReactNode) => {
    if (!isLoggedIn) {
      return (
        <div className="flex flex-col items-center justify-center min-h-[60vh] gap-5 p-6 text-center">
          <div className="w-14 h-14 rounded-2xl bg-primary/10 border border-primary/20 flex items-center justify-center">
            <LogIn size={26} className="text-primary" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-foreground mb-1">Connexion requise</h2>
            <p className="text-sm text-muted-foreground max-w-xs">
              Veuillez vous connecter pour accéder à vos données personnelles.
            </p>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={() => setPage("login")}
              className="inline-flex items-center gap-2 px-5 py-2.5 bg-primary text-white rounded-lg text-sm font-semibold hover:bg-primary/90 transition-colors"
            >
              <LogIn size={15} />
              Se connecter
            </button>
            <button
              onClick={() => setPage("register")}
              className="inline-flex items-center gap-2 px-5 py-2.5 bg-secondary border border-border text-foreground rounded-lg text-sm font-semibold hover:bg-card-hover transition-colors"
            >
              <UserPlus size={15} />
              Créer un compte
            </button>
          </div>
        </div>
      );
    }
    return content;
  };

  return (
    <div className="flex h-screen bg-background text-foreground overflow-hidden">
      {/* Sidebar overlay (mobile) */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-black/60 backdrop-blur-sm lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside className={[
        "fixed lg:static inset-y-0 left-0 z-40 w-56 bg-sidebar border-r border-border flex flex-col",
        "transition-transform duration-300 ease-in-out",
        sidebarOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0",
      ].join(" ")}>
        {/* Logo */}
        <div className="flex items-center gap-2.5 px-4 py-4 border-b border-border">
          <div className="w-7 h-7 rounded-lg bg-primary flex items-center justify-center shadow-md shadow-primary/20">
            <Activity size={14} className="text-white" />
          </div>
          <span className="font-bold text-foreground tracking-tight">AlphaML</span>
          <button
            onClick={() => setSidebarOpen(false)}
            className="ml-auto text-muted-foreground hover:text-foreground lg:hidden"
          >
            <X size={16} />
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 py-3 overflow-y-auto">
          {NAV.map(({ id, label, icon: Icon }) => {
            const active = page === id;
            return (
              <button
                key={id}
                onClick={() => { setPage(id); setSidebarOpen(false); }}
                className={[
                  "w-full flex items-center gap-2.5 px-4 py-2.5 text-sm transition-all duration-150",
                  "border-l-2 text-left",
                  active
                    ? "border-l-primary bg-primary/8 text-foreground font-medium"
                    : "border-l-transparent text-muted-foreground hover:text-foreground hover:bg-card-hover",
                ].join(" ")}
              >
                <Icon size={15} />
                {label}
              </button>
            );
          })}
        </nav>

        {/* Footer User Info / Login buttons */}
        <div className="p-3 border-t border-border">
          {isLoggedIn && user ? (
            <div className="flex items-center gap-2.5 px-2 py-1.5 rounded-lg bg-secondary/50">
              <button
                onClick={() => setPage("profile")}
                className="flex items-center gap-2 min-w-0 flex-1 text-left group"
              >
                <div className="w-7 h-7 rounded-lg bg-primary/15 flex items-center justify-center text-xs font-bold text-primary shrink-0 group-hover:bg-primary/25 transition-colors">
                  {user.username.charAt(0).toUpperCase()}
                </div>
                <div className="min-w-0 flex-1">
                  <p className="text-xs font-semibold text-foreground truncate group-hover:text-primary transition-colors">
                    {user.username}
                  </p>
                  <p className="text-[10px] text-muted-foreground truncate">{user.email}</p>
                </div>
              </button>
              <button
                onClick={logout}
                title="Déconnexion"
                className="text-muted-foreground hover:text-danger transition-colors p-1"
              >
                <LogOut size={13} />
              </button>
            </div>
          ) : (
            <div className="flex flex-col gap-1.5">
              <button
                onClick={() => setPage("login")}
                className="w-full flex items-center justify-center gap-1.5 text-xs font-semibold text-primary bg-primary/10 hover:bg-primary/20 rounded-lg py-2 transition-colors border border-primary/20"
              >
                <LogIn size={13} />
                Se connecter
              </button>
              <button
                onClick={() => setPage("register")}
                className="w-full flex items-center justify-center gap-1.5 text-xs font-semibold text-muted-foreground hover:text-foreground hover:bg-card-hover rounded-lg py-1.5 transition-colors"
              >
                <UserPlus size={13} />
                S'inscrire
              </button>
            </div>
          )}
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Header Bar */}
        <header className="h-14 bg-sidebar border-b border-border flex items-center gap-3 px-4 shrink-0 z-20">
          <button
            onClick={() => setSidebarOpen(true)}
            className="lg:hidden text-muted-foreground hover:text-foreground transition-colors"
          >
            <Menu size={20} />
          </button>

          <div className="flex-1 min-w-0">
            <h1 className="text-sm font-semibold text-foreground truncate">{title}</h1>
            <p className="text-[10.5px] text-muted-foreground truncate hidden sm:block">{sub}</p>
          </div>

          {/* Notifications Bell */}
          {isLoggedIn && (
            <div className="relative">
              <button
                onClick={() => setBellOpen(o => !o)}
                className="relative w-8 h-8 flex items-center justify-center rounded-lg hover:bg-secondary transition-colors"
              >
                <Bell size={16} className="text-muted-foreground" />
                {alerts.length > 0 && (
                  <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-danger" />
                )}
              </button>

              {bellOpen && (
                <div className="absolute right-0 top-10 z-50 w-80 bg-panel border border-border rounded-xl shadow-2xl overflow-hidden">
                  <div className="flex items-center justify-between px-3 py-2.5 border-b border-border">
                    <span className="text-xs font-semibold text-foreground">Notifications</span>
                    <button onClick={dismissAll} className="text-[10px] text-muted-foreground hover:text-danger transition-colors">
                      Tout effacer
                    </button>
                  </div>
                  <div className="max-h-72 overflow-y-auto">
                    {alerts.length === 0 && (
                      <p className="text-xs text-muted-foreground text-center py-6">Aucune notification</p>
                    )}
                    {alerts.map(alert => (
                      <div key={alert.id} className="flex items-start gap-2.5 px-3 py-2.5 border-b border-border hover:bg-card-hover transition-colors group">
                        <div className="mt-0.5">
                          <PredIcon p={alert.to} />
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-[11px] font-mono font-bold text-foreground">{alert.ticker}</p>
                          <p className="text-[10.5px] text-muted-foreground">
                            {alert.from} → <span className={alert.to === "Hausse" ? "text-success" : alert.to === "Baisse" ? "text-danger" : "text-warning"}>{alert.to}</span>
                          </p>
                          <p className="text-[10px] text-muted-foreground">{alert.timeAgo} · {alert.confidence}%</p>
                        </div>
                        <button
                          onClick={() => dismissAlert(alert.id)}
                          className="opacity-0 group-hover:opacity-100 text-muted-foreground hover:text-danger transition-all"
                        >
                          <X size={11} />
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* User Profile avatar or Login button */}
          {isLoggedIn && user ? (
            <button
              onClick={() => setPage("profile")}
              className="flex items-center gap-2 p-1 rounded-lg hover:bg-secondary transition-colors"
            >
              <div className="w-7 h-7 rounded-lg bg-primary/20 text-primary text-xs font-bold flex items-center justify-center">
                {user.username.charAt(0).toUpperCase()}
              </div>
            </button>
          ) : (
            <button
              onClick={() => setPage("login")}
              className="inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-lg bg-primary text-white hover:bg-primary/90 transition-colors"
            >
              <LogIn size={13} />
              Connexion
            </button>
          )}

          {/* Theme Toggle */}
          <button
            onClick={() => setIsDark(d => !d)}
            className="ml-1 inline-flex items-center gap-1 p-2 rounded-lg hover:bg-secondary transition-colors text-muted-foreground hover:text-foreground"
            title="Basculer thème"
          >
            {isDark ? <Sun size={15} /> : <Moon size={15} />}
          </button>
        </header>

        {/* Dynamic Page View */}
        <main className="flex-1 overflow-y-auto">
          <Suspense fallback={<PageLoading />}>
            {page === "dashboard" && <DashboardPage onStockClick={() => setPage("stocks")} />}
            {page === "stocks" && <StocksPage onStockClick={() => {}} />}
            {page === "comparison" && renderProtectedPage(<ComparisonPage />)}
            {page === "predictions" && renderProtectedPage(<PredictionsPage />)}
            {page === "sectors" && <SectorsPage />}
            {page === "history" && renderProtectedPage(<HistoryPage isLoggedIn={isLoggedIn} favorites={favorites} />)}
            {page === "settings" && <SettingsPage isLoggedIn={isLoggedIn} userName={user?.username || "Visiteur"} onLogin={() => setPage("login")} onLogout={logout} onUpgrade={() => {}} />}
            {page === "profile" && renderProtectedPage(<ProfilePage />)}
            {page === "login" && <LoginPage onSuccess={() => setPage("dashboard")} onSwitchToRegister={() => setPage("register")} />}
            {page === "register" && <RegisterPage onSuccess={() => setPage("dashboard")} onSwitchToLogin={() => setPage("login")} />}
          </Suspense>
        </main>
      </div>

      {/* Bell Dropdown Backdrop */}
      {bellOpen && (
        <div className="fixed inset-0 z-40" onClick={() => setBellOpen(false)} />
      )}
    </div>
  );
}
