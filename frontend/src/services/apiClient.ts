import axios, { AxiosInstance, AxiosResponse } from 'axios';
import { APIResponse, TimeBlock, TimeBlockCreate, TimeBlockUpdate, Event, SchedulingRequest, SchedulingResponse, FreeTimeSlot } from '../types';

class ApiClient {
  private client: AxiosInstance;

  constructor(baseURL: string = 'http://localhost:8000') {
    this.client = axios.create({
      baseURL,
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        console.error('API Error:', error.response?.data || error.message);
        return Promise.reject(error);
      }
    );
  }

  // Timetable operations
  async getTimetable(): Promise<APIResponse<TimeBlock[]>> {
    const response: AxiosResponse<APIResponse<TimeBlock[]>> = await this.client.get('/timetable');
    return response.data;
  }

  async createTimeBlock(timeBlock: TimeBlockCreate): Promise<APIResponse<TimeBlock>> {
    const response: AxiosResponse<APIResponse<TimeBlock>> = await this.client.post('/timetable/blocks', timeBlock);
    return response.data;
  }

  async updateTimeBlock(id: string, timeBlock: TimeBlockUpdate): Promise<APIResponse<TimeBlock>> {
    const response: AxiosResponse<APIResponse<TimeBlock>> = await this.client.put(`/timetable/blocks/${id}`, timeBlock);
    return response.data;
  }

  async deleteTimeBlock(id: string): Promise<APIResponse<void>> {
    const response: AxiosResponse<APIResponse<void>> = await this.client.delete(`/timetable/blocks/${id}`);
    return response.data;
  }

  // Free time operations
  async getFreeTimeSlots(): Promise<APIResponse<FreeTimeSlot[]>> {
    const response: AxiosResponse<APIResponse<FreeTimeSlot[]>> = await this.client.get('/timetable/free-time');
    return response.data;
  }

  // Event scheduling operations
  async scheduleEvent(request: SchedulingRequest): Promise<APIResponse<SchedulingResponse>> {
    const response: AxiosResponse<APIResponse<SchedulingResponse>> = await this.client.post('/events/schedule', request);
    return response.data;
  }

  // OCR operations
  async uploadDocument(file: FormData): Promise<APIResponse<any>> {
    const response: AxiosResponse<APIResponse<any>> = await this.client.post('/ocr/upload', file, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }

  // Health check
  async healthCheck(): Promise<APIResponse<{ status: string }>> {
    const response: AxiosResponse<APIResponse<{ status: string }>> = await this.client.get('/health');
    return response.data;
  }
}

export const apiClient = new ApiClient();