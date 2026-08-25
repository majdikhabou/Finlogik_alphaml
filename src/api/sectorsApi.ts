import apiClient from "./client";
import type { SectorStats } from "../types";

export const sectorsApi = {
  async getSectors(): Promise<SectorStats[]> {
    const res = await apiClient.get<any>("/sectors");
    const data = res.data;
    if (Array.isArray(data)) return data;
    if (data && Array.isArray(data.sectors)) return data.sectors;
    return [];
  },
};

export default sectorsApi;
