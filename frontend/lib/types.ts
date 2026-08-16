export type Pace = "relaxed" | "balanced" | "packed";
export type Budget = "budget" | "mid_range" | "luxury";

export interface TripRequest {
  destination: string;
  start_date: string;
  end_date: string;
  interests: string[];
  pace: Pace;
  budget: Budget;
  travelers: number;
  home_base?: string;
  notes?: string;
}

export interface Place {
  place_id: string;
  name: string;
  category: string;
  address?: string;
  lat: number;
  lng: number;
  rating?: number;
  price_level?: number;
}

export interface ItineraryStop {
  place: Place;
  start_time: string;
  end_time: string;
  why: string;
  travel_minutes_from_previous?: number;
}

export interface DayPlan {
  day_number: number;
  date: string;
  theme: string;
  stops: ItineraryStop[];
  total_walking_km?: number;
}

export interface StaySuggestion {
  place: Place;
  why: string;
  area?: string;
}

export interface ItineraryResponse {
  destination: string;
  summary: string;
  stay_suggestions: StaySuggestion[];
  days: DayPlan[];
  tips: string[];
}

export interface AgentEvent {
  stage: string;
  message: string;
  data?: { itinerary?: ItineraryResponse };
}
