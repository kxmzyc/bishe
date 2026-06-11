<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>hospital_appointment_system / appointment-inventory-control</p>
        <h2>Appointment booking page</h2>
      </div>
      <el-tag type="primary" effect="plain">POST /schedules</el-tag>
    </div>

    <div class="toolbar">
      <el-input v-model="form.id" clearable placeholder="Path id, when the API contains {id}" />
      <el-input v-model="form.keyword" clearable placeholder="Keyword or business note" />
      <el-button type="primary" :loading="loading" @click="executeFeature">Execute</el-button>
    </div>

    <section class="compose-panel">
      <h3>Acceptance Target</h3>
      <p class="feature-copy">Booking is rejected when appointment slots are full.</p>
      <el-alert
        v-if="result"
        :title="result.accepted ? 'Business handler accepted the request' : 'Business handler rejected the request'"
        :type="result.accepted ? 'success' : 'error'"
        show-icon
        :closable="false"
      />
      <pre v-if="result" class="feature-result">{{ JSON.stringify(result, null, 2) }}</pre>
    </section>
  </section>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { appointmentInventoryControlApi } from '@/api/modules/appointment_inventory_control'

type FeatureResult = Record<string, any>

const loading = ref(false)
const result = ref<FeatureResult | null>(null)
const form = reactive({
  id: '',
  keyword: '',
})

async function executeFeature() {
  loading.value = true
  result.value = null
  try {
    const response = await appointmentInventoryControlApi.execute({
      id: form.id || undefined,
      keyword: form.keyword || undefined,
      source: 'generated-feature-page',
    }) as any
    result.value = response.data ?? response
    if (response.code === 0) {
      ElMessage.success('Feature request succeeded')
    } else {
      ElMessage.error(response.message || 'Feature request rejected')
    }
  } finally {
    loading.value = false
  }
}
</script>
