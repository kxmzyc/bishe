import { request } from '@/api/request'

const apiPath = '/stat/score-warning/score-review-workflow'

function resolvePath(data?: Record<string, unknown>) {
  return apiPath.replace(/\{([a-zA-Z_][a-zA-Z0-9_]*)\}/g, (_match, key) => `${data?.[key] ?? data?.id ?? ''}`)
}

export const scoreReviewWorkflowApi = {
  execute(data: Record<string, unknown> = {}) {
    return request.get(resolvePath(data), { params: data })
  },
}
