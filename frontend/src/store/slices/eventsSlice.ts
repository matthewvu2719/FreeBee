import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { Event, SchedulingResponse } from '../../types';

interface EventsState {
  pendingEvents: Event[];
  schedulingResults: SchedulingResponse | null;
  loading: boolean;
  error: string | null;
}

const initialState: EventsState = {
  pendingEvents: [],
  schedulingResults: null,
  loading: false,
  error: null,
};

export const eventsSlice = createSlice({
  name: 'events',
  initialState,
  reducers: {
    addPendingEvent: (state, action: PayloadAction<Event>) => {
      state.pendingEvents.push(action.payload);
    },
    removePendingEvent: (state, action: PayloadAction<string>) => {
      state.pendingEvents = state.pendingEvents.filter(event => event.id !== action.payload);
    },
    setSchedulingResults: (state, action: PayloadAction<SchedulingResponse>) => {
      state.schedulingResults = action.payload;
    },
    clearSchedulingResults: (state) => {
      state.schedulingResults = null;
    },
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
  },
});