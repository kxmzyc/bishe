import { request } from '@/api/request'

const apiPath = '/schedules'

function resolvePath(data?: Record<string, unknown>) {
  return apiPath.replace(/\{([a-zA-Z_][a-zA-Z0-9_]*)\}/g, (_match, key) => `${data?.[key] ?? data?.id ?? ''}`)
}

export const appointmentInventoryControlApi = {
  execute(data: Record<string, unknown> = {}) {
    return request.post(resolvePath(data), data)
  },
}
