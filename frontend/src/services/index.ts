import api from './api'

export interface RegisterData {
  name: string
  email: string
  password: string
  age?: number
}

export interface LoginData {
  email: string
  password: string
}

export const authService = {
  register: (data: RegisterData) => api.post('/auth/register', data),
  login: (data: LoginData) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
  updateProfile: (data: Partial<RegisterData & { gender?: string; language?: string; medical_conditions?: string[]; allergies?: string[] }>) =>
    api.put('/auth/profile', data),
  deleteAccount: () => api.delete('/auth/account'),
}

export const assessmentService = {
  analyseSymptoms: (data: {
    symptoms: string
    duration?: string
    severity?: number
    age?: number
    additional_context?: string
  }) => api.post('/assessment/symptoms', data),

  analyseImage: (imageType: string, file: File) => {
    const form = new FormData()
    form.append('image_type', imageType)
    form.append('file', file)
    return api.post('/assessment/image', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  multimodal: (data: {
    symptoms?: string
    severity?: number
    temperature?: number
    heart_rate?: number
    systolic_bp?: number
    diastolic_bp?: number
    spo2?: number
    image_type?: string
    file?: File
  }) => {
    const form = new FormData()
    Object.entries(data).forEach(([k, v]) => {
      if (v !== undefined && v !== null && k !== 'file') form.append(k, String(v))
    })
    if (data.file) form.append('file', data.file)
    return api.post('/assessment/multimodal', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

export const vitalsService = {
  record: (data: {
    temperature?: number
    heart_rate?: number
    systolic_bp?: number
    diastolic_bp?: number
    spo2?: number
    notes?: string
  }) => api.post('/vitals', data),
  history: (limit = 20) => api.get(`/vitals/history?limit=${limit}`),
}

export const historyService = {
  list: (limit = 20, skip = 0) => api.get(`/history?limit=${limit}&skip=${skip}`),
  get: (id: string) => api.get(`/history/${id}`),
  delete: (id: string) => api.delete(`/history/${id}`),
}

export const dashboardService = {
  get: () => api.get('/dashboard'),
}

export const chatService = {
  send: (message: string, language = 'en', history: { role: string; content: string }[] = []) =>
    api.post('/chat', { message, language, history }),
}
