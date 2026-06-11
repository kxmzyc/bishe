<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>job_application</p>
        <h2>岗位投递</h2>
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
        label="岗位投递主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="岗位ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(jobPositionOptions, row.jobId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="投递学生档案ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(studentProfileOptions, row.studentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="投递使用的简历ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(resumeOptions, row.resumeId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="applicationNo"
        label="投递编号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="applyTime"
        label="投递时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="投递状态" min-width="140">
        <template #default="{ row }">
          <el-tag :type="statusOptions[row.status]?.type || 'info'" effect="plain">
            {{ statusOptions[row.status]?.label ?? row.status ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        prop="enterpriseRemark"
        label="企业处理备注"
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
        <el-form-item label="岗位ID">
          <el-select
            v-model="formModel.jobId"
            filterable
            clearable
            placeholder="请选择岗位ID"
            class="form-control"
          >
            <el-option
              v-for="item in jobPositionOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="投递学生档案ID">
          <el-select
            v-model="formModel.studentId"
            filterable
            clearable
            placeholder="请选择投递学生档案ID"
            class="form-control"
          >
            <el-option
              v-for="item in studentProfileOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="投递使用的简历ID">
          <el-select
            v-model="formModel.resumeId"
            filterable
            clearable
            placeholder="请选择投递使用的简历ID"
            class="form-control"
          >
            <el-option
              v-for="item in resumeOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="投递编号">
          <el-input v-model="formModel.applicationNo" placeholder="请输入投递编号" />
        </el-form-item>
        <el-form-item label="投递时间">
          <el-date-picker
            v-model="formModel.applyTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择投递时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="投递状态">
          <el-select v-model="formModel.status" placeholder="请选择投递状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="企业处理备注">
          <el-input
            v-model="formModel.enterpriseRemark"
            type="textarea"
            :rows="3"
            placeholder="请输入企业处理备注"
          />
        </el-form-item>
        <el-form-item label="学生投递备注">
          <el-input
            v-model="formModel.studentRemark"
            type="textarea"
            :rows="3"
            placeholder="请输入学生投递备注"
          />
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
import { jobApplicationApi } from '@/api/modules/job_application'
import { jobPositionApi } from '@/api/modules/job_position'
import { studentProfileApi } from '@/api/modules/student_profile'
import { resumeApi } from '@/api/modules/resume'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const jobPositionOptions = ref<Array<{ id: number | string; label: string }>>([])
const studentProfileOptions = ref<Array<{ id: number | string; label: string }>>([])
const resumeOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  jobId: undefined,
  studentId: undefined,
  resumeId: undefined,
  applicationNo: '',
  applyTime: null,
  status: '',
  enterpriseRemark: '',
  studentRemark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑岗位投递' : '新增岗位投递'))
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

async function loadJobPositionOptions() {
  const response = await jobPositionApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  jobPositionOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadStudentProfileOptions() {
  const response = await studentProfileApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  studentProfileOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadResumeOptions() {
  const response = await resumeApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  resumeOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.jobId = undefined
  formModel.studentId = undefined
  formModel.resumeId = undefined
  formModel.applicationNo = ''
  formModel.applyTime = null
  formModel.status = ''
  formModel.enterpriseRemark = ''
  formModel.studentRemark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await jobApplicationApi.page({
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
  formModel.jobId = row.jobId ?? undefined
  formModel.studentId = row.studentId ?? undefined
  formModel.resumeId = row.resumeId ?? undefined
  formModel.applicationNo = row.applicationNo ?? ''
  formModel.applyTime = row.applyTime ?? null
  formModel.status = row.status ?? ''
  formModel.enterpriseRemark = row.enterpriseRemark ?? ''
  formModel.studentRemark = row.studentRemark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await jobApplicationApi.update(editingId.value, formModel)
    } else {
      await jobApplicationApi.create(formModel)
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
  await jobApplicationApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadJobPositionOptions(), loadStudentProfileOptions(), loadResumeOptions()])
  await fetchPage()
})
</script>
