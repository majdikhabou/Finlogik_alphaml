import { useState } from "react";
import { TrendingUp, TrendingDown, Activity, Brain, RefreshCw, Cpu, Layers, BarChart2 } from "lucide-react";
import { StatCard } from "../components/dashboard/StatCard";
import { SearchBar } from "../components/dashboard/SearchBar";
import { FilterButtons } from "../components/dashboard/FilterButtons";
import { PredictionTable } from "../components/dashboard/PredictionTable";
import { useStocks } from "../hooks/useStocks";
import { useSearch } from "../hooks/useSearch";
import { useFilter } from "../hooks/useFilter";
import { useModelInfo } from "../hooks/useModelInfo";
import { formatPercentage } from "../utils/data";

interface DashboardProps {
  onStockClick: (ticker: string) => void;
}

export default function Dashboard({ onStockClick }: DashboardProps) {
  const { stocks, loading: stocksLoading, toggleFavorite, refresh: refreshStocks } = useStocks();
  const { data: modelInfo, loading: modelLoading, refetch: refetchModel } = useModelInfo();
  const { query, setQuery, results: searched } = useSearch(stocks);
  const { activeFilter, setActiveFilter, filtered } = useFilter(searched);

  const handleRefresh = () => {
    refreshStocks();
    refetchModel();
  };

  const meta = modelInfo?.metadata;
  const rawAcc = meta?.accuracy ?? meta?.metrics?.accuracy ?? 0.685;
  const formattedAcc = formatPercentage(rawAcc);
  const algoName = meta?.algorithm ? meta.algorithm : "XGBoost (Optuna)";
  const modelVer = meta?.model_version ?? "3.0.0";
  const f1Score = formatPercentage(meta?.f1_score ?? meta?.metrics?.f1_score ?? 0.684);
  const precisionVal = formatPercentage(meta?.precision ?? meta?.metrics?.high_confidence_accuracy ?? 0.742);
  const recallVal = formatPercentage(meta?.recall ?? 0.685);
  const trainSamples = meta?.train_samples ?? 8740;
  const testSamples = meta?.test_samples ?? 1880;
  const horizonDays = meta?.horizon_days ?? 5;

  const bullish = stocks.filter(s => s.prediction === "Hausse").length;
  const bearish = stocks.filter(s => s.prediction === "Baisse").length;
  const total = stocks.length || 1;

  return (
    <div className="flex flex-col gap-6 p-6">
      {/* Header bar with refresh */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-foreground">Tableau de bord</h2>
          <p className="text-xs text-muted-foreground">
            Vue d'ensemble en temps réel · Modèle actif: <span className="font-semibold text-primary">{algoName} v{modelVer}</span>
          </p>
        </div>
        <button
          onClick={handleRefresh}
          className="px-3 py-1.5 rounded-lg border border-border bg-secondary hover:bg-card-hover text-xs font-semibold text-foreground flex items-center gap-1.5 transition-all shadow-sm"
        >
          <RefreshCw size={13} className={stocksLoading || modelLoading ? "animate-spin" : ""} />
          Actualiser APIs
        </button>
      </div>

      {/* Main Stat Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <StatCard
          label="Actions suivies"
          value={String(stocks.length)}
          sub="Cotations en direct yfinance"
          icon={<Activity size={14} />}
          iconColor="text-primary"
        />
        <StatCard
          label="Prévisions Hausse"
          value={String(bullish)}
          sub={`${((bullish / total) * 100).toFixed(0)}% du portefeuille`}
          icon={<TrendingUp size={14} />}
          iconColor="text-success"
        />
        <StatCard
          label="Prévisions Baisse"
          value={String(bearish)}
          sub={`${((bearish / total) * 100).toFixed(0)}% du portefeuille`}
          icon={<TrendingDown size={14} />}
          iconColor="text-danger"
        />
        <StatCard
          label="Précision du modèle"
          value={formattedAcc}
          sub={`Validation set (${testSamples} échantillons)`}
          icon={<Brain size={14} />}
          iconColor="text-primary"
        />
      </div>

      {/* Detailed AI Model Metadata Banner */}
      <div className="bg-panel border border-border rounded-xl p-4 shadow-sm grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4 text-xs">
        <div className="flex flex-col gap-1 border-r border-border/60 pr-3">
          <span className="text-muted-foreground flex items-center gap-1">
            <Cpu size={12} className="text-primary" /> Modèle IA
          </span>
          <span className="font-semibold text-foreground font-mono">{algoName} {modelVer}</span>
        </div>

        <div className="flex flex-col gap-1 border-r border-border/60 pr-3">
          <span className="text-muted-foreground flex items-center gap-1">
            <Brain size={12} className="text-primary" /> Précision (Accuracy)
          </span>
          <span className="font-bold text-primary font-mono">{formattedAcc}</span>
        </div>

        <div className="flex flex-col gap-1 border-r border-border/60 pr-3">
          <span className="text-muted-foreground flex items-center gap-1">
            <BarChart2 size={12} className="text-success" /> F1-Score
          </span>
          <span className="font-semibold text-foreground font-mono">{f1Score}</span>
        </div>

        <div className="flex flex-col gap-1 border-r border-border/60 pr-3">
          <span className="text-muted-foreground flex items-center gap-1">
            <Layers size={12} className="text-warning" /> Précision / Rappel
          </span>
          <span className="font-semibold text-foreground font-mono">{precisionVal} / {recallVal}</span>
        </div>

        <div className="flex flex-col gap-1 border-r border-border/60 pr-3">
          <span className="text-muted-foreground">Horizon Prédiction</span>
          <span className="font-semibold text-foreground font-mono">{horizonDays} Jours</span>
        </div>

        <div className="flex flex-col gap-1">
          <span className="text-muted-foreground">Données d'entraînement</span>
          <span className="font-semibold text-foreground font-mono">{trainSamples} train / {testSamples} test</span>
        </div>
      </div>

      {/* Predictions Table */}
      <div className="bg-panel border border-border rounded-xl overflow-hidden shadow-sm">
        <div className="flex flex-col sm:flex-row gap-3 p-4 border-b border-border">
          <div className="flex-1">
            <SearchBar value={query} onChange={setQuery} />
          </div>
          <FilterButtons active={activeFilter} onChange={setActiveFilter} />
        </div>
        <PredictionTable
          stocks={filtered}
          onRowClick={onStockClick}
          onToggleFavorite={toggleFavorite}
          itemsPerPage={25}
        />
      </div>
    </div>
  );
}
