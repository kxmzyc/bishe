<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>interview_schedule</p>
        <h2>面试安排</h2>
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
        label="面试安排主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="投递记录ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(jobApplicationOptions, row.applicationId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="面试官或招聘人员用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.interviewerId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="interviewRound"
        label="面试轮次"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="interviewType"
        label="面试方式"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="startTime"
        label="面试开始时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="endTime"
        label="面试结束时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="location"
        label="面试地点或线上会议链接"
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
        <el-form-item label="投递记录ID">
          <el-select
            v-model="formModel.applicationId"
            filterable
            clearable
            placeholder="请选择投递记录ID"
            class="form-control"
          >
            <el-option
              v-for="item in jobApplicationOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="面试官或招聘人员用户ID">
          <el-select
            v-model="formModel.interviewerId"
            filterable
            clearable
            placeholder="请选择面试官或招聘人员用户ID"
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
        <el-form-item label="面试轮次">
          <el-input-number
            v-model="formModel.interviewRound"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="面试方式">
          <el-input-number
            v-model="formModel.interviewType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="面试开始时间">
          <el-date-picker
            v-model="formModel.startTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择面试开始时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="面试结束时间">
          <el-date-picker
            v-model="formModel.endTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择面试结束时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="面试地点或线上会议链接">
          <el-input v-model="formModel.location" placeholder="请输入面试地点或线上会议链接" />
        </el-form-item>
        <el-form-item label="面试状态">
          <el-select v-model="formModel.status" placeholder="请选择面试状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="面试结果">
          <el-input-number
            v-model="formModel.result"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="面试反馈">
          <el-input v-model="formModel.feedback" placeholder="请输入面试反馈" />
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
import { interviewScheduleApi } from '@/api/modules/interview_schedule'
import { jobApplicationApi } from '@/api/modules/job_application'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const jobApplicationOptions = ref<Array<{ id: number | string; label: string }>>([])
const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  applicationId: undefined,
  interviewerId: undefined,
  interviewRound: undefined,
  interviewType: undefined,
  startTime: null,
  endTime: null,
  location: '',
  status: '',
  result: undefined,
  feedback: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑面试安排' : '新增面试安排'))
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

async function loadJobApplicationOptions() {
  const response = await jobApplicationApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  jobApplicationOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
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

function resetForm() {
  editingId.value = undefined
  formModel.applicationId = undefined
  formModel.interviewerId = undefined
  formModel.interviewRound = undefined
  formModel.interviewType = undefined
  formModel.startTime = null
  formModel.endTime = null
  formModel.location = ''
  formModel.status = ''
  formModel.result = undefined
  formModel.feedback = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await interviewScheduleApi.page({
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
  formModel.applicationId = row.applicationId ?? undefined
  formModel.interviewerId = row.interviewerId ?? undefined
  formModel.interviewRound = row.interviewRound ?? undefined
  formModel.interviewType = row.interviewType ?? undefined
  formModel.startTime = row.startTime ?? null
  formModel.endTime = row.endTime ?? null
  formModel.location = row.location ?? ''
  formModel.status = row.status ?? ''
  formModel.result = row.result ?? undefined
  formModel.feedback = row.feedback ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await interviewScheduleApi.update(editingId.value, formModel)
    } else {
      await interviewScheduleApi.create(formModel)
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
  await interviewScheduleApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadJobApplicationOptions(), loadSysUserOptions()])
  await fetchPage()
})
</script>
