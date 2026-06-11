<template>
  <section class="publish-page">
    <div class="page-heading">
      <div>
        <p>exam-lifecycle-states</p>
        <h2>Exam Publishing Wizard</h2>
      </div>
      <el-tag :type="targetStudentCount ? 'success' : 'info'" effect="plain">
        {{ targetStudentCount }} target students
      </el-tag>
    </div>

    <div class="publish-steps">
      <article><span>01</span><strong>Paper</strong><small>Only enabled papers can be published.</small></article>
      <article><span>02</span><strong>Time window</strong><small>Start time must be before end time.</small></article>
      <article><span>03</span><strong>Targets</strong><small>Assign by class and optional individual students.</small></article>
    </div>

    <div class="publish-grid">
      <section class="compose-panel">
        <h3>Exam Information</h3>
        <el-form label-width="128px" class="compose-form">
          <el-form-item label="Exam name">
            <el-input v-model="publishForm.examName" placeholder="Enter exam name" />
          </el-form-item>
          <el-form-item label="Paper">
            <el-select v-model="publishForm.paperId" filterable placeholder="Select paper" class="form-control">
              <el-option v-for="item in enabledPaperOptions" :key="item.id" :label="item.label" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="Creator">
            <el-select v-model="publishForm.creatorId" filterable placeholder="Select creator" class="form-control">
              <el-option v-for="item in teacherOptions" :key="item.id" :label="item.label" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="Time window">
            <el-date-picker
              v-model="timeRange"
              type="datetimerange"
              range-separator="to"
              start-placeholder="Start"
              end-placeholder="End"
              value-format="YYYY-MM-DDTHH:mm:ss"
              class="form-control"
            />
          </el-form-item>
          <el-form-item label="Duration">
            <el-input-number v-model="publishForm.durationMinutes" :min="1" class="form-control" />
          </el-form-item>
          <el-form-item label="Submit times">
            <el-input-number v-model="publishForm.allowSubmitTimes" :min="1" class="form-control" />
          </el-form-item>
          <el-form-item label="Remark">
            <el-input v-model="publishForm.remark" type="textarea" :rows="3" placeholder="Optional exam notes" />
          </el-form-item>
        </el-form>
      </section>

      <section class="compose-panel">
        <h3>Target Scope</h3>
        <div class="target-block">
          <h4>Assign by class</h4>
          <el-checkbox-group v-model="selectedClassIds">
            <el-checkbox v-for="item in classOptions" :key="item.id" :label="item.id">
              {{ item.label }}
            </el-checkbox>
          </el-checkbox-group>
        </div>
        <div class="target-block">
          <h4>Add individual students</h4>
          <el-select v-model="selectedStudentIds" multiple filterable placeholder="Select students" class="form-control">
            <el-option v-for="item in studentOptions" :key="item.id" :label="item.label" :value="item.id" />
          </el-select>
        </div>
        <div class="publish-actions">
          <el-button @click="loadBaseData">Refresh</el-button>
          <el-button type="primary" :loading="submitting" @click="submitPublish">Publish Exam</el-button>
        </div>
      </section>
    </div>

    <section v-if="publishResult" class="compose-panel result-panel">
      <div class="page-heading compact">
        <div>
          <p>publish result</p>
          <h3>Publish Result</h3>
        </div>
        <el-tag :type="publishResult.valid ? 'success' : 'danger'" effect="dark">
          {{ publishResult.valid ? 'Published' : 'Rejected' }}
        </el-tag>
      </div>
      <div class="result-metrics">
        <span>Exam ID: {{ publishResult.examId ?? '-' }}</span>
        <span>Paper ID: {{ publishResult.paperId ?? '-' }}</span>
        <span>Subject ID: {{ publishResult.subjectId ?? '-' }}</span>
        <span>Students: {{ publishResult.assignedStudentCount ?? 0 }}</span>
      </div>
      <el-alert v-for="error in publishResult.errors ?? []" :key="error" :title="error" type="error" show-icon :closable="false" />
      <el-alert v-for="warning in publishResult.warnings ?? []" :key="warning" :title="warning" type="success" show-icon :closable="false" />
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { examApi } from '@/api/modules/exam'
import { examPaperApi } from '@/api/modules/exam_paper'
import { studentClassApi } from '@/api/modules/student_class'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const publishForm = reactive({
  examName: 'Generated publishing lifecycle exam',
  paperId: 1,
  creatorId: 2,
  durationMinutes: 90,
  allowSubmitTimes: 1,
  remark: 'Created by the exam publishing wizard.',
})
const timeRange = ref<[string, string]>(['2026-06-20T09:00:00', '2026-06-20T10:30:00'])
const selectedClassIds = ref<number[]>([1])
const selectedStudentIds = ref<number[]>([])
const paperOptions = ref<Array<{ id: number; label: string; status: number }>>([])
const classOptions = ref<Array<{ id: number; label: string }>>([])
const teacherOptions = ref<Array<{ id: number; label: string }>>([])
const studentOptions = ref<Array<{ id: number; label: string; classId?: number }>>([])
const publishResult = ref<Row | null>(null)
const submitting = ref(false)

const enabledPaperOptions = computed(() => paperOptions.value.filter(item => item.status === 1))
const targetStudentCount = computed(() => {
  const target = new Set<number>()
  for (const classId of selectedClassIds.value) {
    studentOptions.value.filter(item => item.classId === classId).forEach(item => target.add(item.id))
  }
  selectedStudentIds.value.forEach(id => target.add(id))
  return target.size
})

function pagePayload(response: any) {
  return response?.data ?? response ?? {}
}

async function loadBaseData() {
  const [paperResponse, classResponse, userResponse] = await Promise.all([
    examPaperApi.page({ current: 1, size: 100 }) as any,
    studentClassApi.page({ current: 1, size: 100 }) as any,
    sysUserApi.page({ current: 1, size: 100 }) as any,
  ])
  paperOptions.value = (pagePayload(paperResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    status: Number(item.status ?? 0),
    label: item.paperName ? `${item.paperName} / ${item.totalScore ?? 0} pts` : `Paper #${item.id}`,
  }))
  classOptions.value = (pagePayload(classResponse).records ?? []).map((item: Row) => ({
    id: Number(item.id),
    label: item.className ? `${item.className}` : `Class #${item.id}`,
  }))
  const users = pagePayload(userResponse).records ?? []
  teacherOptions.value = users
    .filter((item: Row) => item.roleType === 1 || item.roleType === 2)
    .map((item: Row) => ({
      id: Number(item.id),
      label: item.realName ? `${item.realName}` : `User #${item.id}`,
    }))
  studentOptions.value = users
    .filter((item: Row) => item.roleType === 3 && item.status === 1)
    .map((item: Row) => ({
      id: Number(item.id),
      classId: item.classId === undefined || item.classId === null ? undefined : Number(item.classId),
      label: item.realName ? `${item.realName} / Class #${item.classId ?? '-'}` : `Student #${item.id}`,
    }))
}

async function submitPublish() {
  submitting.value = true
  publishResult.value = null
  try {
    const response = await examApi.publish({
      examName: publishForm.examName,
      paperId: publishForm.paperId,
      creatorId: publishForm.creatorId,
      startTime: timeRange.value?.[0],
      endTime: timeRange.value?.[1],
      durationMinutes: publishForm.durationMinutes,
      allowSubmitTimes: publishForm.allowSubmitTimes,
      remark: publishForm.remark,
      classIds: selectedClassIds.value,
      studentIds: selectedStudentIds.value,
    }) as any
    if (response.code === 0) {
      publishResult.value = response.data
      ElMessage.success('Exam published')
    } else {
      publishResult.value = response.data ?? {
        valid: false,
        errors: [response.message || 'Exam publish rejected'],
        assignedStudentCount: targetStudentCount.value,
      }
      ElMessage.error(response.message || 'Exam publish rejected')
    }
  } finally {
    submitting.value = false
  }
}

onMounted(loadBaseData)
</script>
