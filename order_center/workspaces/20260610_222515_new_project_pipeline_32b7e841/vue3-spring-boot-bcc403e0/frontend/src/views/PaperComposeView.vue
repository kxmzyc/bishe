<template>
  <section class="compose-page">
    <div class="page-heading">
      <div>
        <p>paper-composition-validation</p>
        <h2>Paper Composition Workspace</h2>
      </div>
      <el-tag :type="selectedQuestions.length ? 'success' : 'info'" effect="plain">
        {{ selectedQuestions.length }} questions / {{ actualTotalScore }} points
      </el-tag>
    </div>

    <div class="compose-grid">
      <section class="compose-panel">
        <h3>Composition Rules</h3>
        <el-form label-width="128px" class="compose-form">
          <el-form-item label="Paper name">
            <el-input v-model="paperForm.paperName" placeholder="Enter paper name" />
          </el-form-item>
          <el-form-item label="Subject">
            <el-select v-model="paperForm.subjectId" filterable placeholder="Select subject" class="form-control">
              <el-option v-for="item in subjectOptions" :key="item.id" :label="item.label" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="Creator">
            <el-select v-model="paperForm.creatorId" filterable clearable placeholder="Select teacher" class="form-control">
              <el-option v-for="item in teacherOptions" :key="item.id" :label="item.label" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="Expected score">
            <el-input-number v-model="paperForm.expectedTotalScore" :min="1" class="form-control" />
          </el-form-item>
          <el-form-item label="Pass score">
            <el-input-number v-model="paperForm.passScore" :min="0" class="form-control" />
          </el-form-item>
        </el-form>

        <div class="quota-block">
          <h4>Question Type Quotas</h4>
          <div class="quota-grid">
            <label v-for="item in questionTypes" :key="item.value">
              <span>{{ item.label }}</span>
              <el-input-number v-model="typeQuotas[item.value]" :min="0" controls-position="right" />
            </label>
          </div>
        </div>

        <div class="compose-actions">
          <el-button @click="loadBaseData">Refresh</el-button>
          <el-button type="primary" :loading="submitting" @click="submitCompose">Validate and Create</el-button>
        </div>
      </section>

      <section class="compose-panel">
        <h3>Question Bank</h3>
        <div class="question-list">
          <article
            v-for="question in filteredQuestions"
            :key="question.id"
            :class="['question-card', { selected: selectedQuestionIds.has(question.id) }]"
          >
            <div>
              <strong>{{ question.title }}</strong>
              <span>{{ typeLabel(question.questionType) }} / {{ subjectLabel(question.subjectId) }} / {{ question.score }} pts</span>
            </div>
            <el-button
              :type="selectedQuestionIds.has(question.id) ? 'danger' : 'primary'"
              plain
              @click="toggleQuestion(question)"
            >
              {{ selectedQuestionIds.has(question.id) ? 'Remove' : 'Add' }}
            </el-button>
          </article>
        </div>
      </section>
    </div>

    <section class="compose-panel selected-panel">
      <div class="page-heading compact">
        <div>
          <p>selected questions</p>
          <h3>Paper Question List</h3>
        </div>
        <el-button text type="danger" @click="selectedQuestions = []">Clear</el-button>
      </div>
      <el-table :data="selectedQuestions" border stripe empty-text="Add questions from the question bank">
        <el-table-column prop="id" label="ID" width="90" />
        <el-table-column prop="title" label="Title" min-width="260" show-overflow-tooltip />
        <el-table-column label="Type" width="120">
          <template #default="{ row }">{{ typeLabel(row.questionType) }}</template>
        </el-table-column>
        <el-table-column label="Subject" width="160">
          <template #default="{ row }">{{ subjectLabel(row.subjectId) }}</template>
        </el-table-column>
        <el-table-column label="Score" width="170">
          <template #default="{ row }">
            <el-input-number v-model="row.questionScore" :min="1" controls-position="right" />
          </template>
        </el-table-column>
      </el-table>
    </section>

    <section v-if="composeResult" class="compose-panel result-panel">
      <div class="page-heading compact">
        <div>
          <p>validation result</p>
          <h3>Rule Check Result</h3>
        </div>
        <el-tag :type="composeResult.valid ? 'success' : 'danger'" effect="dark">
          {{ composeResult.valid ? 'Passed' : 'Rejected' }}
        </el-tag>
      </div>
      <div class="result-metrics">
        <span>Paper ID: {{ composeResult.paperId ?? '-' }}</span>
        <span>Questions: {{ composeResult.questionCount ?? 0 }}</span>
        <span>Total: {{ composeResult.actualTotalScore ?? 0 }}</span>
      </div>
      <el-alert
        v-for="error in composeResult.errors ?? []"
        :key="error"
        :title="error"
        type="error"
        show-icon
        :closable="false"
      />
      <el-alert
        v-for="warning in composeResult.warnings ?? []"
        :key="warning"
        :title="warning"
        type="success"
        show-icon
        :closable="false"
      />
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { examPaperApi } from '@/api/modules/exam_paper'
import { questionApi } from '@/api/modules/question'
import { subjectApi } from '@/api/modules/subject'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const questionTypes = [
  { value: 1, label: 'Single choice' },
  { value: 2, label: 'Multiple choice' },
  { value: 3, label: 'True/False' },
  { value: 4, label: 'Blank filling' },
  { value: 5, label: 'Short answer' },
]

const paperForm = reactive({
  paperName: 'Generated validation paper',
  subjectId: 1,
  creatorId: 2,
  expectedTotalScore: 10,
  passScore: 6,
})
const typeQuotas = reactive<Record<number, number>>({
  1: 2,
  2: 0,
  3: 0,
  4: 0,
  5: 0,
})
const questions = ref<Row[]>([])
const selectedQuestions = ref<Row[]>([])
const subjectOptions = ref<Array<{ id: number; label: string }>>([])
const teacherOptions = ref<Array<{ id: number; label: string }>>([])
const composeResult = ref<Row | null>(null)
const submitting = ref(false)

const selectedQuestionIds = computed(() => new Set(selectedQuestions.value.map(item => item.id)))
const filteredQuestions = computed(() => questions.value.filter(item => item.status === 1))
const actualTotalScore = computed(() =>
  selectedQuestions.value.reduce((total, item) => total + Number(item.questionScore ?? 0), 0),
)

function pagePayload(response: any) {
  return response?.data ?? response ?? {}
}

function typeLabel(value: number | string | undefined) {
  return questionTypes.find(item => `${item.value}` === `${value}`)?.label ?? `Type ${value ?? '-'}`
}

function subjectLabel(value: number | string | undefined) {
  if (value === undefined || value === null) {
    return '-'
  }
  return subjectOptions.value.find(item => `${item.id}` === `${value}`)?.label ?? `Subject #${value}`
}

async function loadBaseData() {
  const [subjectResponse, userResponse, questionResponse] = await Promise.all([
    subjectApi.page({ current: 1, size: 100 }) as any,
    sysUserApi.page({ current: 1, size: 100 }) as any,
    questionApi.page({ current: 1, size: 200 }) as any,
  ])
  subjectOptions.value = (pagePayload(subjectResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    label: item.subjectName ? `${item.subjectName}` : `Subject #${item.id}`,
  }))
  teacherOptions.value = (pagePayload(userResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    label: item.realName ? `${item.realName}` : `User #${item.id}`,
  }))
  questions.value = (pagePayload(questionResponse).records ?? []).map((item: Row) => ({
    ...item,
    questionScore: Number(item.score ?? 0),
  }))
}

function toggleQuestion(question: Row) {
  if (selectedQuestionIds.value.has(question.id)) {
    selectedQuestions.value = selectedQuestions.value.filter(item => item.id !== question.id)
    return
  }
  selectedQuestions.value = [
    ...selectedQuestions.value,
    {
      ...question,
      questionScore: Number(question.score ?? 0),
    },
  ]
}

async function submitCompose() {
  submitting.value = true
  composeResult.value = null
  try {
    const response = await examPaperApi.compose({
      paperName: paperForm.paperName,
      subjectId: paperForm.subjectId,
      creatorId: paperForm.creatorId,
      expectedTotalScore: paperForm.expectedTotalScore,
      passScore: paperForm.passScore,
      paperType: 1,
      status: 1,
      description: 'Created by the paper composition workspace.',
      typeQuotas,
      questions: selectedQuestions.value.map((item, index) => ({
        questionId: item.id,
        questionScore: item.questionScore,
        sortOrder: index + 1,
      })),
    }) as any
    if (response.code === 0) {
      composeResult.value = response.data
      ElMessage.success('Paper created')
    } else {
      composeResult.value = response.data ?? {
        valid: false,
        errors: [response.message || 'Composition rejected'],
        actualTotalScore: actualTotalScore.value,
        questionCount: selectedQuestions.value.length,
      }
      ElMessage.error(response.message || 'Composition rejected')
    }
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  await loadBaseData()
  selectedQuestions.value = questions.value
    .filter(item => item.subjectId === paperForm.subjectId && item.questionType === 1)
    .slice(0, 2)
    .map(item => ({ ...item, questionScore: Number(item.score ?? 0) }))
})
</script>
