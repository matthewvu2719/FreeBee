import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { TimeBlock, FreeTimeSlot } from '../../types';

interface TimetableState {
  timeBlocks: TimeBlock[];
  freeTimeSlots: FreeTimeSlot[];
  loading: boolean;
  error: string | null;
}

const initialState: TimetableState = {
  timeBlocks: [],
  freeTimeSlots: [],
  loading: false,
  error: null,
};

export const timetableSlice = createSlice({
  name: 'timetable',
  initialState,
  reducers: {
    setTimeBlocks: (state, action: PayloadAction<TimeBlock[]>) => {
      state.timeBlocks = action.payload;
    },
    addTimeBlock: (state, action: PayloadAction<TimeBlock>) => {
      state.timeBlocks.push(action.payload);
    },
    updateTimeBlock: (state, action: PayloadAction<TimeBlock>) => {
      const index = state.timeBlocks.findIndex(block => block.id === action.payload.id);
      if (index !== -1) {
        state.timeBlocks[index] = action.payload;
      }
    },
    removeTimeBlock: (state, action: PayloadAction<string>) => {
      state.timeBlocks = state.timeBlocks.filter(block => block.id !== action.payload);
    },
    setFreeTimeSlots: (state, action: PayloadAction<FreeTimeSlot[]>) => {
      state.freeTimeSlots = action.payload;
    },
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
  },
});