<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>course</p>
        <h2>课程</h2>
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
      <el-table-column label="开课院系ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(departmentOptions, row.departmentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="courseCode"
        label="课程编码"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="courseName"
        label="课程名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="courseType"
        label="课程类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="credit"
        label="课程学分"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="totalHours"
        label="总学时"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="examType"
        label="考核方式"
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
        <el-form-item label="开课院系ID">
          <el-select
            v-model="formModel.departmentId"
            filterable
            clearable
            placeholder="请选择开课院系ID"
            class="form-control"
          >
            <el-option
              v-for="item in departmentOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="课程编码">
          <el-input v-model="formModel.courseCode" placeholder="请输入课程编码" />
        </el-form-item>
        <el-form-item label="课程名称">
          <el-input v-model="formModel.courseName" placeholder="请输入课程名称" />
        </el-form-item>
        <el-form-item label="课程类型">
          <el-input-number
            v-model="formModel.courseType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="课程学分">
          <el-input-number
            v-model="formModel.credit"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="总学时">
          <el-input-number
            v-model="formModel.totalHours"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="考核方式">
          <el-input-number
            v-model="formModel.examType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="课程状态">
          <el-select v-model="formModel.status" placeholder="请选择课程状态" class="form-control">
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
import { courseApi } from '@/api/modules/course'
import { departmentApi } from '@/api/modules/department'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const departmentOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  departmentId: undefined,
  courseCode: '',
  courseName: '',
  courseType: undefined,
  credit: undefined,
  totalHours: undefined,
  examType: undefined,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑课程' : '新增课程'))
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

async function loadDepartmentOptions() {
  const response = await departmentApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  departmentOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.departmentId = undefined
  formModel.courseCode = ''
  formModel.courseName = ''
  formModel.courseType = undefined
  formModel.credit = undefined
  formModel.totalHours = undefined
  formModel.examType = undefined
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await courseApi.page({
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
  formModel.departmentId = row.departmentId ?? undefined
  formModel.courseCode = row.courseCode ?? ''
  formModel.courseName = row.courseName ?? ''
  formModel.courseType = row.courseType ?? undefined
  formModel.credit = row.credit ?? undefined
  formModel.totalHours = row.totalHours ?? undefined
  formModel.examType = row.examType ?? undefined
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await courseApi.update(editingId.value, formModel)
    } else {
      await courseApi.create(formModel)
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
  await courseApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadDepartmentOptions()])
  await fetchPage()
})
</script>
