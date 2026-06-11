<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>job_fair_registration</p>
        <h2>招聘会企业报名</h2>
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
        label="招聘会报名主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="招聘会ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(jobFairOptions, row.fairId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="报名企业ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(enterpriseProfileOptions, row.enterpriseId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="报名联系人ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(recruiterProfileOptions, row.recruiterId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="boothNo"
        label="展位号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="joinType"
        label="参会方式"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="appliedJobCount"
        label="本次招聘会拟发布或关联的岗位数量"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="auditStatus"
        label="报名审核状态"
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
        <el-form-item label="招聘会ID">
          <el-select
            v-model="formModel.fairId"
            filterable
            clearable
            placeholder="请选择招聘会ID"
            class="form-control"
          >
            <el-option
              v-for="item in jobFairOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="报名企业ID">
          <el-select
            v-model="formModel.enterpriseId"
            filterable
            clearable
            placeholder="请选择报名企业ID"
            class="form-control"
          >
            <el-option
              v-for="item in enterpriseProfileOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="报名联系人ID">
          <el-select
            v-model="formModel.recruiterId"
            filterable
            clearable
            placeholder="请选择报名联系人ID"
            class="form-control"
          >
            <el-option
              v-for="item in recruiterProfileOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="展位号">
          <el-input v-model="formModel.boothNo" placeholder="请输入展位号" />
        </el-form-item>
        <el-form-item label="参会方式">
          <el-input-number
            v-model="formModel.joinType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="本次招聘会拟发布或关联的岗位数量">
          <el-input-number
            v-model="formModel.appliedJobCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="报名审核状态">
          <el-input-number
            v-model="formModel.auditStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="报名审核备注">
          <el-input
            v-model="formModel.auditRemark"
            type="textarea"
            :rows="3"
            placeholder="请输入报名审核备注"
          />
        </el-form-item>
        <el-form-item label="报名审核时间">
          <el-date-picker
            v-model="formModel.auditTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择报名审核时间"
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
import { jobFairRegistrationApi } from '@/api/modules/job_fair_registration'
import { jobFairApi } from '@/api/modules/job_fair'
import { enterpriseProfileApi } from '@/api/modules/enterprise_profile'
import { recruiterProfileApi } from '@/api/modules/recruiter_profile'

type Row = Record<string, any>


const jobFairOptions = ref<Array<{ id: number | string; label: string }>>([])
const enterpriseProfileOptions = ref<Array<{ id: number | string; label: string }>>([])
const recruiterProfileOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  fairId: undefined,
  enterpriseId: undefined,
  recruiterId: undefined,
  boothNo: '',
  joinType: undefined,
  appliedJobCount: undefined,
  auditStatus: undefined,
  auditRemark: '',
  auditTime: null,
})

const dialogTitle = computed(() => (editingId.value ? '编辑招聘会企业报名' : '新增招聘会企业报名'))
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

async function loadJobFairOptions() {
  const response = await jobFairApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  jobFairOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadEnterpriseProfileOptions() {
  const response = await enterpriseProfileApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  enterpriseProfileOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadRecruiterProfileOptions() {
  const response = await recruiterProfileApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  recruiterProfileOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.fairId = undefined
  formModel.enterpriseId = undefined
  formModel.recruiterId = undefined
  formModel.boothNo = ''
  formModel.joinType = undefined
  formModel.appliedJobCount = undefined
  formModel.auditStatus = undefined
  formModel.auditRemark = ''
  formModel.auditTime = null
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await jobFairRegistrationApi.page({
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
  formModel.fairId = row.fairId ?? undefined
  formModel.enterpriseId = row.enterpriseId ?? undefined
  formModel.recruiterId = row.recruiterId ?? undefined
  formModel.boothNo = row.boothNo ?? ''
  formModel.joinType = row.joinType ?? undefined
  formModel.appliedJobCount = row.appliedJobCount ?? undefined
  formModel.auditStatus = row.auditStatus ?? undefined
  formModel.auditRemark = row.auditRemark ?? ''
  formModel.auditTime = row.auditTime ?? null
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await jobFairRegistrationApi.update(editingId.value, formModel)
    } else {
      await jobFairRegistrationApi.create(formModel)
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
  await jobFairRegistrationApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadJobFairOptions(), loadEnterpriseProfileOptions(), loadRecruiterProfileOptions()])
  await fetchPage()
})
</script>
