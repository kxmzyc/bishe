<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>exam_student</p>
        <h2>考试考生</h2>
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
        label="考试考生关联主键ID"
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
      <el-table-column label="学生考试时所属班级ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(studentClassOptions, row.classId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="分配方式" min-width="140">
        <template #default="{ row }">
          <el-tag :type="assignTypeOptions[row.assignType]?.type || 'info'" effect="plain">
            {{ assignTypeOptions[row.assignType]?.label ?? row.assignType ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="考试参与状态" min-width="140">
        <template #default="{ row }">
          <el-tag :type="statusOptions[row.status]?.type || 'info'" effect="plain">
            {{ statusOptions[row.status]?.label ?? row.status ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        prop="createTime"
        label="创建时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="updateTime"
        label="更新时间"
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
        <el-form-item label="学生考试时所属班级ID">
          <el-select
            v-model="formModel.classId"
            filterable
            clearable
            placeholder="请选择学生考试时所属班级ID"
            class="form-control"
          >
            <el-option
              v-for="item in studentClassOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="分配方式">
          <el-select v-model="formModel.assignType" placeholder="请选择分配方式" class="form-control">
              <el-option label="按班级" :value="1" />
              <el-option label="按学生" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="考试参与状态">
          <el-select v-model="formModel.status" placeholder="请选择考试参与状态" class="form-control">
              <el-option label="未开始" :value="0" />
              <el-option label="考试中" :value="1" />
              <el-option label="已交卷" :value="2" />
              <el-option label="缺考" :value="3" />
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
import { examStudentApi } from '@/api/modules/exam_student'
import { examApi } from '@/api/modules/exam'
import { sysUserApi } from '@/api/modules/sys_user'
import { studentClassApi } from '@/api/modules/student_class'

type Row = Record<string, any>

const assignTypeOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  1: { label: "按班级", type: "primary" },
  2: { label: "按学生", type: "success" },
}

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "未开始", type: "info" },
  1: { label: "考试中", type: "warning" },
  2: { label: "已交卷", type: "success" },
  3: { label: "缺考", type: "danger" },
}
const examOptions = ref<Array<{ id: number | string; label: string }>>([])
const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])
const studentClassOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  classId: undefined,
  assignType: '',
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑考试考生' : '新增考试考生'))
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

async function loadStudentClassOptions() {
  const response = await studentClassApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  studentClassOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.className ? `${item.className}` : `班级#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.examId = undefined
  formModel.studentId = undefined
  formModel.classId = undefined
  formModel.assignType = ''
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await examStudentApi.page({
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
  formModel.classId = row.classId ?? undefined
  formModel.assignType = row.assignType ?? ''
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await examStudentApi.update(editingId.value, formModel)
    } else {
      await examStudentApi.create(formModel)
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
  await examStudentApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadExamOptions(), loadSysUserOptions(), loadStudentClassOptions()])
  await fetchPage()
})
</script>
