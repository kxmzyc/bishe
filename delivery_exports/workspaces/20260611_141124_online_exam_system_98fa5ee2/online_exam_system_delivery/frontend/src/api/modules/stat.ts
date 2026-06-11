import { request } from '@/api/request'

const baseUrl = '/stat'

export const statApi = {
  examScore(params?: Record<string, unknown>) {
    return request.get(`${baseUrl}/exam-score`, { params })
  },
}
