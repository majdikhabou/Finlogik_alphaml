import { useState } from "react";
import { Clock, TrendingUp, TrendingDown, Minus, Layers, Activity, RefreshCw } from "lucide-react";
import { useHistory } from "../hooks/useHistory";
import type { UnifiedHistoryItem } from "../types";

interface HistoryProps {
  isLoggedIn?: boolean;
  favorites?: string[];
  plan?: string;
  onLogin?: () => void;
}

const PredIcon = ({ p }: { p?: string }) =>
  p === "Hausse" || p === "BUY" ? <TrendingUp size={12} className="text-success" /> :
  p === "Baisse" || p === "SELL" ? <TrendingDown size={12} className="text-danger" /> :
  <Minus size={12} className="text-warning" />;

export default function History(_props: HistoryProps) {
  const [activeTab, setActiveTab] = useState<"all" | "predictions" | "comparisons">("all");
  const [searchTicker, setSearchTicker] = useState("");
  const { data: historyItems, loading, error, refetch } = useHistory(activeTab);

  const filteredItems = historyItems.filter(item => {
    if (!searchTicker.trim()) return true;
    const term = searchTicker.trim().toUpperCase();
    if (item.ticker && item.ticker.toUpperCase().includes(term)) return true;
    if (item.tickers && item.tickers.some(t => t.toUpperCase().includes(term))) return true;
    return false;
  });

  const totalPredictions = historyItems.filter(h => h.type === "prediction").length;
  const totalComparisons = historyItems.filter(h => h.type === "comparison").length;

  return (
    <div className="flex flex-col gap-6 p-6">
      {/* Header bar */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-foreground">Historique des Signaux & Comparaisons</h2>
          <p className="text-xs text-muted-foreground">
            Journal complet de toutes les inférences IA et analyses comparatives générées par le backend.
          </p>
        </div>
        <button
          onClick={refetch}
          className="px-3 py-1.5 rounded-lg border border-border bg-secondary hover:bg-card-hover text-xs font-semibold text-foreground flex items-center gap-1.5 transition-all shadow-sm"
        >
          <RefreshCw size={13} className={loading ? "animate-spin" : ""} />
          Actualiser
        </button>
      </div>

      {/* Summary Stats Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div className="bg-panel border border-border rounded-xl p-4 flex items-center justify-between shadow-sm">
          <div>
            <p className="text-xs text-muted-foreground">Total Événements</p>
            <p className="text-2xl font-mono font-bold text-foreground mt-1">{historyItems.length}</p>
          </div>
          <Clock size={20} className="text-primary opacity-80" />
        </div>

        <div className="bg-panel border border-border rounded-xl p-4 flex items-center justify-between shadow-sm">
          <div>
            <p className="text-xs text-muted-foreground">Prédictions IA</p>
            <p className="text-2xl font-mono font-bold text-success mt-1">{totalPredictions}</p>
          </div>
          <Activity size={20} className="text-success opacity-80" />
        </div>

        <div className="bg-panel border border-border rounded-xl p-4 flex items-center justify-between shadow-sm">
          <div>
            <p className="text-xs text-muted-foreground">Comparaisons Actifs</p>
            <p className="text-2xl font-mono font-bold text-warning mt-1">{totalComparisons}</p>
          </div>
          <Layers size={20} className="text-warning opacity-80" />
        </div>
      </div>

      {/* Filter Tabs & Search Bar */}
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between border-b border-border pb-3">
        <div className="flex gap-2">
          {[
            { id: "all", label: "Toutes les activités" },
            { id: "predictions", label: "Prédictions" },
            { id: "comparisons", label: "Comparaisons" },
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`px-4 py-2 text-xs font-semibold rounded-lg transition-all ${
                activeTab === tab.id
                  ? "bg-primary text-white shadow-sm"
                  : "bg-secondary text-muted-foreground hover:text-foreground hover:bg-card-hover"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="relative">
          <input
            type="text"
            placeholder="Filtrer par ticker (ex: AAPL)..."
            value={searchTicker}
            onChange={(e) => setSearchTicker(e.target.value)}
            className="w-full sm:w-64 bg-secondary border border-border rounded-lg px-3 py-1.5 text-xs text-foreground placeholder:text-muted-foreground focus:outline-none focus:border-primary/50"
          />
        </div>
      </div>

      {/* Error / Loading / Content */}
      {error && (
        <div className="p-4 bg-danger/10 border border-danger/30 rounded-xl text-danger text-xs font-medium">
          {error}
        </div>
      )}

      {loading ? (
        <div className="flex items-center justify-center py-12 text-xs text-muted-foreground gap-2">
          <RefreshCw size={16} className="animate-spin text-primary" /> Chargement de l'historique...
        </div>
      ) : filteredItems.length === 0 ? (
        <div className="bg-panel border border-border rounded-xl p-12 text-center text-muted-foreground text-xs space-y-2">
          <Clock size={28} className="mx-auto text-muted-foreground/60" />
          <p className="font-semibold text-sm text-foreground">Aucun événement trouvé</p>
          <p>Aucune donnée ne correspond aux critères de recherche.</p>
        </div>
      ) : (
        <div className="bg-panel border border-border rounded-xl overflow-hidden shadow-sm">
          <div className="divide-y divide-border">
            {filteredItems.map(item => (
              <div key={item.id} className="p-4 hover:bg-card-hover transition-colors flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
                <div className="flex items-start gap-3">
                  <div className={`p-2 rounded-lg ${item.type === "prediction" ? "bg-primary/10 text-primary border border-primary/20" : "bg-warning/10 text-warning border border-warning/20"}`}>
                    {item.type === "prediction" ? <Activity size={16} /> : <Layers size={16} />}
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono font-bold text-sm text-foreground">{item.ticker || item.tickers?.join(" / ")}</span>
                      <span className={`px-2 py-0.5 rounded text-[10px] uppercase font-semibold tracking-wider ${item.type === "prediction" ? "bg-primary/15 text-primary" : "bg-warning/15 text-warning"}`}>
                        {item.type === "prediction" ? "Prédiction" : "Comparaison"}
                      </span>
                    </div>

                    <p className="text-muted-foreground mt-1">
                      {item.type === "prediction" ? (
                        <>Prix actuel: <span className="font-mono text-foreground">${item.current_price?.toFixed(2)}</span> → Cible: <span className="font-mono text-foreground">${item.predicted_price?.toFixed(2)}</span> ({item.horizon_days}J)</>
                      ) : (
                        item.summary || `Comparaison multi-actifs (${item.tickers?.length} actions)`
                      )}
                    </p>
                  </div>
                </div>

                <div className="flex sm:flex-col items-end justify-between sm:justify-center gap-1 border-t sm:border-t-0 border-border pt-2 sm:pt-0">
                  <span className="text-[11px] text-muted-foreground font-mono">{item.date}</span>
                  {item.type === "prediction" && item.signal && (
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-secondary border border-border font-semibold font-mono text-[11px]">
                      <PredIcon p={item.signal} />
                      <span className={item.signal === "BUY" ? "text-success" : item.signal === "SELL" ? "text-danger" : "text-warning"}>
                        {item.signal} ({Math.round(item.confidence! > 1 ? item.confidence! : item.confidence! * 100)}%)
                      </span>
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

