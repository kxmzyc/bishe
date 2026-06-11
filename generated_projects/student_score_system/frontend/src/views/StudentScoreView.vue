<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>student_score</p>
        <h2>学生成绩</h2>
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
        label="主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="教学任务ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(teachingTaskOptions, row.teachingTaskId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="学生ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(studentOptions, row.studentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="usualScore"
        label="平时成绩"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="examScore"
        label="期末或考试成绩"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="totalScore"
        label="总评成绩"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="gradePoint"
        label="绩点"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="passFlag"
        label="是否通过"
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
        <el-form-item label="教学任务ID">
          <el-select
            v-model="formModel.teachingTaskId"
            filterable
            clearable
            placeholder="请选择教学任务ID"
            class="form-control"
          >
            <el-option
              v-for="item in teachingTaskOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="学生ID">
          <el-select
            v-model="formModel.studentId"
            filterable
            clearable
            placeholder="请选择学生ID"
            class="form-control"
          >
            <el-option
              v-for="item in studentOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="平时成绩">
          <el-input-number
            v-model="formModel.usualScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="期末或考试成绩">
          <el-input-number
            v-model="formModel.examScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="总评成绩">
          <el-input-number
            v-model="formModel.totalScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="绩点">
          <el-input-number
            v-model="formModel.gradePoint"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="是否通过">
          <el-input-number
            v-model="formModel.passFlag"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="成绩状态">
          <el-input-number
            v-model="formModel.scoreStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="提交时间">
          <el-date-picker
            v-model="formModel.submitTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择提交时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="审核时间">
          <el-date-picker
            v-model="formModel.auditTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择审核时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="审核用户ID">
          <el-select
            v-model="formModel.auditUserId"
            filterable
            clearable
            placeholder="请选择审核用户ID"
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
        <el-form-item label="成绩备注">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入成绩备注"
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
import { studentScoreApi } from '@/api/modules/student_score'
import { teachingTaskApi } from '@/api/modules/teaching_task'
import { studentApi } from '@/api/modules/student'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>


const teachingTaskOptions = ref<Array<{ id: number | string; label: string }>>([])
const studentOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  teachingTaskId: undefined,
  studentId: undefined,
  usualScore: undefined,
  examScore: undefined,
  totalScore: undefined,
  gradePoint: undefined,
  passFlag: undefined,
  scoreStatus: undefined,
  submitTime: null,
  auditTime: null,
  auditUserId: undefined,
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑学生成绩' : '新增学生成绩'))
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

async function loadTeachingTaskOptions() {
  const response = await teachingTaskApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  teachingTaskOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadStudentOptions() {
  const response = await studentApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  studentOptions.value = (page.records ?? []).map((item: Row) => ({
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
  formModel.teachingTaskId = undefined
  formModel.studentId = undefined
  formModel.usualScore = undefined
  formModel.examScore = undefined
  formModel.totalScore = undefined
  formModel.gradePoint = undefined
  formModel.passFlag = undefined
  formModel.scoreStatus = undefined
  formModel.submitTime = null
  formModel.auditTime = null
  formModel.auditUserId = undefined
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await studentScoreApi.page({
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
  formModel.teachingTaskId = row.teachingTaskId ?? undefined
  formModel.studentId = row.studentId ?? undefined
  formModel.usualScore = row.usualScore ?? undefined
  formModel.examScore = row.examScore ?? undefined
  formModel.totalScore = row.totalScore ?? undefined
  formModel.gradePoint = row.gradePoint ?? undefined
  formModel.passFlag = row.passFlag ?? undefined
  formModel.scoreStatus = row.scoreStatus ?? undefined
  formModel.submitTime = row.submitTime ?? null
  formModel.auditTime = row.auditTime ?? null
  formModel.auditUserId = row.auditUserId ?? undefined
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await studentScoreApi.update(editingId.value, formModel)
    } else {
      await studentScoreApi.create(formModel)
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
  await studentScoreApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadTeachingTaskOptions(), loadStudentOptions(), loadSysUserOptions()])
  await fetchPage()
})
</script>
