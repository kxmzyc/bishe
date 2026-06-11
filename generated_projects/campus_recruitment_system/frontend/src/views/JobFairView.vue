<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>job_fair</p>
        <h2>招聘会</h2>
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
        label="招聘会主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="组织者用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.organizerId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="fairName"
        label="招聘会名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="fairType"
        label="招聘会类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="startTime"
        label="招聘会开始时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="endTime"
        label="招聘会结束时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="location"
        label="招聘会地点或线上会议入口"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="maxEnterpriseCount"
        label="企业报名上限"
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
        <el-form-item label="组织者用户ID">
          <el-select
            v-model="formModel.organizerId"
            filterable
            clearable
            placeholder="请选择组织者用户ID"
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
        <el-form-item label="招聘会名称">
          <el-input v-model="formModel.fairName" placeholder="请输入招聘会名称" />
        </el-form-item>
        <el-form-item label="招聘会类型">
          <el-input-number
            v-model="formModel.fairType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="招聘会开始时间">
          <el-date-picker
            v-model="formModel.startTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择招聘会开始时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="招聘会结束时间">
          <el-date-picker
            v-model="formModel.endTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择招聘会结束时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="招聘会地点或线上会议入口">
          <el-input v-model="formModel.location" placeholder="请输入招聘会地点或线上会议入口" />
        </el-form-item>
        <el-form-item label="企业报名上限">
          <el-input-number
            v-model="formModel.maxEnterpriseCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="招聘会介绍">
          <el-input
            v-model="formModel.description"
            type="textarea"
            :rows="3"
            placeholder="请输入招聘会介绍"
          />
        </el-form-item>
        <el-form-item label="企业报名截止时间">
          <el-date-picker
            v-model="formModel.registrationDeadline"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择企业报名截止时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="招聘会状态">
          <el-select v-model="formModel.status" placeholder="请选择招聘会状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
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
import { jobFairApi } from '@/api/modules/job_fair'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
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
  organizerId: undefined,
  fairName: '',
  fairType: undefined,
  startTime: null,
  endTime: null,
  location: '',
  maxEnterpriseCount: undefined,
  description: '',
  registrationDeadline: null,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑招聘会' : '新增招聘会'))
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
  formModel.organizerId = undefined
  formModel.fairName = ''
  formModel.fairType = undefined
  formModel.startTime = null
  formModel.endTime = null
  formModel.location = ''
  formModel.maxEnterpriseCount = undefined
  formModel.description = ''
  formModel.registrationDeadline = null
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await jobFairApi.page({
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
  formModel.organizerId = row.organizerId ?? undefined
  formModel.fairName = row.fairName ?? ''
  formModel.fairType = row.fairType ?? undefined
  formModel.startTime = row.startTime ?? null
  formModel.endTime = row.endTime ?? null
  formModel.location = row.location ?? ''
  formModel.maxEnterpriseCount = row.maxEnterpriseCount ?? undefined
  formModel.description = row.description ?? ''
  formModel.registrationDeadline = row.registrationDeadline ?? null
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await jobFairApi.update(editingId.value, formModel)
    } else {
      await jobFairApi.create(formModel)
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
  await jobFairApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadSysUserOptions()])
  await fetchPage()
})
</script>
