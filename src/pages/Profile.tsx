import React, { useState } from "react";
import { User as UserIcon, Mail, Lock, Trash2, Save, CheckCircle, AlertCircle, Calendar } from "lucide-react";
import { useAuth } from "../hooks/useAuth";

export const Profile: React.FC = () => {
  const { user, updateUser, deleteAccount, logout } = useAuth();
  
  const [username, setUsername] = useState(user?.username || "");
  const [email, setEmail] = useState(user?.email || "");
  const [password, setPassword] = useState("");
  
  const [statusMsg, setStatusMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);
  const [loading, setLoading] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);

  if (!user) {
    return (
      <div className="flex flex-col items-center justify-center h-64 text-center">
        <p className="text-sm text-muted-foreground">Veuillez vous connecter pour voir votre profil.</p>
      </div>
    );
  }

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatusMsg(null);
    setLoading(true);

    try {
      const updatePayload: { username?: string; email?: string; password?: string } = {};
      if (username !== user.username) updatePayload.username = username;
      if (email !== user.email) updatePayload.email = email;
      if (password.trim()) updatePayload.password = password;

      if (Object.keys(updatePayload).length === 0) {
        setStatusMsg({ type: "success", text: "Aucune modification détectée." });
        setLoading(false);
        return;
      }

      await updateUser(updatePayload);
      setPassword("");
      setStatusMsg({ type: "success", text: "Profil mis à jour avec succès !" });
    } catch (err: any) {
      setStatusMsg({ type: "error", text: err.message || "Erreur lors de la mise à jour du profil." });
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    try {
      await deleteAccount();
    } catch (err: any) {
      setStatusMsg({ type: "error", text: err.message || "Impossible de supprimer le compte." });
    }
  };

  return (
    <div className="p-4 sm:p-6 max-w-4xl mx-auto space-y-6">
      {/* Profil Header */}
      <div className="bg-panel border border-border rounded-2xl p-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-xl">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl bg-primary/15 border border-primary/30 flex items-center justify-center text-xl font-bold text-primary">
            {user.username.charAt(0).toUpperCase()}
          </div>
          <div>
            <h1 className="text-xl font-bold text-foreground">{user.username}</h1>
            <p className="text-xs text-muted-foreground">{user.email}</p>
            <div className="flex items-center gap-1.5 text-[11px] text-muted-foreground mt-1">
              <Calendar size={12} />
              <span>Membre depuis le {new Date(user.created_at).toLocaleDateString("fr-FR")}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Formulaire de modification */}
      <div className="bg-panel border border-border rounded-2xl p-6 shadow-xl space-y-5">
        <h2 className="text-base font-semibold text-foreground border-b border-border pb-3">
          Informations personnelles
        </h2>

        {statusMsg && (
          <div
            className={[
              "p-3 rounded-lg text-xs flex items-center gap-2",
              statusMsg.type === "success"
                ? "bg-success/10 border border-success/30 text-success"
                : "bg-danger/10 border border-danger/30 text-danger"
            ].join(" ")}
          >
            {statusMsg.type === "success" ? <CheckCircle size={16} /> : <AlertCircle size={16} />}
            <span>{statusMsg.text}</span>
          </div>
        )}

        <form onSubmit={handleUpdate} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-foreground mb-1">Nom d'utilisateur</label>
              <div className="relative">
                <UserIcon size={16} className="absolute left-3 top-3 text-muted-foreground" />
                <input
                  type="text"
                  required
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="w-full bg-secondary border border-border rounded-lg pl-9 pr-3 py-2.5 text-sm text-foreground focus:outline-none focus:border-primary/50"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-foreground mb-1">Adresse E-mail</label>
              <div className="relative">
                <Mail size={16} className="absolute left-3 top-3 text-muted-foreground" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full bg-secondary border border-border rounded-lg pl-9 pr-3 py-2.5 text-sm text-foreground focus:outline-none focus:border-primary/50"
                />
              </div>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-foreground mb-1">
              Nouveau mot de passe (laisser vide pour ne pas modifier)
            </label>
            <div className="relative">
              <Lock size={16} className="absolute left-3 top-3 text-muted-foreground" />
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full bg-secondary border border-border rounded-lg pl-9 pr-3 py-2.5 text-sm text-foreground focus:outline-none focus:border-primary/50"
              />
            </div>
          </div>

          <div className="flex items-center justify-end pt-2">
            <button
              type="submit"
              disabled={loading}
              className="inline-flex items-center gap-2 px-5 py-2.5 bg-primary hover:bg-primary/90 text-white font-semibold rounded-lg text-sm transition-colors disabled:opacity-50"
            >
              <Save size={15} />
              {loading ? "Enregistrement..." : "Sauvegarder"}
            </button>
          </div>
        </form>
      </div>

      {/* Zone dangereuse - Suppression de compte */}
      <div className="bg-panel border border-danger/30 rounded-2xl p-6 shadow-xl space-y-4">
        <h2 className="text-base font-semibold text-danger flex items-center gap-2">
          <Trash2 size={18} />
          Zone Dangereuse
        </h2>
        <p className="text-xs text-muted-foreground">
          La suppression de votre compte entraînera l'effacement définitif de toutes vos prédictions et comparaisons sauvegardées.
        </p>

        {!showDeleteConfirm ? (
          <button
            onClick={() => setShowDeleteConfirm(true)}
            className="px-4 py-2 bg-danger/10 border border-danger/30 text-danger hover:bg-danger hover:text-white rounded-lg text-xs font-semibold transition-colors"
          >
            Supprimer mon compte
          </button>
        ) : (
          <div className="p-4 rounded-xl bg-danger/10 border border-danger/40 space-y-3">
            <p className="text-xs font-semibold text-danger">Êtes-vous absolument sûr ? Cette action est irréversible.</p>
            <div className="flex items-center gap-3">
              <button
                onClick={handleDelete}
                className="px-4 py-2 bg-danger text-white rounded-lg text-xs font-semibold hover:bg-danger/90 transition-colors"
              >
                Oui, supprimer définitivement
              </button>
              <button
                onClick={() => setShowDeleteConfirm(false)}
                className="px-4 py-2 bg-secondary text-foreground rounded-lg text-xs font-semibold hover:bg-card-hover transition-colors"
              >
                Annuler
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Profile;
