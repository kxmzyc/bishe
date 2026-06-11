import { request } from '@/api/request'

const apiPath = "/exam-paper/compose"

export interface PaperCompositionValidationRequest {
  businessId?: number
  remark?: string
}

export interface PaperCompositionValidationResult {
  accepted: boolean
  message?: string
  validationMessages?: string[]
}

export const paperCompositionValidationApi = {
  execute(data: PaperCompositionValidationRequest) {
    return request.post(apiPath, data)
  },
}
