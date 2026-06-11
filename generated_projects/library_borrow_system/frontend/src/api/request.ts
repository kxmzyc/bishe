import axios from 'axios'
import { ElMessage } from 'element-plus'

export const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

request.interceptors.response.use(
  response => response.data,
  error => {
    const message =
      error?.response?.data?.message ||
      error?.response?.data?.error ||
      error?.message ||
      'Request failed; check required fields or backend service.'
    ElMessage.error(message)
    return Promise.reject(error)
  },
)
