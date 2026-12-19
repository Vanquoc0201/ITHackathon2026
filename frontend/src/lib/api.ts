import axios from "axios";
import type { NestingRequest, NestingResponse } from "./types";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  timeout: 120000,
});

export async function fetchSamples(): Promise<string[]> {
  const { data } = await api.get<{ samples: string[] }>("/api/samples");
  return data.samples;
}

export async function fetchSampleData(name: string): Promise<NestingRequest> {
  const { data } = await api.get<NestingRequest>(`/api/samples/${name}`);
  return data;
}

export async function solveNesting(payload: NestingRequest): Promise<NestingResponse> {
  const { data } = await api.post<NestingResponse>("/api/solve", payload);
  return data;
}