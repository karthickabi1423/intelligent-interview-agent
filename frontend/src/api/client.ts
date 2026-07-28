import axios from 'axios'

const api = axios.create({
  baseURL: '',  // uses Vite proxy
  timeout: 300000,  // 5 min — pipeline can take time
})

export interface UploadResponse {
  session_id: string
  filename: string
  message: string
}

export interface AnalysisStatus {
  session_id: string
  status: string
  candidate_profile: any
  job_profile: any
  skill_gap: any
  interview_plan: any
  questions: any[]
}

export interface InterviewStartResponse {
  session_id: string
  question_number: number
  total_questions: number
  question: string
  category: string
}

export interface AnswerResponse {
  type: 'follow_up' | 'next_question' | 'complete'
  question_number?: number
  total_questions?: number
  question?: string
  category?: string
  is_complete: boolean
  message?: string
}

// ── Upload ────────────────────────────────────────────────────────────────────
export const uploadResume = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post<UploadResponse>('/upload/resume', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

// ── Analyze ───────────────────────────────────────────────────────────────────
export const analyzeJD = async (
  sessionId: string,
  jdUrl?: string,
  jdText?: string
): Promise<{ session_id: string; status: string; message: string }> => {
  const { data } = await api.post('/analyze/jd', {
    session_id: sessionId,
    jd_url: jdUrl || null,
    jd_text: jdText || null,
  })
  return data
}

export const pollStatus = async (sessionId: string): Promise<AnalysisStatus> => {
  const { data } = await api.get<AnalysisStatus>(`/analyze/status/${sessionId}`)
  return data
}

// ── Interview ─────────────────────────────────────────────────────────────────
export const startInterview = async (sessionId: string): Promise<InterviewStartResponse> => {
  const { data } = await api.post<InterviewStartResponse>(`/interview/start?session_id=${sessionId}`)
  return data
}

export const submitAnswer = async (
  sessionId: string,
  answer: string
): Promise<AnswerResponse> => {
  const { data } = await api.post<AnswerResponse>('/interview/answer', {
    session_id: sessionId,
    answer,
  })
  return data
}

// ── Results ───────────────────────────────────────────────────────────────────
export const getFullSession = async (sessionId: string): Promise<any> => {
  const { data } = await api.get(`/results/${sessionId}/full`)
  return data
}

export const getScorecard = async (sessionId: string): Promise<any> => {
  const { data } = await api.get(`/results/${sessionId}/scorecard`)
  return data
}

export const getRoadmap = async (sessionId: string): Promise<any> => {
  const { data } = await api.get(`/results/${sessionId}/roadmap`)
  return data
}

export default api
