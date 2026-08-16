"use client";

import { useState } from "react";
import TripForm from "@/components/TripForm";
import AgentProgress from "@/components/AgentProgress";
import ItineraryView from "@/components/ItineraryView";
import { generateItineraryStream } from "@/lib/api";
import type { AgentEvent, ItineraryResponse, TripRequest } from "@/lib/types";

export default function Home() {
  const [loading, setLoading] = useState(false);
  const [events, setEvents] = useState<AgentEvent[]>([]);
  const [itinerary, setItinerary] = useState<ItineraryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(trip: TripRequest) {
    setLoading(true);
    setError(null);
    setItinerary(null);
    setEvents([]);
    try {
      const result = await generateItineraryStream(trip, (event) => {
        setEvents((prev) => [...prev, event]);
      });
      setItinerary(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto max-w-4xl px-4 py-16 md:py-24">
      <header className="mb-12">
        <p className="font-mono text-xs uppercase tracking-[0.3em] text-coral">HopIn</p>
        <h1 className="mt-2 font-display text-4xl font-bold leading-tight text-paper md:text-5xl">
          Itineraries built from
          <br />
          real places, real routes.
        </h1>
        <p className="mt-4 max-w-xl text-muted">
          Tell HopIn where you&apos;re headed. It searches actual attractions and
          restaurants, checks real walking times between them, and hands you a
          day-by-day plan that&apos;s practical, not just pretty.
        </p>
      </header>

      <TripForm onSubmit={handleSubmit} loading={loading} />

      {error && (
        <p className="mt-6 rounded-lg border border-coral/40 bg-coral/10 px-4 py-3 text-sm text-coral">
          {error}
        </p>
      )}

      {loading && <AgentProgress events={events} />}

      {itinerary && <ItineraryView itinerary={itinerary} />}
    </main>
  );
}
