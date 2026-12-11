"use client";

import { useEffect, useState } from "react";
import { Card, KpiRow, Note, PageHeader, Section } from "@/components/ui";
import { api, getApiUrl } from "@/lib/api";
import { COLORS } from "@/lib/constants";
import type { Company, ScoringConfig } from "@/lib/types";

interface HealthState {
  status: string;
  embedding_backend: string;
  database: string;
}

export default function SystemStatusPage() {
  const [health, setHealth] = useState<HealthState | null>(null);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [scoring, setScoring] = useState<ScoringConfig | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = async () => {
    setLoading(true);
    setError(null);
    try {
      const [h, c, s] = await Promise.all([
        api.health(),
        api.listCompanies(),
        api.getScoringConfig(),
      ]);
      setHealth(h);
      setCompanies(c);
      setScoring(s);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to reach backend API.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void refresh();
  }, []);

  return (
    <>
      <PageHeader
        title="System Status"
        subtitle={`Live REST API & Database connectivity check (${getApiUrl()})`}
      />

      {error && <Note tone="bad">{error}</Note>}

      <KpiRow
        items={[
          {
            label: "API Status",
            value: loading ? "Checking..." : health ? health.status.toUpperCase() : "OFFLINE",
            sub: getApiUrl(),
            accent: health ? COLORS.pos : COLORS.neg,
          },
          {
            label: "Database Dialect",
            value: health?.database ?? "—",
            sub: "SQLAlchemy 2 ORM",
            accent: COLORS.primary,
          },
          {
            label: "Embedding Backend",
            value: health?.embedding_backend ?? "—",
            sub: "Semantic search engine",
            accent: "#0EA5E9",
          },
          {
            label: "Registered Companies",
            value: companies.length,
            sub: "Isolated tenant workspaces",
            accent: "#7C3AED",
          },
        ]}
      />

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Section title="Companies in Database" subtitle="Fetched live from GET /companies">
          <Card>
            {companies.length === 0 ? (
              <p className="text-sm text-slate-500">No companies found yet.</p>
            ) : (
              <ul className="divide-y divide-slate-200 text-sm">
                {companies.map((c) => (
                  <li key={c.id} className="flex items-center justify-between py-2">
                    <div>
                      <span className="font-medium text-slate-900">{c.name}</span>
                      {c.industry && <span className="ml-2 text-slate-500">({c.industry})</span>}
                    </div>
                    <span className="text-xs text-slate-500">
                      {c.n_datasets} datasets · {c.n_analyses} analyses
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </Section>

        <Section title="Active Scoring Config" subtitle="Fetched live from GET /config/scoring">
          <Card>
            {scoring ? (
              <dl className="grid grid-cols-2 gap-3 text-sm">
                <div><dt className="text-slate-500">Min Score</dt><dd className="font-medium">{scoring.min_score}</dd></div>
                <div><dt className="text-slate-500">Min Importance</dt><dd className="font-medium">{scoring.min_importance}</dd></div>
                <div><dt className="text-slate-500">Coverage Weight</dt><dd className="font-medium">{scoring.w_coverage}</dd></div>
                <div><dt className="text-slate-500">Similarity Weight</dt><dd className="font-medium">{scoring.w_similarity}</dd></div>
              </dl>
            ) : (
              <p className="text-sm text-slate-500">Scoring configuration unavailable.</p>
            )}
          </Card>
        </Section>
      </div>
    </>
  );
}
