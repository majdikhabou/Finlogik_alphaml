import { useState, useEffect } from "react";
import type { SectorStats } from "../types";
import { sectorsApi } from "../api/sectorsApi";

let cachedSectors: SectorStats[] | null = null;

export function useSectors() {
  const [sectors, setSectors] = useState<SectorStats[]>(cachedSectors || []);
  const [loading, setLoading] = useState<boolean>(!cachedSectors);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    if (!cachedSectors) setLoading(true);

    sectorsApi
      .getSectors()
      .then((data) => {
        if (mounted) {
          cachedSectors = data;
          setSectors(data);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (mounted) {
          setError(err.message || "Failed to fetch sector stats");
          setLoading(false);
        }
      });

    return () => {
      mounted = false;
    };
  }, []);

  return { sectors, loading, error };
}

export default useSectors;

