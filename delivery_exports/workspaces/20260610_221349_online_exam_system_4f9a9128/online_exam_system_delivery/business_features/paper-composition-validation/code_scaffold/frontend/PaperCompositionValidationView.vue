<template>
  <section class="business-feature-page">
    <div class="page-heading">
      <div>
        <p>paper-composition-validation</p>
        <h2>Paper composition workspace</h2>
      </div>
      <el-tag type="warning" effect="plain">Code Scaffold</el-tag>
    </div>

    <el-alert
      type="info"
      show-icon
      :closable="false"
      title="A paper can be created only when total score and question rules are valid."
    />

    <el-form label-width="120px" class="feature-form">
      <el-form-item label="Business ID">
        <el-input-number v-model="form.businessId" :min="1" />
      </el-form-item>
      <el-form-item label="Remark">
        <el-input v-model="form.remark" type="textarea" :rows="3" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="submit">Run Feature</el-button>
      </el-form-item>
    </el-form>

    <pre v-if="result" class="feature-result">{{ JSON.stringify(result, null, 2) }}</pre>
  </section>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { paperCompositionValidationApi, type PaperCompositionValidationResult } from '@/api/modules/paper_composition_validation'

const loading = ref(false)
const result = ref<PaperCompositionValidationResult>()
const form = reactive({
  businessId: 1,
  remark: '',
})

async function submit() {
  loading.value = true
  try {
    const response = await paperCompositionValidationApi.execute(form) as any
    result.value = response?.data ?? response
    ElMessage.success('Feature request completed')
  } finally {
    loading.value = false
  }
}
</script>
