<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>job_position</p>
        <h2>招聘岗位</h2>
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
        label="招聘岗位主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="发布岗位的企业ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(enterpriseProfileOptions, row.enterpriseId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="岗位发布人ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(recruiterProfileOptions, row.recruiterId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="jobName"
        label="岗位名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="jobType"
        label="岗位类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="workCity"
        label="工作城市"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="workAddress"
        label="详细工作地点或办公地址"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="recruitCount"
        label="招聘人数"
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
        <el-form-item label="发布岗位的企业ID">
          <el-select
            v-model="formModel.enterpriseId"
            filterable
            clearable
            placeholder="请选择发布岗位的企业ID"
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
        <el-form-item label="岗位发布人ID">
          <el-select
            v-model="formModel.recruiterId"
            filterable
            clearable
            placeholder="请选择岗位发布人ID"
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
        <el-form-item label="岗位名称">
          <el-input v-model="formModel.jobName" placeholder="请输入岗位名称" />
        </el-form-item>
        <el-form-item label="岗位类型">
          <el-input-number
            v-model="formModel.jobType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="工作城市">
          <el-input v-model="formModel.workCity" placeholder="请输入工作城市" />
        </el-form-item>
        <el-form-item label="详细工作地点或办公地址">
          <el-input v-model="formModel.workAddress" placeholder="请输入详细工作地点或办公地址" />
        </el-form-item>
        <el-form-item label="招聘人数">
          <el-input-number
            v-model="formModel.recruitCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="最低月薪">
          <el-input-number
            v-model="formModel.minSalary"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="最高月薪">
          <el-input-number
            v-model="formModel.maxSalary"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="学历要求">
          <el-input-number
            v-model="formModel.educationRequirement"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="专业要求">
          <el-input v-model="formModel.majorRequirement" placeholder="请输入专业要求" />
        </el-form-item>
        <el-form-item label="岗位职责描述">
          <el-input
            v-model="formModel.jobDescription"
            type="textarea"
            :rows="3"
            placeholder="请输入岗位职责描述"
          />
        </el-form-item>
        <el-form-item label="任职要求描述">
          <el-input
            v-model="formModel.jobRequirement"
            type="textarea"
            :rows="3"
            placeholder="请输入任职要求描述"
          />
        </el-form-item>
        <el-form-item label="发布状态">
          <el-input-number
            v-model="formModel.publishStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="岗位正式发布时间">
          <el-date-picker
            v-model="formModel.publishTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择岗位正式发布时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="简历投递截止日期">
          <el-date-picker
            v-model="formModel.deadlineDate"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择简历投递截止日期"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="岗位浏览次数">
          <el-input-number
            v-model="formModel.viewCount"
            :min="0"
            controls-position="right"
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
import { jobPositionApi } from '@/api/modules/job_position'
import { enterpriseProfileApi } from '@/api/modules/enterprise_profile'
import { recruiterProfileApi } from '@/api/modules/recruiter_profile'

type Row = Record<string, any>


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
  enterpriseId: undefined,
  recruiterId: undefined,
  jobName: '',
  jobType: undefined,
  workCity: '',
  workAddress: '',
  recruitCount: undefined,
  minSalary: undefined,
  maxSalary: undefined,
  educationRequirement: undefined,
  majorRequirement: '',
  jobDescription: '',
  jobRequirement: '',
  publishStatus: undefined,
  publishTime: null,
  deadlineDate: null,
  viewCount: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑招聘岗位' : '新增招聘岗位'))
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
  formModel.enterpriseId = undefined
  formModel.recruiterId = undefined
  formModel.jobName = ''
  formModel.jobType = undefined
  formModel.workCity = ''
  formModel.workAddress = ''
  formModel.recruitCount = undefined
  formModel.minSalary = undefined
  formModel.maxSalary = undefined
  formModel.educationRequirement = undefined
  formModel.majorRequirement = ''
  formModel.jobDescription = ''
  formModel.jobRequirement = ''
  formModel.publishStatus = undefined
  formModel.publishTime = null
  formModel.deadlineDate = null
  formModel.viewCount = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await jobPositionApi.page({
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
  formModel.enterpriseId = row.enterpriseId ?? undefined
  formModel.recruiterId = row.recruiterId ?? undefined
  formModel.jobName = row.jobName ?? ''
  formModel.jobType = row.jobType ?? undefined
  formModel.workCity = row.workCity ?? ''
  formModel.workAddress = row.workAddress ?? ''
  formModel.recruitCount = row.recruitCount ?? undefined
  formModel.minSalary = row.minSalary ?? undefined
  formModel.maxSalary = row.maxSalary ?? undefined
  formModel.educationRequirement = row.educationRequirement ?? undefined
  formModel.majorRequirement = row.majorRequirement ?? ''
  formModel.jobDescription = row.jobDescription ?? ''
  formModel.jobRequirement = row.jobRequirement ?? ''
  formModel.publishStatus = row.publishStatus ?? undefined
  formModel.publishTime = row.publishTime ?? null
  formModel.deadlineDate = row.deadlineDate ?? null
  formModel.viewCount = row.viewCount ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await jobPositionApi.update(editingId.value, formModel)
    } else {
      await jobPositionApi.create(formModel)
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
  await jobPositionApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadEnterpriseProfileOptions(), loadRecruiterProfileOptions()])
  await fetchPage()
})
</script>
