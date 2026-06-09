import { request } from '@/api/request'

const baseUrl = '/accommodation-record'

export const accommodationRecordApi = {
  page(params?: Record<string, unknown>) {
    return request.get(baseUrl, { params })
  },
  detail(id: number | string) {
    return request.get(`${baseUrl}/${id}`)
  },
  create(data: Record<string, unknown>) {
    return request.post(baseUrl, data)
  },
  update(id: number | string, data: Record<string, unknown>) {
    return request.put(`${baseUrl}/${id}`, data)
  },
  remove(id: number | string) {
    return request.delete(`${baseUrl}/${id}`)
  },
}
