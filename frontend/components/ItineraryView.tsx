"use client";

import { useState } from "react";
import type { ItineraryResponse } from "@/lib/types";

export default function ItineraryView({ itinerary }: { itinerary: ItineraryResponse }) {
  const [activeDay, setActiveDay] = useState(0);
  const day = itinerary.days[activeDay];

  return (
    <div className="mt-10">
      <div className="border-b border-line pb-6">
        <p className="font-mono text-xs uppercase tracking-[0.2em] text-gold">Itinerary</p>
        <h2 className="mt-1 font-display text-3xl font-bold text-paper">{itinerary.destination}</h2>
        <p className="mt-2 max-w-2xl text-muted">{itinerary.summary}</p>
      </div>

      {itinerary.stay_suggestions.length > 0 && (
        <div className="mt-8">
          <p className="font-mono text-xs uppercase tracking-[0.2em] text-gold">Where to stay</p>
          <div className="mt-3 grid gap-3 sm:grid-cols-3">
            {itinerary.stay_suggestions.map((stay) => (
              <div key={stay.place.place_id} className="rounded-xl border border-line bg-surface p-4">
                <h4 className="font-display font-semibold text-paper">{stay.place.name}</h4>
                <p className="mt-0.5 font-mono text-[11px] uppercase tracking-wide text-muted">
                  {stay.area || stay.place.category}
                  {stay.place.rating ? ` · ★ ${stay.place.rating}` : ""}
                </p>
                <p className="mt-2 text-sm text-paper/90">{stay.why}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Day tabs */}
      <div className="mt-6 flex flex-wrap gap-2">
        {itinerary.days.map((d, i) => (
          <button
            key={d.day_number}
            onClick={() => setActiveDay(i)}
            className={`rounded-full border px-4 py-1.5 font-mono text-sm transition ${
              i === activeDay
                ? "border-gold bg-gold text-ink font-medium"
                : "border-line text-muted hover:border-gold/50 hover:text-paper"
            }`}
          >
            Day {d.day_number}
          </button>
        ))}
      </div>

      {day && (
        <div className="mt-8">
          <h3 className="font-display text-xl font-semibold text-paper">{day.theme}</h3>
          <p className="mt-1 font-mono text-xs text-muted">
            {day.date}
            {day.total_walking_km ? ` · ~${day.total_walking_km} km on foot` : ""}
          </p>

          <div className="mt-6 flex flex-col">
            {day.stops.map((stop, idx) => (
              <div key={stop.place.place_id} className="flex gap-4">
                {/* Route-line signature: pin + dotted connector */}
                <div className="flex flex-col items-center">
                  <span className="mt-1.5 h-3 w-3 shrink-0 rounded-full border-2 border-coral bg-ink" />
                  {idx < day.stops.length - 1 && <span className="route-line flex-1" />}
                </div>

                <div className="mb-8 flex-1 rounded-xl border border-line bg-surface p-4">
                  <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
                    <h4 className="font-display text-lg font-semibold text-paper">{stop.place.name}</h4>
                    <span className="font-mono text-sm text-gold">
                      {stop.start_time}–{stop.end_time}
                    </span>
                  </div>
                  <p className="mt-0.5 font-mono text-[11px] uppercase tracking-wide text-muted">
                    {stop.place.category}
                    {stop.place.rating ? ` · ★ ${stop.place.rating}` : ""}
                  </p>
                  <p className="mt-2 text-sm text-paper/90">{stop.why}</p>
                  {stop.place.address && (
                    <p className="mt-2 text-xs text-muted">{stop.place.address}</p>
                  )}
                  {typeof stop.travel_minutes_from_previous === "number" && idx > 0 && (
                    <p className="mt-2 font-mono text-[11px] text-coral">
                      +{stop.travel_minutes_from_previous} min walk from previous stop
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {itinerary.tips.length > 0 && (
        <div className="mt-4 rounded-xl border border-line bg-surface p-5">
          <p className="font-mono text-xs uppercase tracking-[0.2em] text-gold">Tips</p>
          <ul className="mt-2 space-y-1.5 text-sm text-paper/90">
            {itinerary.tips.map((tip, i) => (
              <li key={i}>· {tip}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
