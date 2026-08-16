import type { AgentEvent, ItineraryResponse, TripRequest } from "./types";

/**
 * Streams itinerary-generation progress from the backend via SSE and
 * invokes `onEvent` for each step (searching places, checking routes, ...).
 * Resolves with the final itinerary once the agent reports "done".
 */
export async function generateItineraryStream(
  trip: TripRequest,
  onEvent: (event: AgentEvent) => void
): Promise<ItineraryResponse> {
  const res = await fetch("/api/itinerary/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(trip),
  });

  if (!res.ok || !res.body) {
    throw new Error(`Request failed: ${res.status}`);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const chunks = buffer.split("\n\n");
    buffer = chunks.pop() ?? "";

    for (const chunk of chunks) {
      const line = chunk.trim();
      if (!line.startsWith("data:")) continue;
      const event: AgentEvent = JSON.parse(line.slice(5).trim());
      onEvent(event);
      if (event.stage === "done" && event.data?.itinerary) {
        return event.data.itinerary;
      }
      if (event.stage === "error") {
        throw new Error(event.message);
      }
    }
  }

  throw new Error("Stream ended without a completed itinerary.");
}
