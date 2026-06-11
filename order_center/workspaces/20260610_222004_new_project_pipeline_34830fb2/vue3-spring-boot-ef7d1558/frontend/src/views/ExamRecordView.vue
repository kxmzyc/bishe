<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>exam_record</p>
        <h2>学生考试记录</h2>
      </div>
      <el-button type="primary" @click="openCreate">新增</el-button>
    </div>

    <div class="toolbar">
      <el-input
        v-model="keyword"
        clearable
        placeholder="输入关键词后刷新列表"
        @keyup.enter="fetchPage"
      />
      <el-button type="primary" plain @click="fetchPage">查询</el-button>
      <el-button @click="resetSearch">重置</el-button>
      <span>当前 {{ tableSummary }}</span>
    </div>

    <el-table
      v-loading="loading"
      :data="rows"
      border
      stripe
      class="data-table"
      empty-text="暂无数据，请先新增记录或接入测试数据"
    >
      <el-table-column
        prop="id"
        label="考试记录主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="考试ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(examOptions, row.examId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="学生用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.studentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="试卷ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(examPaperOptions, row.paperId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="startTime"
        label="学生实际开始考试时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="submitTime"
        label="学生实际提交试卷时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="usedSeconds"
        label="实际用时"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="objectiveScore"
        label="客观题得分"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="操作" fixed="right" width="150">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button link type="danger" @click="removeRow(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pager">
      <el-pagination
        v-model:current-page="pager.current"
        v-model:page-size="pager.size"
        background
        layout="total, sizes, prev, pager, next"
        :page-sizes="[10, 20, 50]"
        :total="pager.total"
        @size-change="handleSizeChange"
        @current-change="fetchPage"
      />
    </div>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="640px">
      <el-form label-width="132px" class="edit-form">
        <el-form-item label="考试ID">
          <el-select
            v-model="formModel.examId"
            filterable
            clearable
            placeholder="请选择考试ID"
            class="form-control"
          >
            <el-option
              v-for="item in examOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="学生用户ID">
          <el-select
            v-model="formModel.studentId"
            filterable
            clearable
            placeholder="请选择学生用户ID"
            class="form-control"
          >
            <el-option
              v-for="item in sysUserOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="试卷ID">
          <el-select
            v-model="formModel.paperId"
            filterable
            clearable
            placeholder="请选择试卷ID"
            class="form-control"
          >
            <el-option
              v-for="item in examPaperOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="学生实际开始考试时间">
          <el-date-picker
            v-model="formModel.startTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择学生实际开始考试时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="学生实际提交试卷时间">
          <el-date-picker
            v-model="formModel.submitTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择学生实际提交试卷时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="实际用时">
          <el-input-number
            v-model="formModel.usedSeconds"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="客观题得分">
          <el-input-number
            v-model="formModel.objectiveScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="主观题得分">
          <el-input-number
            v-model="formModel.subjectiveScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="最终总分">
          <el-input-number
            v-model="formModel.totalScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="是否通过">
          <el-select v-model="formModel.isPassed" placeholder="请选择是否通过" class="form-control">
              <el-option label="未通过" :value="0" />
              <el-option label="通过" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="记录状态">
          <el-select v-model="formModel.recordStatus" placeholder="请选择记录状态" class="form-control">
              <el-option label="考试中" :value="0" />
              <el-option label="待批阅" :value="1" />
              <el-option label="已批阅" :value="2" />
              <el-option label="已作废" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="考试客户端IP地址">
          <el-input v-model="formModel.clientIp" placeholder="请输入考试客户端IP地址" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitForm">保存</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { examRecordApi } from '@/api/modules/exam_record'
import { examApi } from '@/api/modules/exam'
import { sysUserApi } from '@/api/modules/sys_user'
import { examPaperApi } from '@/api/modules/exam_paper'

type Row = Record<string, any>

const isPassedOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "未通过", type: "danger" },
  1: { label: "通过", type: "success" },
}

const recordStatusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "考试中", type: "warning" },
  1: { label: "待批阅", type: "primary" },
  2: { label: "已批阅", type: "success" },
  3: { label: "已作废", type: "info" },
}
const examOptions = ref<Array<{ id: number | string; label: string }>>([])
const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])
const examPaperOptions = ref<Array<{ id: number | string; label: string }>>([])

const rows = ref<Row[]>([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const keyword = ref('')
const editingId = ref<number | string>()
const pager = reactive({
  current: 1,
  size: 10,
  total: 0,
})
const formModel = reactive<Row>({
  examId: undefined,
  studentId: undefined,
  paperId: undefined,
  startTime: null,
  submitTime: null,
  usedSeconds: undefined,
  objectiveScore: undefined,
  subjectiveScore: undefined,
  totalScore: undefined,
  isPassed: '',
  recordStatus: '',
  clientIp: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑学生考试记录' : '新增学生考试记录'))
const tableSummary = computed(() => `${rows.value.length} / ${pager.total}`)

function pagePayload(response: any) {
  return response?.data ?? response ?? {}
}

function optionLabel(options: Array<{ id: number | string; label: string }>, value: number | string | undefined) {
  if (value === undefined || value === null) {
    return '-'
  }
  return options.find(item => `${item.id}` === `${value}`)?.label ?? `#${value}`
}

async function loadExamOptions() {
  const response = await examApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  examOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.examName ? `${item.examName}` : `考试#${item.id}`,
  }))
}

async function loadSysUserOptions() {
  const response = await sysUserApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  sysUserOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.realName ? `${item.realName}` : `用户#${item.id}`,
  }))
}

async function loadExamPaperOptions() {
  const response = await examPaperApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  examPaperOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.paperName ? `${item.paperName}` : `试卷#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.examId = undefined
  formModel.studentId = undefined
  formModel.paperId = undefined
  formModel.startTime = null
  formModel.submitTime = null
  formModel.usedSeconds = undefined
  formModel.objectiveScore = undefined
  formModel.subjectiveScore = undefined
  formModel.totalScore = undefined
  formModel.isPassed = ''
  formModel.recordStatus = ''
  formModel.clientIp = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await examRecordApi.page({
      current: pager.current,
      size: pager.size,
      keyword: keyword.value || undefined,
    }) as any
    const page = pagePayload(response)
    rows.value = page.records ?? []
    pager.total = Number(page.total ?? rows.value.length)
  } finally {
    loading.value = false
  }
}

function resetSearch() {
  keyword.value = ''
  pager.current = 1
  fetchPage()
}

function openCreate() {
  resetForm()
  dialogVisible.value = true
}

function openEdit(row: Row) {
  resetForm()
  editingId.value = row.id
  formModel.examId = row.examId ?? undefined
  formModel.studentId = row.studentId ?? undefined
  formModel.paperId = row.paperId ?? undefined
  formModel.startTime = row.startTime ?? null
  formModel.submitTime = row.submitTime ?? null
  formModel.usedSeconds = row.usedSeconds ?? undefined
  formModel.objectiveScore = row.objectiveScore ?? undefined
  formModel.subjectiveScore = row.subjectiveScore ?? undefined
  formModel.totalScore = row.totalScore ?? undefined
  formModel.isPassed = row.isPassed ?? ''
  formModel.recordStatus = row.recordStatus ?? ''
  formModel.clientIp = row.clientIp ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await examRecordApi.update(editingId.value, formModel)
    } else {
      await examRecordApi.create(formModel)
    }
    ElMessage.success('保存成功')
    dialogVisible.value = false
    await fetchPage()
  } finally {
    saving.value = false
  }
}

async function removeRow(row: Row) {
  await ElMessageBox.confirm('确认删除这条记录吗？', '删除确认', { type: 'warning' })
  await examRecordApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadExamOptions(), loadSysUserOptions(), loadExamPaperOptions()])
  await fetchPage()
})
</script>
