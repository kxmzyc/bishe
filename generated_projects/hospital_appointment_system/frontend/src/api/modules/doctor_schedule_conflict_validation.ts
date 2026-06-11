import { request } from '@/api/request'

const apiPath = '/appointments/available'

function resolvePath(data?: Record<string, unknown>) {
  return apiPath.replace(/\{([a-zA-Z_][a-zA-Z0-9_]*)\}/g, (_match, key) => `${data?.[key] ?? data?.id ?? ''}`)
}

export const doctorScheduleConflictValidationApi = {
  execute(data: Record<string, unknown> = {}) {
    return request.get(resolvePath(data), { params: data })
  },
}
