import React, { useState, useEffect, useMemo } from "react";
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend,
} from "recharts";
import { X, RefreshCw, Layers, Activity, TrendingUp, TrendingDown, MinusCircle } from "lucide-react";
import stocksApi from "../api/stocksApi";
import comparisonApi from "../api/comparisonApi";
import type { ComparisonItem } from "../types";
import { STOCKS, generatePriceHistory } from "../utils/data";
import { tickerColor } from "../utils/helpers";

const MAX_STOCKS = 5;
const ALL_TICKERS = Array.from(new Set([...STOCKS.map(s => s.ticker), "AAPL", "MSFT", "NVDA", "TSLA", "GOOGL", "AMZN", "META", "BTC-USD", "ETH-USD"]));

/* Normalize price array to 100-base (0% relative return) */
function normalize(prices: number[]): number[] {
  if (!prices.length) return [];
  const base = prices[0] || 1;
  return prices.map(p => +(((p / base) * 100) - 100).toFixed(2));
}

function pearson(a: number[], b: number[]): number {
  const n = Math.min(a.length, b.length);
  if (n <= 1) return 1;
  const meanA = a.slice(0, n).reduce((s, v) => s + v, 0) / n;
  const meanB = b.slice(0, n).reduce((s, v) => s + v, 0) / n;
  let num = 0, da = 0, db = 0;
  for (let i = 0; i < n; i++) {
    const ai = a[i] - meanA, bi = b[i] - meanB;
    num += ai * bi; da += ai * ai; db += bi * bi;
  }
  return da && db ? +(num / Math.sqrt(da * db)).toFixed(2) : 1;
}

export default function Comparison() {
  const [selected, setSelected] = useState<string[]>(["AAPL", "MSFT", "NVDA"]);
  const [period, setPeriod] = useState<string>("30d");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState<boolean>(true);
  const [stockHistories, setStockHistories] = useState<Record<string, { date: string; close: number }[]>>({});
  const [comparisonResults, setComparisonResults] = useState<ComparisonItem[]>([]);

  useEffect(() => {
    fetchHistoriesAndComparison();
  }, [selected, period]);

  const fetchHistoriesAndComparison = async () => {
    setLoading(true);
    const newHistories: Record<string, { date: string; close: number }[]> = {};

    // 1. Fetch yFinance price history for chart
    await Promise.all(
      selected.map(async (ticker) => {
        try {
          const res = await stocksApi.getHistory(ticker, period, "1d");
          if (res && res.data && res.data.length > 0) {
            newHistories[ticker] = res.data.map(d => ({ date: d.date, close: d.close }));
          } else {
            const fallback = generatePriceHistory(150, 30, 1);
            newHistories[ticker] = fallback.map(f => ({ date: f.date, close: f.close }));
          }
        } catch (err) {
          console.warn(`Could not fetch history for ${ticker}, using fallback:`, err);
          const fallback = generatePriceHistory(150, 30, 1);
          newHistories[ticker] = fallback.map(f => ({ date: f.date, close: f.close }));
        }
      })
    );

    // 2. Fetch live ML model comparison predictions from FastAPI backend (/api/comparison)
    try {
      const compRes = await comparisonApi.compare(selected);
      if (compRes && compRes.results) {
        setComparisonResults(compRes.results);
      }
    } catch (err) {
      console.warn("Could not fetch comparison API predictions:", err);
    }

    setStockHistories(newHistories);
    setLoading(false);
  };

  const add = (ticker: string) => {
    if (selected.includes(ticker) || selected.length >= MAX_STOCKS) return;
    setSelected(prev => [...prev, ticker]);
    setSearch("");
  };

  const remove = (ticker: string) => setSelected(prev => prev.filter(t => t !== ticker));

  const suggestions = search
    ? ALL_TICKERS.filter(t => t.toLowerCase().startsWith(search.toLowerCase()) && !selected.includes(t)).slice(0, 8)
    : [];

  /* Build normalized chart data from real API histories */
  const chartData = useMemo(() => {
    if (!selected.length || loading) return [];

    const seriesMap: Record<string, number[]> = {};
    const datesMap: Record<string, string[]> = {};

    selected.forEach(ticker => {
      const hist = stockHistories[ticker] || [];
      if (hist.length > 0) {
        seriesMap[ticker] = normalize(hist.map(h => h.close));
        datesMap[ticker] = hist.map(h => h.date);
      }
    });

    const primaryTicker = selected.find(t => datesMap[t]?.length) || selected[0];
    const dates = datesMap[primaryTicker] || [];

    return dates.map((date, i) => {
      const row: Record<string, any> = { date };
      selected.forEach(t => {
        const series = seriesMap[t];
        row[t] = series && i < series.length ? series[i] : null;
      });
      return row;
    });
  }, [selected, stockHistories, loading]);

  /* Raw price series for Pearson correlation calculation */
  const rawSeries = useMemo(() => {
    const map: Record<string, number[]> = {};
    selected.forEach(ticker => {
      const hist = stockHistories[ticker] || [];
      map[ticker] = hist.map(h => h.close);
    });
    return map;
  }, [selected, stockHistories]);

  const corrColor = (v: number) => {
    if (v >= 0.7) return "bg-emerald-500/20 text-emerald-400 font-bold border border-emerald-500/30";
    if (v >= 0.3) return "bg-amber-500/20 text-amber-400 font-semibold border border-amber-500/30";
    if (v >= -0.3) return "bg-slate-800 text-slate-300 border border-slate-700";
    return "bg-rose-500/20 text-rose-400 font-semibold border border-rose-500/30";
  };

  const PERIOD_OPTIONS = [
    { label: "7J", value: "7d" },
    { label: "30J", value: "30d" },
    { label: "90J", value: "3mo" },
    { label: "1 An", value: "1y" },
  ];

  return (
    <div className="flex flex-col gap-6 p-6 max-w-7xl mx-auto">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 p-6 rounded-2xl border border-indigo-900/50 shadow-2xl">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <Layers className="w-6 h-6 text-indigo-400" /> Comparaison Multi-Actifs yFinance En Temps Réel
          </h1>
          <p className="text-xs text-slate-300 mt-1">
            Visualisez la performance relative normalisée en base 100 et la corrélation statistique entre vos actions.
          </p>
        </div>

        {loading && (
          <div className="flex items-center gap-2 text-xs font-semibold text-indigo-400 bg-indigo-500/10 px-3 py-1.5 rounded-xl border border-indigo-500/30">
            <RefreshCw className="w-4 h-4 animate-spin" /> Chargement des données yfinance...
          </div>
        )}
      </div>

      {/* Controls */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between shadow-xl">
        {/* Selector */}
        <div className="flex-1 flex flex-col gap-2">
          <p className="text-xs text-slate-400 font-semibold uppercase tracking-wider">
            Actions sélectionnées ({selected.length}/{MAX_STOCKS})
          </p>
          <div className="flex flex-wrap gap-2">
            {selected.map(t => (
              <span key={t} className="inline-flex items-center gap-1 text-xs font-mono font-bold px-3 py-1.5 rounded-xl bg-slate-800 border border-slate-700 shadow-sm">
                <span style={{ color: tickerColor(t) }}>{t}</span>
                <button onClick={() => remove(t)} className="text-slate-400 hover:text-rose-400 ml-1 transition-colors">
                  <X size={12} />
                </button>
              </span>
            ))}
            {selected.length < MAX_STOCKS && (
              <div className="relative">
                <input
                  type="text"
                  value={search}
                  onChange={e => setSearch(e.target.value)}
                  placeholder="+ Ajouter ticker…"
                  className="h-8 text-xs px-3 rounded-xl bg-slate-800 border border-slate-700 text-white placeholder:text-slate-500 focus:outline-none focus:border-indigo-500 w-32 font-mono uppercase"
                />
                {suggestions.length > 0 && (
                  <div className="absolute top-full mt-1 left-0 z-30 bg-slate-900 border border-slate-700 rounded-xl shadow-2xl min-w-[120px] overflow-hidden">
                    {suggestions.map(t => (
                      <button key={t} onClick={() => add(t)} className="w-full text-left px-3 py-2 text-xs font-mono text-slate-200 hover:bg-indigo-600 hover:text-white transition-colors">
                        {t}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Period selection buttons */}
        <div className="flex gap-1.5 bg-slate-800/80 p-1.5 rounded-xl border border-slate-700">
          {PERIOD_OPTIONS.map(o => (
            <button
              key={o.value}
              onClick={() => setPeriod(o.value)}
              className={`px-3 py-1.5 text-xs font-semibold rounded-lg transition-all ${
                period === o.value
                  ? "bg-indigo-600 text-white shadow-md"
                  : "text-slate-400 hover:text-white hover:bg-slate-700/60"
              }`}
            >
              {o.label}
            </button>
          ))}
        </div>
      </div>

      {/* Chart */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-white flex items-center gap-2">
            <Activity className="w-5 h-5 text-emerald-400" />
            Prix Normalisé en Base 100 (Évolution en %)
          </h3>
          <span className="text-xs text-slate-400 font-mono">Base 100 = 0% au premier point</span>
        </div>

        <div className="h-[340px]">
          {loading ? (
            <div className="h-full flex items-center justify-center text-slate-400 text-sm gap-2">
              <RefreshCw className="w-5 h-5 animate-spin text-indigo-400" /> Récupération des cours en direct...
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData} margin={{ top: 10, right: 10, bottom: 0, left: -10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.4} />
                <XAxis dataKey="date" tick={{ fill: "#94a3b8", fontSize: 11 }} axisLine={false} tickLine={false} minTickGap={20} />
                <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} axisLine={false} tickLine={false} tickFormatter={v => `${v > 0 ? "+" : ""}${v}%`} />
                <Tooltip
                  content={({ active, payload, label }: any) =>
                    active && payload?.length ? (
                      <div className="bg-slate-900/95 border border-slate-700 rounded-xl p-3 shadow-2xl text-xs space-y-1.5 backdrop-blur-md">
                        <p className="text-slate-400 font-semibold border-b border-slate-800 pb-1">{label}</p>
                        {payload.map((p: any) => (
                          <div key={p.dataKey} className="flex justify-between gap-4">
                            <span style={{ color: p.stroke }} className="font-mono font-bold">{p.dataKey}</span>
                            <span className={p.value >= 0 ? "text-emerald-400 font-bold" : "text-rose-400 font-bold"}>
                              {p.value >= 0 ? "+" : ""}{p.value}%
                            </span>
                          </div>
                        ))}
                      </div>
                    ) : null
                  }
                />
                <Legend wrapperStyle={{ fontSize: 12, paddingTop: 10 }} />
                {selected.map(t => (
                  <Line key={t} type="monotone" dataKey={t} stroke={tickerColor(t)} strokeWidth={2.5} dot={false} />
                ))}
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      {/* Dynamic Backend ML Prediction Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {selected.map(ticker => {
          const comp = comparisonResults.find(c => c.ticker.toUpperCase() === ticker.toUpperCase());
          const price = comp ? comp.current_price : (stockHistories[ticker]?.[stockHistories[ticker].length - 1]?.close || 150);
          const pred = comp ? comp.prediction : "Chargement…";
          const signal = comp ? comp.signal : (pred === "Hausse" ? "BUY" : pred === "Baisse" ? "SELL" : pred === "Stabilité" ? "HOLD" : "—");
          const dayChange = comp?.day_change ?? 0.0;
          const conf = comp ? Math.round(comp.confidence > 1 ? comp.confidence : comp.confidence * 100) : 0;

          const isBullish = pred === "Hausse" || signal === "BUY";
          const isBearish = pred === "Baisse" || signal === "SELL";

          return (
            <div key={ticker} className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-xl flex flex-col justify-between hover:border-slate-700 transition-all">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: tickerColor(ticker) }} />
                  <span className="font-mono font-bold text-white text-base">{ticker}</span>
                </div>
                <span className="text-xs text-slate-400 font-mono">Signal Modèle: <strong className={isBullish ? "text-emerald-400" : isBearish ? "text-rose-400" : "text-amber-400"}>{signal}</strong></span>
              </div>

              <div className="my-2">
                <div className="text-2xl font-mono font-bold text-white">${price.toFixed(2)}</div>
                <div className={`text-xs font-mono font-semibold mt-1 ${dayChange >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                  {dayChange >= 0 ? "+" : ""}{dayChange.toFixed(2)}% (24H)
                </div>
              </div>

              <div className="mt-3 pt-3 border-t border-slate-800 flex items-center justify-between">
                <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-xl text-xs font-semibold ${
                  isBullish
                    ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/30"
                    : isBearish
                    ? "bg-rose-500/10 text-rose-400 border border-rose-500/30"
                    : "bg-amber-500/10 text-amber-400 border border-amber-500/30"
                }`}>
                  {isBullish ? <TrendingUp size={14} /> : isBearish ? <TrendingDown size={14} /> : <MinusCircle size={14} />}
                  {pred}
                </span>
                <span className="text-xs text-slate-400 font-mono">Confiance: <strong className="text-white">{conf}%</strong></span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Correlation matrix */}
      {selected.length >= 2 && !loading && (
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
          <h3 className="text-base font-bold text-white">Matrice de Corrélation de Pearson</h3>
          <div className="overflow-x-auto">
            <table className="text-xs text-center border-collapse w-full">
              <thead>
                <tr>
                  <th className="px-3 py-2 text-left text-slate-400 uppercase tracking-wider font-semibold">Ticker</th>
                  {selected.map(t => (
                    <th key={t} className="px-4 py-2 font-mono font-bold text-sm" style={{ color: tickerColor(t) }}>
                      {t}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {selected.map(a => (
                  <tr key={a} className="hover:bg-slate-800/40">
                    <td className="px-3 py-3 font-mono font-bold text-sm text-left" style={{ color: tickerColor(a) }}>
                      {a}
                    </td>
                    {selected.map(b => {
                      const v = pearson(rawSeries[a] ?? [], rawSeries[b] ?? []);
                      return (
                        <td key={b} className="px-3 py-2">
                          <span className={`inline-block w-16 py-1.5 rounded-lg text-xs font-mono font-semibold ${corrColor(v)}`}>
                            {v.toFixed(2)}
                          </span>
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
