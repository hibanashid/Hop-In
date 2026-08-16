import type { AgentEvent } from "@/lib/types";

const STAGE_LABEL: Record<string, string> = {
  starting: "Starting",
  searching_places: "Searching places",
  checking_routes: "Checking routes",
  writing_itinerary: "Writing itinerary",
  done: "Done",
};

export default function AgentProgress({ events }: { events: AgentEvent[] }) {
  if (events.length === 0) return null;
  const latest = events[events.length - 1];

  return (
    <div className="mt-6 rounded-xl border border-line bg-surface p-5">
      <div className="flex items-center gap-3">
        <span className="h-2 w-2 animate-pulse rounded-full bg-gold" />
        <p className="font-mono text-sm text-paper">
          <span className="text-gold">{STAGE_LABEL[latest.stage] ?? latest.stage}</span>
          {" — "}
          {latest.message}
        </p>
      </div>
      <ol className="mt-3 space-y-1 border-l border-line pl-4">
        {events.map((e, i) => (
          <li key={i} className="font-mono text-xs text-muted">
            {e.message}
          </li>
        ))}
      </ol>
    </div>
  );
}
