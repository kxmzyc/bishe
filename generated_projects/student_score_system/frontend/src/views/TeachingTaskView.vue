<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>teaching_task</p>
        <h2>教学任务</h2>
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
      <el-table-column label="课程ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(courseOptions, row.courseId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="任课教师ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(teacherOptions, row.teacherId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="授课班级ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(classInfoOptions, row.classId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="academicYear"
        label="学年"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="semester"
        label="学期"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="maxScore"
        label="课程满分"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="usualScoreRatio"
        label="平时成绩占比百分数"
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
        <el-form-item label="课程ID">
          <el-select
            v-model="formModel.courseId"
            filterable
            clearable
            placeholder="请选择课程ID"
            class="form-control"
          >
            <el-option
              v-for="item in courseOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="任课教师ID">
          <el-select
            v-model="formModel.teacherId"
            filterable
            clearable
            placeholder="请选择任课教师ID"
            class="form-control"
          >
            <el-option
              v-for="item in teacherOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="授课班级ID">
          <el-select
            v-model="formModel.classId"
            filterable
            clearable
            placeholder="请选择授课班级ID"
            class="form-control"
          >
            <el-option
              v-for="item in classInfoOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="学年">
          <el-input v-model="formModel.academicYear" placeholder="请输入学年" />
        </el-form-item>
        <el-form-item label="学期">
          <el-input-number
            v-model="formModel.semester"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="课程满分">
          <el-input-number
            v-model="formModel.maxScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="平时成绩占比百分数">
          <el-input-number
            v-model="formModel.usualScoreRatio"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="考试成绩占比百分数">
          <el-input-number
            v-model="formModel.examScoreRatio"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="教学任务状态">
          <el-input-number
            v-model="formModel.taskStatus"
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
import { teachingTaskApi } from '@/api/modules/teaching_task'
import { courseApi } from '@/api/modules/course'
import { teacherApi } from '@/api/modules/teacher'
import { classInfoApi } from '@/api/modules/class_info'

type Row = Record<string, any>


const courseOptions = ref<Array<{ id: number | string; label: string }>>([])
const teacherOptions = ref<Array<{ id: number | string; label: string }>>([])
const classInfoOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  courseId: undefined,
  teacherId: undefined,
  classId: undefined,
  academicYear: '',
  semester: undefined,
  maxScore: undefined,
  usualScoreRatio: undefined,
  examScoreRatio: undefined,
  taskStatus: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑教学任务' : '新增教学任务'))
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

async function loadCourseOptions() {
  const response = await courseApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  courseOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadTeacherOptions() {
  const response = await teacherApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  teacherOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadClassInfoOptions() {
  const response = await classInfoApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  classInfoOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.courseId = undefined
  formModel.teacherId = undefined
  formModel.classId = undefined
  formModel.academicYear = ''
  formModel.semester = undefined
  formModel.maxScore = undefined
  formModel.usualScoreRatio = undefined
  formModel.examScoreRatio = undefined
  formModel.taskStatus = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await teachingTaskApi.page({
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
  formModel.courseId = row.courseId ?? undefined
  formModel.teacherId = row.teacherId ?? undefined
  formModel.classId = row.classId ?? undefined
  formModel.academicYear = row.academicYear ?? ''
  formModel.semester = row.semester ?? undefined
  formModel.maxScore = row.maxScore ?? undefined
  formModel.usualScoreRatio = row.usualScoreRatio ?? undefined
  formModel.examScoreRatio = row.examScoreRatio ?? undefined
  formModel.taskStatus = row.taskStatus ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await teachingTaskApi.update(editingId.value, formModel)
    } else {
      await teachingTaskApi.create(formModel)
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
  await teachingTaskApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadCourseOptions(), loadTeacherOptions(), loadClassInfoOptions()])
  await fetchPage()
})
</script>
