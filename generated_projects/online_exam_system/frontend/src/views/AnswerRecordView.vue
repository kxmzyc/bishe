<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>answer_record</p>
        <h2>学生答题记录</h2>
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
        label="答题记录主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="考试记录ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(examRecordOptions, row.examRecordId) }}</span>
        </template>
      </el-table-column>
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
      <el-table-column label="题目ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(questionOptions, row.questionId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="答题时题型快照" min-width="140">
        <template #default="{ row }">
          <el-tag :type="questionTypeOptions[row.questionType]?.type || 'info'" effect="plain">
            {{ questionTypeOptions[row.questionType]?.label ?? row.questionType ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        prop="answerContent"
        label="学生作答内容"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="standardAnswer"
        label="标准答案快照"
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
        <el-form-item label="考试记录ID">
          <el-select
            v-model="formModel.examRecordId"
            filterable
            clearable
            placeholder="请选择考试记录ID"
            class="form-control"
          >
            <el-option
              v-for="item in examRecordOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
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
        <el-form-item label="题目ID">
          <el-select
            v-model="formModel.questionId"
            filterable
            clearable
            placeholder="请选择题目ID"
            class="form-control"
          >
            <el-option
              v-for="item in questionOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="答题时题型快照">
          <el-select v-model="formModel.questionType" placeholder="请选择答题时题型快照" class="form-control">
              <el-option label="单选题" :value="1" />
              <el-option label="多选题" :value="2" />
              <el-option label="判断题" :value="3" />
              <el-option label="填空题" :value="4" />
              <el-option label="简答题" :value="5" />
          </el-select>
        </el-form-item>
        <el-form-item label="学生作答内容">
          <el-input
            v-model="formModel.answerContent"
            type="textarea"
            :rows="3"
            placeholder="请输入学生作答内容"
          />
        </el-form-item>
        <el-form-item label="标准答案快照">
          <el-input v-model="formModel.standardAnswer" placeholder="请输入标准答案快照" />
        </el-form-item>
        <el-form-item label="本题满分">
          <el-input-number
            v-model="formModel.questionScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="学生本题实际得分">
          <el-input-number
            v-model="formModel.getScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="是否答对">
          <el-select v-model="formModel.isCorrect" placeholder="请选择是否答对" class="form-control">
              <el-option label="错误" :value="0" />
              <el-option label="正确" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="判题状态">
          <el-select v-model="formModel.judgeStatus" placeholder="请选择判题状态" class="form-control">
              <el-option label="未判题" :value="0" />
              <el-option label="系统判题" :value="1" />
              <el-option label="教师批阅" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="教师批阅评语">
          <el-input v-model="formModel.teacherComment" placeholder="请输入教师批阅评语" />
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
import { answerRecordApi } from '@/api/modules/answer_record'
import { examRecordApi } from '@/api/modules/exam_record'
import { examApi } from '@/api/modules/exam'
import { sysUserApi } from '@/api/modules/sys_user'
import { questionApi } from '@/api/modules/question'

type Row = Record<string, any>

const questionTypeOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  1: { label: "单选题", type: "primary" },
  2: { label: "多选题", type: "warning" },
  3: { label: "判断题", type: "success" },
  4: { label: "填空题", type: "info" },
  5: { label: "简答题", type: "danger" },
}

const isCorrectOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "错误", type: "danger" },
  1: { label: "正确", type: "success" },
}

const judgeStatusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "未判题", type: "warning" },
  1: { label: "系统判题", type: "success" },
  2: { label: "教师批阅", type: "primary" },
}
const examRecordOptions = ref<Array<{ id: number | string; label: string }>>([])
const examOptions = ref<Array<{ id: number | string; label: string }>>([])
const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])
const questionOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  examRecordId: undefined,
  examId: undefined,
  studentId: undefined,
  questionId: undefined,
  questionType: '',
  answerContent: '',
  standardAnswer: '',
  questionScore: undefined,
  getScore: undefined,
  isCorrect: '',
  judgeStatus: '',
  teacherComment: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑学生答题记录' : '新增学生答题记录'))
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

async function loadExamRecordOptions() {
  const response = await examRecordApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  examRecordOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `考试记录#${item.id}`,
  }))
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

async function loadQuestionOptions() {
  const response = await questionApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  questionOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.title ? `${item.title}` : `题目#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.examRecordId = undefined
  formModel.examId = undefined
  formModel.studentId = undefined
  formModel.questionId = undefined
  formModel.questionType = ''
  formModel.answerContent = ''
  formModel.standardAnswer = ''
  formModel.questionScore = undefined
  formModel.getScore = undefined
  formModel.isCorrect = ''
  formModel.judgeStatus = ''
  formModel.teacherComment = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await answerRecordApi.page({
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
  formModel.examRecordId = row.examRecordId ?? undefined
  formModel.examId = row.examId ?? undefined
  formModel.studentId = row.studentId ?? undefined
  formModel.questionId = row.questionId ?? undefined
  formModel.questionType = row.questionType ?? ''
  formModel.answerContent = row.answerContent ?? ''
  formModel.standardAnswer = row.standardAnswer ?? ''
  formModel.questionScore = row.questionScore ?? undefined
  formModel.getScore = row.getScore ?? undefined
  formModel.isCorrect = row.isCorrect ?? ''
  formModel.judgeStatus = row.judgeStatus ?? ''
  formModel.teacherComment = row.teacherComment ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await answerRecordApi.update(editingId.value, formModel)
    } else {
      await answerRecordApi.create(formModel)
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
  await answerRecordApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadExamRecordOptions(), loadExamOptions(), loadSysUserOptions(), loadQuestionOptions()])
  await fetchPage()
})
</script>
