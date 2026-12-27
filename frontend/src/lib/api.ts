const API_BASE_URL = 'http://127.0.0.1:8000'

function getToken(): string | null {
  return localStorage.getItem('evalnlp-token')
}

export function setToken(token: string) {
  localStorage.setItem('evalnlp-token', token)
}

export function clearToken() {
  localStorage.removeItem('evalnlp-token')
}

export function isLoggedIn(): boolean {
  return !!getToken()
}

class ApiError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken()

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  }

  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  })

  if (!response.ok) {
    let detail = `Request failed (${response.status})`

    try {
      const body = await response.json()
      detail = body.detail
        ? typeof body.detail === 'string'
          ? body.detail
          : JSON.stringify(body.detail)
        : detail
    } catch {
      // response wasn't JSON - keep the default message
    }

    throw new ApiError(response.status, detail)
  }

  if (response.status === 204) return undefined as T

  return response.json()
}

// --- Auth ---

export interface WorkExperienceItem {
  title: string
  company: string
  start?: string | null
  end?: string | null
}

export interface EducationItem {
  school: string
  degree?: string | null
  start?: string | null
  end?: string | null
}

export interface UserOut {
  id: number
  email: string
  full_name: string | null
  date_of_birth: string | null
  gender: string | null
  avatar_data: string | null
  github_url: string | null
  linkedin_url: string | null
  x_url: string | null
  website_url: string | null
  work_experience: WorkExperienceItem[] | null
  education: EducationItem[] | null
  skills: string[] | null
}

export function register(email: string, password: string, full_name?: string) {
  return request<UserOut>('/auth/register', {
    method: 'POST',
    body: JSON.stringify({ email, password, full_name }),
  })
}

export async function login(email: string, password: string) {
  const result = await request<{
    access_token: string
    token_type: string
  }>('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })

  setToken(result.access_token)
  return result
}

export function getMe() {
  return request<UserOut>('/auth/me')
}

export function getStats() {
  return request<{
    user_id: number
    email: string
    full_name: string | null
    member_since: string | null
    total_questions_attempted: number
    average_score: number
    domains_attempted: number
  }>('/auth/stats')
}

export function changePassword(current_password: string, new_password: string) {
  return request<{ detail: string }>('/auth/change-password', {
    method: 'POST',
    body: JSON.stringify({ current_password, new_password }),
  })
}

export function updateProfile(
  payload: Partial<{
    full_name: string
    date_of_birth: string
    gender: string
    avatar_data: string
    github_url: string
    linkedin_url: string
    x_url: string
    website_url: string
    work_experience: WorkExperienceItem[]
    education: EducationItem[]
    skills: string[]
  }>
) {
  return request<UserOut>('/auth/me', {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

export function changeEmail(current_password: string, new_email: string) {
  return request<UserOut>('/auth/change-email', {
    method: 'POST',
    body: JSON.stringify({ current_password, new_email }),
  })
}

export function deleteAccount(current_password: string) {
  return request<{ detail: string }>('/auth/me', {
    method: 'DELETE',
    body: JSON.stringify({ current_password }),
  })
}

// --- Questions ---

export interface ConceptRubricItem {
  concept: string
  claim: string
  weight: number
  side?: string | null
  follow_up_prompt?: string | null
}

export interface TestCaseItem {
  input: string
  expected_output: string
}

export interface Question {
  id: number
  title: string
  prompt_text: string
  domain: string
  rubric: ConceptRubricItem[] | null
  test_cases: TestCaseItem[] | null
  question_type: 'definition' | 'compare' | 'coding' | 'prompt_image'
}

export function getQuestions() {
  return request<Question[]>('/questions/')
}

export function getQuestion(id: number) {
  return request<Question>(`/questions/${id}`)
}

export function createQuestion(payload: Omit<Question, 'id'>) {
  return request<Question>('/questions/', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

// --- Evaluate ---

export interface ConceptResultOut {
  concept: string
  status: string
  matched_sentence: string | null
}

export interface EvaluationResult {
  question_id: number
  score: number
  concept_results: ConceptResultOut[]
  feedback: string[]
  per_side_scores?: Record<string, number> | null
  has_contrast_language?: boolean | null
}

export function evaluateAnswer(question_id: number, answer_text: string) {
  return request<EvaluationResult>('/evaluate/', {
    method: 'POST',
    body: JSON.stringify({ question_id, answer_text }),
  })
}

export interface TestCaseResult {
  test_case_index: number
  status: string
  expected_output: string
  actual_output: string
  stderr: string | null
}

export interface CodeEvaluationResult {
  question_id: number
  score: number
  passed: number
  total: number
  results: TestCaseResult[]
}

export function submitCode(question_id: number, code: string) {
  return request<CodeEvaluationResult>('/submit-code/', {
    method: 'POST',
    body: JSON.stringify({ question_id, code }),
  })
}

// --- History / Skill graph / Gaps / Roadmap / Recommend ---

export interface EvaluationHistoryItem {
  evaluation_id: number
  question_id: number
  question_title: string
  question_type: string
  domain: string
  score: number
  created_at: string
}

export function getHistory() {
  return request<EvaluationHistoryItem[]>('/history/')
}

export interface SkillGraphEntry {
  domain: string
  mastery_percent: number
  attempt_count: number
}

export function getSkillGraph() {
  return request<{ user_id: number; skill_graph: SkillGraphEntry[] }>('/skill-graph/')
}

export interface KnowledgeGap {
  concept: string
  domain: string
  times_contradicted: number
  times_omitted: number
  total_misses: number
  severity_score: number
}

export function getKnowledgeGaps() {
  return request<{ user_id: number; gaps: KnowledgeGap[] }>('/knowledge-gaps/')
}

export interface RoadmapWeek {
  week: number
  focus_concepts: {
    concept: string
    domain: string
    reason: string
    resources: {
      title: string
      url: string
      type: string
    }[]
  }[]
}

export function getRoadmap() {
  return request<{ user_id: number; roadmap: RoadmapWeek[] }>('/roadmap/')
}

export function getRecommendedQuestion() {
  return request<{ reason: string; question: Question }>('/recommend-question/')
}

// --- Follow-up ---

export interface FollowUpItem {
  concept: string
  domain: string
  follow_up_prompt: string
  claim: string
}

export function getFollowUps(evaluationId: number) {
  return request<{ follow_ups: FollowUpItem[] }>(
    `/follow-up/${evaluationId}`
  )
}

export function answerFollowUp(
  evaluation_id: number,
  concept: string,
  answer_text: string
) {
  return request<{
    concept: string
    resolved: boolean
    nli_label: string
    scores: Record<string, number>
  }>('/follow-up/answer', {
    method: 'POST',
    body: JSON.stringify({
      evaluation_id,
      concept,
      answer_text,
    }),
  })
}

// --- Interview ---

export interface InterviewStartResponse {
  session_id: number
  total_questions: number
  time_limit_seconds: number | null
  current_question: Question | null
}

export function startInterview(
  num_questions: number,
  domain?: string,
  time_limit_seconds?: number
) {
  return request<InterviewStartResponse>('/interview/start', {
    method: 'POST',
    body: JSON.stringify({
      num_questions,
      domain,
      time_limit_seconds,
    }),
  })
}

export function getInterviewCurrent(sessionId: number) {
  return request<{
    session_status: string
    current_question: Question | null
  }>(`/interview/${sessionId}/current`)
}

export interface InterviewAnswerResult {
  question_id: number
  score: number
  timed_out: boolean
  time_taken_seconds: number | null
  session_status: string
  questions_remaining: number
}

export function answerInterviewQuestion(
  sessionId: number,
  answer_text?: string,
  code?: string
) {
  return request<InterviewAnswerResult>(
    `/interview/${sessionId}/answer`,
    {
      method: 'POST',
      body: JSON.stringify({ answer_text, code }),
    }
  )
}

export interface InterviewReport {
  session_id: number
  status: string
  questions_attempted: number
  average_score: number
  domain_breakdown: Record<string, number>
  weak_concepts: string[]
  duration_seconds: number | null
}

export function getInterviewReport(sessionId: number) {
  return request<InterviewReport>(
    `/interview/${sessionId}/report`
  )
}

export interface EvaluationDetail {
  evaluation_id: number
  question_id: number
  question_title: string
  question_type: string
  domain: string
  prompt_text: string
  score: number
  created_at: string
  answer_text: string | null
  submitted_code: string | null
  concept_results: { concept: string; status: string }[] | null
}

export function getHistoryDetail(evaluationId: number) {
  return request<EvaluationDetail>(`/history/${evaluationId}`)
}

export function getActivityHeatmap() {
  return request<{ heatmap: Record<string, number> }>('/activity/heatmap')
}

export function getActivityStreak() {
  return request<{ current_streak: number; max_streak: number; total_active_days: number }>('/activity/streak')
}

export interface Badge {
  id: string
  name: string
  description: string
  earned: boolean
}

export function getActivityBadges() {
  return request<{ badges: Badge[] }>('/activity/badges')
}

export function submitFlag(sessionId: number, flag_type: string) {
  return request<{ total_flags: number }>(`/interview/${sessionId}/flag`, {
    method: 'POST',
    body: JSON.stringify({ flag_type }),
  })
}

export interface QuestionResultItem {
  question_title: string
  question_type: string
  domain: string
  score: number
}

export interface InterviewReportFull {
  session_id: number
  status: string
  questions_attempted: number
  average_score: number
  domain_breakdown: Record<string, number>
  weak_concepts: string[]
  duration_seconds: number | null
  question_results: QuestionResultItem[]
  flag_counts: Record<string, number>
  total_flags: number
}

export function getInterviewReportFull(sessionId: number) {
  return request<InterviewReportFull>(`/interview/${sessionId}/report`)
}

// --- Prompt challenge ---

export interface PromptAttempt {
  id: number
  attempt_number: number
  prompt_text: string
  status: 'pending' | 'done' | 'failed'
  image_url: string | null
  match_percent: number | null
  error: string | null
}

export interface PromptState {
  question_id: number
  title: string
  prompt_text: string
  reference_image: string | null
  max_attempts: number
  attempts_used: number
  attempts_remaining: number
  best_match: number | null
  attempts: PromptAttempt[]
}

// The backend returns image paths like "/static/prompt_images/..." - prefix them with the API origin.
export function assetUrl(path: string | null | undefined): string | null {
  if (!path) return null
  return path.startsWith('http') ? path : `${API_BASE_URL}${path}`
}

export function getPromptState(questionId: number) {
  return request<PromptState>(`/prompt-questions/${questionId}/state`)
}

export function createPromptAttempt(questionId: number, prompt_text: string) {
  return request<PromptAttempt>(`/prompt-questions/${questionId}/attempts`, {
    method: 'POST',
    body: JSON.stringify({ prompt_text }),
  })
}

export function getPromptAttempt(attemptId: number) {
  return request<PromptAttempt>(`/prompt-questions/attempts/${attemptId}`)
}