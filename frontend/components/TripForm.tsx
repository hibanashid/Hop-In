"use client";

import { useState } from "react";
import type { Budget, Pace, TripRequest } from "@/lib/types";

const PACE_OPTIONS: { value: Pace; label: string }[] = [
  { value: "relaxed", label: "Relaxed · 2–3 stops/day" },
  { value: "balanced", label: "Balanced · 4–5 stops/day" },
  { value: "packed", label: "Packed · 6–8 stops/day" },
];

const BUDGET_OPTIONS: { value: Budget; label: string }[] = [
  { value: "budget", label: "Budget" },
  { value: "mid_range", label: "Mid-range" },
  { value: "luxury", label: "Luxury" },
];

export default function TripForm({
  onSubmit,
  loading,
}: {
  onSubmit: (trip: TripRequest) => void;
  loading: boolean;
}) {
  const [destination, setDestination] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [interests, setInterests] = useState("");
  const [pace, setPace] = useState<Pace>("balanced");
  const [budget, setBudget] = useState<Budget>("mid_range");
  const [travelers, setTravelers] = useState(2);
  const [homeBase, setHomeBase] = useState("");

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    onSubmit({
      destination,
      start_date: startDate,
      end_date: endDate,
      interests: interests
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
      pace,
      budget,
      travelers,
      home_base: homeBase || undefined,
    });
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="relative flex flex-col overflow-hidden rounded-2xl border border-line bg-surface shadow-2xl md:flex-row"
    >
      {/* Main stub */}
      <div className="flex-1 p-6 md:p-8">
        <p className="font-mono text-xs uppercase tracking-[0.2em] text-gold">Boarding pass · trip brief</p>
        <h2 className="mt-1 font-display text-2xl font-bold text-paper">Where to?</h2>

        <div className="mt-6 grid gap-5 sm:grid-cols-2">
          <label className="sm:col-span-2 flex flex-col gap-1.5">
            <span className="text-xs font-medium uppercase tracking-wide text-muted">Destination</span>
            <input
              required
              value={destination}
              onChange={(e) => setDestination(e.target.value)}
              placeholder="Lisbon, Portugal"
              className="rounded-lg border border-line bg-ink px-3 py-2.5 text-paper placeholder:text-muted/60 outline-none focus:border-gold focus:ring-1 focus:ring-gold"
            />
          </label>

          <label className="flex flex-col gap-1.5">
            <span className="text-xs font-medium uppercase tracking-wide text-muted">Depart</span>
            <input
              required
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="rounded-lg border border-line bg-ink px-3 py-2.5 font-mono text-sm text-paper outline-none focus:border-gold focus:ring-1 focus:ring-gold"
            />
          </label>

          <label className="flex flex-col gap-1.5">
            <span className="text-xs font-medium uppercase tracking-wide text-muted">Return</span>
            <input
              required
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="rounded-lg border border-line bg-ink px-3 py-2.5 font-mono text-sm text-paper outline-none focus:border-gold focus:ring-1 focus:ring-gold"
            />
          </label>

          <label className="sm:col-span-2 flex flex-col gap-1.5">
            <span className="text-xs font-medium uppercase tracking-wide text-muted">Interests</span>
            <input
              value={interests}
              onChange={(e) => setInterests(e.target.value)}
              placeholder="food, history, street art"
              className="rounded-lg border border-line bg-ink px-3 py-2.5 text-paper placeholder:text-muted/60 outline-none focus:border-gold focus:ring-1 focus:ring-gold"
            />
          </label>

          <label className="flex flex-col gap-1.5">
            <span className="text-xs font-medium uppercase tracking-wide text-muted">Pace</span>
            <select
              value={pace}
              onChange={(e) => setPace(e.target.value as Pace)}
              className="rounded-lg border border-line bg-ink px-3 py-2.5 text-paper outline-none focus:border-gold focus:ring-1 focus:ring-gold"
            >
              {PACE_OPTIONS.map((o) => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1.5">
            <span className="text-xs font-medium uppercase tracking-wide text-muted">Budget</span>
            <select
              value={budget}
              onChange={(e) => setBudget(e.target.value as Budget)}
              className="rounded-lg border border-line bg-ink px-3 py-2.5 text-paper outline-none focus:border-gold focus:ring-1 focus:ring-gold"
            >
              {BUDGET_OPTIONS.map((o) => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1.5">
            <span className="text-xs font-medium uppercase tracking-wide text-muted">Travelers</span>
            <input
              type="number"
              min={1}
              max={20}
              value={travelers}
              onChange={(e) => setTravelers(Number(e.target.value))}
              className="rounded-lg border border-line bg-ink px-3 py-2.5 font-mono text-paper outline-none focus:border-gold focus:ring-1 focus:ring-gold"
            />
          </label>

          <label className="flex flex-col gap-1.5">
            <span className="text-xs font-medium uppercase tracking-wide text-muted">Home base (optional)</span>
            <input
              value={homeBase}
              onChange={(e) => setHomeBase(e.target.value)}
              placeholder="Hotel or neighborhood"
              className="rounded-lg border border-line bg-ink px-3 py-2.5 text-paper placeholder:text-muted/60 outline-none focus:border-gold focus:ring-1 focus:ring-gold"
            />
          </label>
        </div>
      </div>

      {/* Perforation + stub, boarding-pass style */}
      <div className="perforation hidden w-px md:block" />
      <div className="flex flex-col justify-between gap-6 bg-surfaceRaised p-6 md:w-56">
        <div>
          <p className="font-mono text-[11px] uppercase tracking-[0.2em] text-muted">Gate</p>
          <p className="font-display text-lg font-bold text-paper">HopIn AI</p>
          <p className="mt-4 font-mono text-[11px] uppercase tracking-[0.2em] text-muted">Status</p>
          <p className="font-display text-sm text-gold">{loading ? "Planning…" : "Ready"}</p>
        </div>
        <button
          type="submit"
          disabled={loading}
          className="rounded-lg bg-gold px-4 py-3 font-display font-bold text-ink transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {loading ? "Building trip…" : "Build itinerary"}
        </button>
      </div>
    </form>
  );
}
