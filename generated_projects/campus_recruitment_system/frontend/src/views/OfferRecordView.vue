<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>offer_record</p>
        <h2>录用通知</h2>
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
        label="录用通知主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="投递记录ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(jobApplicationOptions, row.applicationId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="offerNo"
        label="Offer编号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="salaryAmount"
        label="录用月薪金额"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="workCity"
        label="录用工作城市"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="reportDate"
        label="预计报到日期"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="probationMonths"
        label="试用期月数"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="offerContent"
        label="录用通知正文"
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
        <el-form-item label="Offer编号">
          <el-input v-model="formModel.offerNo" placeholder="请输入Offer编号" />
        </el-form-item>
        <el-form-item label="录用月薪金额">
          <el-input-number
            v-model="formModel.salaryAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="录用工作城市">
          <el-input v-model="formModel.workCity" placeholder="请输入录用工作城市" />
        </el-form-item>
        <el-form-item label="预计报到日期">
          <el-date-picker
            v-model="formModel.reportDate"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择预计报到日期"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="试用期月数">
          <el-input-number
            v-model="formModel.probationMonths"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="录用通知正文">
          <el-input
            v-model="formModel.offerContent"
            type="textarea"
            :rows="3"
            placeholder="请输入录用通知正文"
          />
        </el-form-item>
        <el-form-item label="Offer状态">
          <el-select v-model="formModel.status" placeholder="请选择Offer状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="学生响应Offer的时间">
          <el-date-picker
            v-model="formModel.responseTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择学生响应Offer的时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="Offer过期时间">
          <el-date-picker
            v-model="formModel.expireTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择Offer过期时间"
            class="form-control"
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
import { offerRecordApi } from '@/api/modules/offer_record'
import { jobApplicationApi } from '@/api/modules/job_application'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const jobApplicationOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  offerNo: '',
  salaryAmount: undefined,
  workCity: '',
  reportDate: null,
  probationMonths: undefined,
  offerContent: '',
  status: '',
  responseTime: null,
  expireTime: null,
})

const dialogTitle = computed(() => (editingId.value ? '编辑录用通知' : '新增录用通知'))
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

function resetForm() {
  editingId.value = undefined
  formModel.applicationId = undefined
  formModel.offerNo = ''
  formModel.salaryAmount = undefined
  formModel.workCity = ''
  formModel.reportDate = null
  formModel.probationMonths = undefined
  formModel.offerContent = ''
  formModel.status = ''
  formModel.responseTime = null
  formModel.expireTime = null
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await offerRecordApi.page({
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
  formModel.offerNo = row.offerNo ?? ''
  formModel.salaryAmount = row.salaryAmount ?? undefined
  formModel.workCity = row.workCity ?? ''
  formModel.reportDate = row.reportDate ?? null
  formModel.probationMonths = row.probationMonths ?? undefined
  formModel.offerContent = row.offerContent ?? ''
  formModel.status = row.status ?? ''
  formModel.responseTime = row.responseTime ?? null
  formModel.expireTime = row.expireTime ?? null
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await offerRecordApi.update(editingId.value, formModel)
    } else {
      await offerRecordApi.create(formModel)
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
  await offerRecordApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadJobApplicationOptions()])
  await fetchPage()
})
</script>
