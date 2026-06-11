<template>
  <section class="score-page">
    <div class="page-heading">
      <div>
        <p>score-dashboard</p>
        <h2>Score Analysis Page</h2>
      </div>
      <div class="score-filter">
        <el-select v-model="selectedExamId" clearable filterable placeholder="All exams" class="stat-select">
          <el-option v-for="item in examOptions" :key="item.id" :label="item.label" :value="item.id" />
        </el-select>
        <el-button type="primary" :loading="loading" @click="loadStats">Refresh</el-button>
      </div>
    </div>

    <div class="stat-metrics">
      <article><span>Exams</span><strong>{{ stats.examCount ?? 0 }}</strong></article>
      <article><span>Assigned</span><strong>{{ stats.assignedStudentCount ?? 0 }}</strong></article>
      <article><span>Submitted</span><strong>{{ stats.submittedStudentCount ?? 0 }}</strong></article>
      <article><span>Average</span><strong>{{ stats.averageScore ?? 0 }}</strong></article>
      <article><span>Highest</span><strong>{{ stats.highestScore ?? 0 }}</strong></article>
      <article><span>Pass rate</span><strong>{{ stats.passRate ?? 0 }}%</strong></article>
    </div>

    <section class="compose-panel">
      <div class="page-heading compact">
        <div>
          <p>exam dimension</p>
          <h3>Exam Dimension</h3>
        </div>
      </div>
      <el-table v-loading="loading" :data="stats.exams ?? []" border stripe empty-text="No score statistics">
        <el-table-column prop="examId" label="Exam ID" width="90" />
        <el-table-column prop="examName" label="Exam name" min-width="220" show-overflow-tooltip />
        <el-table-column prop="subjectId" label="Subject" width="100" />
        <el-table-column prop="assignedCount" label="Assigned" width="100" />
        <el-table-column prop="submittedCount" label="Submitted" width="110" />
        <el-table-column prop="averageScore" label="Average" width="110" />
        <el-table-column prop="highestScore" label="Highest" width="110" />
        <el-table-column label="Pass rate" width="140">
          <template #default="{ row }">
            <el-progress :percentage="Number(row.passRate ?? 0)" :stroke-width="10" />
          </template>
        </el-table-column>
      </el-table>
    </section>

    <section class="compose-panel">
      <div class="page-heading compact">
        <div>
          <p>class dimension</p>
          <h3>Class Dimension</h3>
        </div>
      </div>
      <el-table v-loading="loading" :data="stats.classes ?? []" border stripe empty-text="No class statistics">
        <el-table-column label="Class" min-width="180">
          <template #default="{ row }">{{ classLabel(row.classId) }}</template>
        </el-table-column>
        <el-table-column prop="assignedCount" label="Assigned" width="100" />
        <el-table-column prop="submittedCount" label="Submitted" width="110" />
        <el-table-column prop="averageScore" label="Average" width="110" />
        <el-table-column prop="highestScore" label="Highest" width="110" />
        <el-table-column label="Pass rate" width="140">
          <template #default="{ row }">
            <el-progress :percentage="Number(row.passRate ?? 0)" :stroke-width="10" />
          </template>
        </el-table-column>
      </el-table>
    </section>
  </section>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { examApi } from '@/api/modules/exam'
import { statApi } from '@/api/modules/stat'
import { studentClassApi } from '@/api/modules/student_class'

type Row = Record<string, any>

const loading = ref(false)
const selectedExamId = ref<number | undefined>()
const stats = ref<Row>({})
const examOptions = ref<Array<{ id: number; label: string }>>([])
const classOptions = ref<Array<{ id: number; label: string }>>([])

function pagePayload(response: any) {
  return response?.data ?? response ?? {}
}

function classLabel(value: number | string | undefined) {
  if (value === undefined || value === null || Number(value) === 0) {
    return 'Unassigned class'
  }
  return classOptions.value.find(item => `${item.id}` === `${value}`)?.label ?? `Class #${value}`
}

async function loadOptions() {
  const [examResponse, classResponse] = await Promise.all([
    examApi.page({ current: 1, size: 100 }) as any,
    studentClassApi.page({ current: 1, size: 100 }) as any,
  ])
  examOptions.value = (pagePayload(examResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    label: item.examName ? `${item.examName}` : `Exam #${item.id}`,
  }))
  classOptions.value = (pagePayload(classResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    label: item.className ? `${item.className}` : `Class #${item.id}`,
  }))
}

async function loadStats() {
  loading.value = true
  try {
    const response = await statApi.examScore({
      examId: selectedExamId.value || undefined,
    }) as any
    stats.value = response.data ?? response ?? {}
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadOptions()
  await loadStats()
})
</script>
