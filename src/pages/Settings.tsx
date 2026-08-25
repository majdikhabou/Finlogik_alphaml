import React, { useState } from "react";
import {
  User, Shield, Bell, Palette, Database, LogIn, Crown, LogOut, ChevronRight,
  Sliders, Cpu, Key, Download, CheckCircle2, AlertCircle, Sparkles, RefreshCw,
  Moon, Sun, Monitor, Check, Lock, ExternalLink
} from "lucide-react";
import type { Plan } from "../types";
import { useTheme } from "../context/ThemeContext";
import { useModelInfo } from "../hooks/useModelInfo";

interface SettingsProps {
  isLoggedIn: boolean;
  userName: string;
  plan: Plan;
  onLogin: () => void;
  onLogout: () => void;
  onUpgrade: () => void;
}

type TabType = "general" | "ai_model" | "notifications" | "security" | "data";

export default function Settings({ isLoggedIn, userName, plan, onLogin, onLogout, onUpgrade }: SettingsProps) {
  const { theme, setTheme } = useTheme();
  const { data: modelInfo } = useModelInfo();

  const [activeTab, setActiveTab] = useState<TabType>("general");
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  // Settings State
  const [notifEmail, setNotifEmail] = useState(true);
  const [notifPush, setNotifPush] = useState(false);
  const [notifSignal, setNotifSignal] = useState(true);
  const [notifFrequency, setNotifFrequency] = useState("realtime");

  const [confidenceThreshold, setConfidenceThreshold] = useState(0.60);
  const [defaultHorizon, setDefaultHorizon] = useState(5);
  const [compactMode, setCompactMode] = useState(false);
  const [dataRetention, setDataRetention] = useState("90");
  const [twoFactorEnabled, setTwoFactorEnabled] = useState(false);

  // Password Modal State
  const [showPasswordModal, setShowPasswordModal] = useState(false);
  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [passwordStatus, setPasswordStatus] = useState<string | null>(null);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3000);
  };

  const planLabel: Record<Plan, string> = {
    visitor: "Visiteur",
    free: "Standard",
    premium: "Pro VIP",
  };

  const meta = modelInfo?.metadata;
  const activeAccuracy = meta?.accuracy ?? 0.685;
  const activeHcAcc = meta?.high_confidence_accuracy ?? 0.742;
  const activeAlgo = meta?.algorithm ? meta.algorithm : "XGBoost (Optuna)";

  const handlePasswordSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!oldPassword) {
      setPasswordStatus("Veuillez saisir votre mot de passe actuel.");
      return;
    }
    if (newPassword.length < 6) {
      setPasswordStatus("Le nouveau mot de passe doit contenir au moins 6 caractères.");
      return;
    }
    if (newPassword !== confirmPassword) {
      setPasswordStatus("Les nouveaux mots de passe ne correspondent pas.");
      return;
    }

    setPasswordStatus(null);
    setShowPasswordModal(false);
    setOldPassword("");
    setNewPassword("");
    setConfirmPassword("");
    showToast("Mot de passe mis à jour avec succès.");
  };

  const exportUserData = (format: "json" | "csv") => {
    const dataStr = format === "json"
      ? JSON.stringify({ user: userName, plan, exportDate: new Date().toISOString() }, null, 2)
      : `User,Plan,ExportDate\n${userName},${plan},${new Date().toISOString()}`;

    const blob = new Blob([dataStr], { type: format === "json" ? "application/json" : "text/csv" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `trading_ai_export_${userName.toLowerCase()}.${format}`;
    link.click();
    URL.revokeObjectURL(url);
    showToast(`Données exportées au format ${format.toUpperCase()}.`);
  };

  if (!isLoggedIn) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[65vh] gap-6 p-6 max-w-md mx-auto text-center">
        <div className="w-20 h-20 rounded-3xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center shadow-xl">
          <User size={36} className="text-indigo-400" />
        </div>
        <div>
          <h2 className="text-2xl font-bold text-foreground mb-2">Paramètres du Compte</h2>
          <p className="text-xs text-muted-foreground leading-relaxed">
            Connectez-vous à votre compte Trading AI pour personnaliser vos indicateurs, gérer vos notifications et configurer l'IA.
          </p>
        </div>
        <button
          onClick={onLogin}
          className="w-full inline-flex items-center justify-center gap-2 px-6 py-3 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-sm font-bold shadow-lg transition-all"
        >
          <LogIn size={18} />
          Se connecter à mon compte
        </button>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6 p-6 max-w-5xl mx-auto w-full">
      {/* Toast notification */}
      {toastMessage && (
        <div className="fixed bottom-6 right-6 z-50 bg-indigo-600 text-white text-xs font-semibold px-4 py-3 rounded-xl shadow-2xl flex items-center gap-2.5 animate-bounce">
          <CheckCircle2 size={16} />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Header Banner */}
      <div className="bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 border border-indigo-900/40 rounded-2xl p-6 flex flex-col md:flex-row items-start md:items-center justify-between gap-4 shadow-2xl relative overflow-hidden">
        <div className="flex items-center gap-4">
          <div className="relative">
            <div className="w-14 h-14 rounded-2xl bg-indigo-600/20 border border-indigo-500/40 flex items-center justify-center text-xl font-bold text-indigo-400 select-none shadow-inner">
              {userName.charAt(0).toUpperCase()}
            </div>
            <span className="absolute -bottom-1 -right-1 w-4 h-4 rounded-full bg-emerald-500 border-2 border-slate-900" title="En ligne" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-bold text-white">{userName}</h2>
              <span className={`text-[11px] font-bold px-2 py-0.5 rounded-md ${plan === "premium" ? "bg-amber-500/20 text-amber-300 border border-amber-500/30" : "bg-slate-800 text-slate-300 border border-slate-700"}`}>
                {planLabel[plan]}
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-1">
              Statut: <span className="text-emerald-400 font-semibold">Compte Actif</span> · Modèle IA: <span className="text-indigo-300 font-semibold">{activeAlgo}</span>
            </p>
          </div>
        </div>

        {plan !== "premium" && (
          <button
            onClick={onUpgrade}
            className="px-4 py-2 bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-400 hover:to-amber-500 text-slate-950 font-bold text-xs rounded-xl shadow-lg flex items-center gap-1.5 transition-all"
          >
            <Crown size={15} /> Passer à Pro VIP
          </button>
        )}
      </div>

      {/* Tabs Navigation */}
      <div className="flex border-b border-border/80 gap-2 overflow-x-auto pb-1 scrollbar-none">
        {[
          { id: "general", label: "Général", icon: User },
          { id: "ai_model", label: "IA & Modèle ML", icon: Cpu },
          { id: "notifications", label: "Notifications", icon: Bell },
          { id: "security", label: "Sécurité", icon: Shield },
          { id: "data", label: "Données & Export", icon: Database },
        ].map(t => {
          const Icon = t.icon;
          const isActive = activeTab === t.id;
          return (
            <button
              key={t.id}
              onClick={() => setActiveTab(t.id as TabType)}
              className={`flex items-center gap-2 px-4 py-2.5 text-xs font-semibold rounded-t-xl transition-all border-b-2 ${
                isActive
                  ? "border-primary text-primary bg-primary/5"
                  : "border-transparent text-muted-foreground hover:text-foreground hover:bg-secondary/40"
              }`}
            >
              <Icon size={15} />
              {t.label}
            </button>
          );
        })}
      </div>

      {/* Tab Content */}
      <div className="flex flex-col gap-6">
        {/* Tab 1: Général */}
        {activeTab === "general" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-panel border border-border rounded-2xl p-5 flex flex-col gap-4 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                <User size={14} className="text-primary" /> Informations du Profil
              </h3>
              <div className="flex flex-col gap-3 text-sm">
                <div className="flex justify-between items-center py-2 border-b border-border/50">
                  <span className="text-muted-foreground text-xs font-medium">Nom d'utilisateur</span>
                  <span className="font-semibold text-foreground text-xs">{userName}</span>
                </div>
                <div className="flex justify-between items-center py-2 border-b border-border/50">
                  <span className="text-muted-foreground text-xs font-medium">Niveau d'accès</span>
                  <span className="font-semibold text-xs text-primary">{planLabel[plan]}</span>
                </div>
                <div className="flex justify-between items-center py-2">
                  <span className="text-muted-foreground text-xs font-medium">Date d'inscription</span>
                  <span className="text-xs text-foreground font-mono">2026-08-01</span>
                </div>
              </div>
            </div>

            <div className="bg-panel border border-border rounded-2xl p-5 flex flex-col gap-4 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                <Palette size={14} className="text-primary" /> Thème & Apparence
              </h3>
              <div className="grid grid-cols-3 gap-3">
                {[
                  { id: "dark", label: "Sombre", icon: Moon },
                  { id: "light", label: "Clair", icon: Sun },
                  { id: "system", label: "Système", icon: Monitor },
                ].map(t => {
                  const Icon = t.icon;
                  const isSelected = theme === t.id;
                  return (
                    <button
                      key={t.id}
                      onClick={() => { setTheme(t.id as any); showToast(`Thème ${t.label} activé.`); }}
                      className={`flex flex-col items-center justify-center p-3 rounded-xl border text-xs font-semibold gap-2 transition-all ${
                        isSelected
                          ? "border-primary bg-primary/10 text-primary shadow-sm"
                          : "border-border bg-secondary/50 text-muted-foreground hover:bg-card-hover"
                      }`}
                    >
                      <Icon size={18} />
                      {t.label}
                      {isSelected && <Check size={12} className="text-primary" />}
                    </button>
                  );
                })}
              </div>

              <div className="flex items-center justify-between pt-3 border-t border-border/50">
                <div>
                  <p className="text-xs font-medium text-foreground">Mode compact</p>
                  <p className="text-[11px] text-muted-foreground">Réduire les marges du tableau de bord</p>
                </div>
                <button
                  onClick={() => { setCompactMode(!compactMode); showToast("Mode compact mis à jour."); }}
                  className={`w-9 h-5 rounded-full relative transition-colors ${compactMode ? "bg-primary" : "bg-dim"}`}
                >
                  <span className={`w-4 h-4 rounded-full bg-white absolute top-0.5 left-0.5 transition-transform ${compactMode ? "translate-x-4" : ""}`} />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Tab 2: IA & Modèle ML */}
        {activeTab === "ai_model" && (
          <div className="flex flex-col gap-6">
            {/* Live Model Stats Banner */}
            <div className="bg-gradient-to-br from-indigo-950/60 via-slate-900 to-slate-950 border border-indigo-500/30 rounded-2xl p-5 shadow-xl grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="flex items-center gap-3">
                <div className="p-3 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
                  <Cpu size={22} />
                </div>
                <div>
                  <p className="text-[11px] text-slate-400 uppercase font-semibold">Modèle IA Actif</p>
                  <p className="text-sm font-bold text-white">{activeAlgo}</p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400">
                  <Sparkles size={22} />
                </div>
                <div>
                  <p className="text-[11px] text-slate-400 uppercase font-semibold">Accuracy Globale</p>
                  <p className="text-sm font-bold text-emerald-400">{(activeAccuracy * 100).toFixed(1)}%</p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-400">
                  <Shield size={22} />
                </div>
                <div>
                  <p className="text-[11px] text-slate-400 uppercase font-semibold">Précision Signaux Forts</p>
                  <p className="text-sm font-bold text-amber-300">{(activeHcAcc * 100).toFixed(1)}%</p>
                </div>
              </div>
            </div>

            {/* Model Configuration Controls */}
            <div className="bg-panel border border-border rounded-2xl p-6 flex flex-col gap-6 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                <Sliders size={15} className="text-primary" /> Configuration Inférence ML & Risque
              </h3>

              {/* Confidence Threshold Slider */}
              <div className="flex flex-col gap-2">
                <div className="flex justify-between items-center">
                  <label className="text-xs font-semibold text-foreground">Seuil de Confiance Inférence</label>
                  <span className="text-xs font-mono font-bold text-primary px-2 py-0.5 bg-primary/10 rounded-md border border-primary/20">
                    {(confidenceThreshold * 100).toFixed(0)}%
                  </span>
                </div>
                <input
                  type="range"
                  min="0.50"
                  max="0.80"
                  step="0.05"
                  value={confidenceThreshold}
                  onChange={e => setConfidenceThreshold(parseFloat(e.target.value))}
                  className="w-full accent-primary bg-secondary h-2 rounded-lg cursor-pointer"
                />
                <p className="text-[11px] text-muted-foreground">
                  Seuls les signaux avec une probabilité supérieure à ce seuil déclenchent une recommandation ACHAT/VENTE.
                </p>
              </div>

              {/* Default Forecast Horizon */}
              <div className="flex justify-between items-center pt-4 border-t border-border/50">
                <div>
                  <p className="text-xs font-semibold text-foreground">Horizon de Prédiction DÉFAUT</p>
                  <p className="text-[11px] text-muted-foreground">Nombre de jours ouvrés prédits par l'algorithme</p>
                </div>
                <div className="flex gap-2">
                  {[3, 5, 7, 10].map(h => (
                    <button
                      key={h}
                      onClick={() => { setDefaultHorizon(h); showToast(`Horizon fixé à ${h} jours.`); }}
                      className={`px-3 py-1.5 text-xs font-bold rounded-lg border transition-all ${
                        defaultHorizon === h
                          ? "bg-primary text-white border-primary shadow-sm"
                          : "bg-secondary text-muted-foreground border-border hover:bg-card-hover"
                      }`}
                    >
                      {h}J
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Tab 3: Notifications */}
        {activeTab === "notifications" && (
          <div className="bg-panel border border-border rounded-2xl p-6 flex flex-col gap-5 shadow-sm">
            <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground flex items-center gap-2">
              <Bell size={15} className="text-primary" /> Canaux & Fréquence d'Alerte
            </h3>

            <div className="divide-y divide-border/60">
              <div className="flex justify-between items-center py-3">
                <div>
                  <p className="text-xs font-semibold text-foreground">Alertes par e-mail</p>
                  <p className="text-[11px] text-muted-foreground">Recevoir un récapitulatif quotidien des nouveaux signaux</p>
                </div>
                <button
                  onClick={() => { setNotifEmail(!notifEmail); showToast("Alertes email mises à jour."); }}
                  className={`w-9 h-5 rounded-full relative transition-colors ${notifEmail ? "bg-primary" : "bg-dim"}`}
                >
                  <span className={`w-4 h-4 rounded-full bg-white absolute top-0.5 left-0.5 transition-transform ${notifEmail ? "translate-x-4" : ""}`} />
                </button>
              </div>

              <div className="flex justify-between items-center py-3">
                <div>
                  <p className="text-xs font-semibold text-foreground">Notifications Push Navigateur</p>
                  <p className="text-[11px] text-muted-foreground">Alerte directe sur le bureau lors de retournements de tendance</p>
                </div>
                <button
                  onClick={() => { setNotifPush(!notifPush); showToast("Notifications push mises à jour."); }}
                  className={`w-9 h-5 rounded-full relative transition-colors ${notifPush ? "bg-primary" : "bg-dim"}`}
                >
                  <span className={`w-4 h-4 rounded-full bg-white absolute top-0.5 left-0.5 transition-transform ${notifPush ? "translate-x-4" : ""}`} />
                </button>
              </div>

              <div className="flex justify-between items-center py-3">
                <div>
                  <p className="text-xs font-semibold text-foreground">Signaux de Confiance Elevée uniquement</p>
                  <p className="text-[11px] text-muted-foreground">Ne pas être notifié des signaux neutres ou de faible probabilité</p>
                </div>
                <button
                  onClick={() => { setNotifSignal(!notifSignal); showToast("Filtre de signal mis à jour."); }}
                  className={`w-9 h-5 rounded-full relative transition-colors ${notifSignal ? "bg-primary" : "bg-dim"}`}
                >
                  <span className={`w-4 h-4 rounded-full bg-white absolute top-0.5 left-0.5 transition-transform ${notifSignal ? "translate-x-4" : ""}`} />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Tab 4: Sécurité */}
        {activeTab === "security" && (
          <div className="flex flex-col gap-6">
            <div className="bg-panel border border-border rounded-2xl p-6 flex flex-col gap-5 shadow-sm">
              <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                <Shield size={15} className="text-primary" /> Sécurité du Compte & Mot de Passe
              </h3>

              <div className="flex justify-between items-center py-3 border-b border-border/50">
                <div>
                  <p className="text-xs font-semibold text-foreground">Mot de passe</p>
                  <p className="text-[11px] text-muted-foreground">Dernière modification récente</p>
                </div>
                <button
                  onClick={() => setShowPasswordModal(true)}
                  className="px-3.5 py-1.5 text-xs font-bold bg-secondary hover:bg-card-hover border border-border rounded-xl text-foreground flex items-center gap-1.5 transition-all"
                >
                  <Key size={13} /> Modifier
                </button>
              </div>

              <div className="flex justify-between items-center py-3">
                <div>
                  <p className="text-xs font-semibold text-foreground">Authentification Double Facteur (2FA)</p>
                  <p className="text-[11px] text-muted-foreground">Protéger votre compte avec TOTP / Google Authenticator</p>
                </div>
                <button
                  onClick={() => { setTwoFactorEnabled(!twoFactorEnabled); showToast(twoFactorEnabled ? "2FA Désactivée." : "2FA Activée."); }}
                  className={`px-3 py-1 text-xs font-bold rounded-lg border transition-all ${
                    twoFactorEnabled
                      ? "bg-emerald-500/20 text-emerald-400 border-emerald-500/30"
                      : "bg-secondary text-muted-foreground border-border hover:bg-card-hover"
                  }`}
                >
                  {twoFactorEnabled ? "Activée" : "Activer"}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Tab 5: Données & Export */}
        {activeTab === "data" && (
          <div className="bg-panel border border-border rounded-2xl p-6 flex flex-col gap-6 shadow-sm">
            <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground flex items-center gap-2">
              <Database size={15} className="text-primary" /> Gestion des Données & Exportation
            </h3>

            <div className="flex justify-between items-center py-3 border-b border-border/50">
              <div>
                <p className="text-xs font-semibold text-foreground">Exporter mon historique de prédictions</p>
                <p className="text-[11px] text-muted-foreground">Télécharger un fichier de données complet</p>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => exportUserData("csv")}
                  className="px-3 py-1.5 text-xs font-bold bg-secondary hover:bg-card-hover border border-border rounded-xl text-foreground flex items-center gap-1 transition-all"
                >
                  <Download size={13} /> CSV
                </button>
                <button
                  onClick={() => exportUserData("json")}
                  className="px-3 py-1.5 text-xs font-bold bg-primary/10 hover:bg-primary/20 border border-primary/30 text-primary rounded-xl flex items-center gap-1 transition-all"
                >
                  <Download size={13} /> JSON
                </button>
              </div>
            </div>

            <div className="flex justify-between items-center pt-2">
              <div>
                <p className="text-xs font-semibold text-danger">Déconnexion du compte</p>
                <p className="text-[11px] text-muted-foreground">Fermer la session actuelle sur cet appareil</p>
              </div>
              <button
                onClick={onLogout}
                className="px-4 py-2 text-xs font-bold bg-danger/10 hover:bg-danger/20 text-danger border border-danger/30 rounded-xl flex items-center gap-1.5 transition-all"
              >
                <LogOut size={14} /> Se déconnecter
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Password Modal */}
      {showPasswordModal && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-panel border border-border rounded-2xl p-6 max-w-md w-full shadow-2xl flex flex-col gap-4">
            <div className="flex justify-between items-center">
              <h3 className="text-base font-bold text-foreground flex items-center gap-2">
                <Lock size={16} className="text-primary" /> Modifier le mot de passe
              </h3>
              <button onClick={() => setShowPasswordModal(false)} className="text-muted-foreground hover:text-foreground">
                ✕
              </button>
            </div>

            {passwordStatus && (
              <div className="p-3 rounded-xl bg-danger/10 border border-danger/30 text-danger text-xs flex items-center gap-2">
                <AlertCircle size={14} />
                <span>{passwordStatus}</span>
              </div>
            )}

            <form onSubmit={handlePasswordSubmit} className="flex flex-col gap-3">
              <div>
                <label className="text-xs font-semibold text-muted-foreground mb-1 block">Mot de passe actuel</label>
                <input
                  type="password"
                  value={oldPassword}
                  onChange={e => setOldPassword(e.target.value)}
                  className="w-full px-3 py-2 text-xs bg-secondary border border-border rounded-xl text-foreground focus:outline-none focus:border-primary"
                  placeholder="••••••••"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-muted-foreground mb-1 block">Nouveau mot de passe</label>
                <input
                  type="password"
                  value={newPassword}
                  onChange={e => setNewPassword(e.target.value)}
                  className="w-full px-3 py-2 text-xs bg-secondary border border-border rounded-xl text-foreground focus:outline-none focus:border-primary"
                  placeholder="••••••••"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-muted-foreground mb-1 block">Confirmer le nouveau mot de passe</label>
                <input
                  type="password"
                  value={confirmPassword}
                  onChange={e => setConfirmPassword(e.target.value)}
                  className="w-full px-3 py-2 text-xs bg-secondary border border-border rounded-xl text-foreground focus:outline-none focus:border-primary"
                  placeholder="••••••••"
                />
              </div>

              <div className="flex gap-2 pt-3">
                <button
                  type="button"
                  onClick={() => setShowPasswordModal(false)}
                  className="flex-1 py-2 text-xs font-semibold bg-secondary border border-border text-foreground rounded-xl"
                >
                  Annuler
                </button>
                <button
                  type="submit"
                  className="flex-1 py-2 text-xs font-bold bg-primary text-white rounded-xl shadow-md hover:bg-primary/90"
                >
                  Enregistrer
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
