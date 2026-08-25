import { TrendingUp, TrendingDown, Minus } from "lucide-react";
import type { Prediction } from "../../types";

interface PredictionBadgeProps {
  prediction: Prediction;
  size?: "sm" | "md";
}

const config: Record<string, { color: string; bg: string; border: string; Icon: typeof TrendingUp }> = {
  Hausse:       { color: "text-success", bg: "bg-success/10", border: "border-success/30", Icon: TrendingUp },
  BUY:          { color: "text-success", bg: "bg-success/10", border: "border-success/30", Icon: TrendingUp },
  Baisse:       { color: "text-danger",  bg: "bg-danger/10",  border: "border-danger/30",  Icon: TrendingDown },
  SELL:         { color: "text-danger",  bg: "bg-danger/10",  border: "border-danger/30",  Icon: TrendingDown },
  Stabilité:    { color: "text-warning", bg: "bg-warning/10", border: "border-warning/30", Icon: Minus },
  Indisponible: { color: "text-muted-foreground", bg: "bg-secondary", border: "border-border", Icon: Minus },
};

export function PredictionBadge({ prediction, size = "sm" }: PredictionBadgeProps) {
  const item = config[prediction] || config["Indisponible"];
  const { color, bg, border, Icon } = item;
  const iconSize = size === "sm" ? 10 : 12;
  const textSize = size === "sm" ? "text-[10.5px]" : "text-xs";
  const px = size === "sm" ? "px-1.5 py-0.5" : "px-2 py-1";

  return (
    <span className={`inline-flex items-center gap-1 ${textSize} font-semibold ${px} rounded border ${color} ${bg} ${border} whitespace-nowrap`}>
      <Icon size={iconSize} />
      {prediction}
    </span>
  );
}
