<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>exam</p>
        <h2>考试发布</h2>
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
        label="考试主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="examName"
        label="考试名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="考试使用的试卷ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(examPaperOptions, row.paperId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="考试所属科目ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(subjectOptions, row.subjectId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="发布考试的教师或管理员ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.creatorId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="startTime"
        label="考试开始时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="endTime"
        label="考试结束时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="durationMinutes"
        label="考试时长"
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
        <el-form-item label="考试名称">
          <el-input v-model="formModel.examName" placeholder="请输入考试名称" />
        </el-form-item>
        <el-form-item label="考试使用的试卷ID">
          <el-select
            v-model="formModel.paperId"
            filterable
            clearable
            placeholder="请选择考试使用的试卷ID"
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
        <el-form-item label="考试所属科目ID">
          <el-select
            v-model="formModel.subjectId"
            filterable
            clearable
            placeholder="请选择考试所属科目ID"
            class="form-control"
          >
            <el-option
              v-for="item in subjectOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="发布考试的教师或管理员ID">
          <el-select
            v-model="formModel.creatorId"
            filterable
            clearable
            placeholder="请选择发布考试的教师或管理员ID"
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
        <el-form-item label="考试开始时间">
          <el-date-picker
            v-model="formModel.startTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择考试开始时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="考试结束时间">
          <el-date-picker
            v-model="formModel.endTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择考试结束时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="考试时长">
          <el-input-number
            v-model="formModel.durationMinutes"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="允许提交次数">
          <el-input-number
            v-model="formModel.allowSubmitTimes"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="考试状态">
          <el-select v-model="formModel.status" placeholder="请选择考试状态" class="form-control">
              <el-option label="未发布" :value="0" />
              <el-option label="已发布" :value="1" />
              <el-option label="已结束" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="考试备注或注意事项">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入考试备注或注意事项"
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
import { examApi } from '@/api/modules/exam'
import { examPaperApi } from '@/api/modules/exam_paper'
import { subjectApi } from '@/api/modules/subject'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "未发布", type: "info" },
  1: { label: "已发布", type: "success" },
  2: { label: "已结束", type: "primary" },
}
const examPaperOptions = ref<Array<{ id: number | string; label: string }>>([])
const subjectOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  examName: '',
  paperId: undefined,
  subjectId: undefined,
  creatorId: undefined,
  startTime: null,
  endTime: null,
  durationMinutes: undefined,
  allowSubmitTimes: undefined,
  status: '',
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑考试发布' : '新增考试发布'))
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

async function loadExamPaperOptions() {
  const response = await examPaperApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  examPaperOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.paperName ? `${item.paperName}` : `试卷#${item.id}`,
  }))
}

async function loadSubjectOptions() {
  const response = await subjectApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  subjectOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.subjectName ? `${item.subjectName}` : `科目#${item.id}`,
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
  formModel.examName = ''
  formModel.paperId = undefined
  formModel.subjectId = undefined
  formModel.creatorId = undefined
  formModel.startTime = null
  formModel.endTime = null
  formModel.durationMinutes = undefined
  formModel.allowSubmitTimes = undefined
  formModel.status = ''
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await examApi.page({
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
  formModel.examName = row.examName ?? ''
  formModel.paperId = row.paperId ?? undefined
  formModel.subjectId = row.subjectId ?? undefined
  formModel.creatorId = row.creatorId ?? undefined
  formModel.startTime = row.startTime ?? null
  formModel.endTime = row.endTime ?? null
  formModel.durationMinutes = row.durationMinutes ?? undefined
  formModel.allowSubmitTimes = row.allowSubmitTimes ?? undefined
  formModel.status = row.status ?? ''
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await examApi.update(editingId.value, formModel)
    } else {
      await examApi.create(formModel)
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
  await examApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadExamPaperOptions(), loadSubjectOptions(), loadSysUserOptions()])
  await fetchPage()
})
</script>
