import { configureStore } from '@reduxjs/toolkit';
import { timetableSlice } from './slices/timetableSlice';
import { eventsSlice } from './slices/eventsSlice';

export const store = configureStore({
  reducer: {
    timetable: timetableSlice.reducer,
    events: eventsSlice.reducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;