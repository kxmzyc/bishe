<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>question</p>
        <h2>题库题目</h2>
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
        label="题目主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="所属科目ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(subjectOptions, row.subjectId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="出题人用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.creatorId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="题型" min-width="140">
        <template #default="{ row }">
          <el-tag :type="questionTypeOptions[row.questionType]?.type || 'info'" effect="plain">
            {{ questionTypeOptions[row.questionType]?.label ?? row.questionType ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="难度等级" min-width="140">
        <template #default="{ row }">
          <el-tag :type="difficultyOptions[row.difficulty]?.type || 'info'" effect="plain">
            {{ difficultyOptions[row.difficulty]?.label ?? row.difficulty ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        prop="title"
        label="题干内容"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="analysis"
        label="题目解析"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="answerText"
        label="标准答案文本"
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
        <el-form-item label="所属科目ID">
          <el-select
            v-model="formModel.subjectId"
            filterable
            clearable
            placeholder="请选择所属科目ID"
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
        <el-form-item label="出题人用户ID">
          <el-select
            v-model="formModel.creatorId"
            filterable
            clearable
            placeholder="请选择出题人用户ID"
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
        <el-form-item label="题型">
          <el-select v-model="formModel.questionType" placeholder="请选择题型" class="form-control">
              <el-option label="单选题" :value="1" />
              <el-option label="多选题" :value="2" />
              <el-option label="判断题" :value="3" />
              <el-option label="填空题" :value="4" />
              <el-option label="简答题" :value="5" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度等级">
          <el-select v-model="formModel.difficulty" placeholder="请选择难度等级" class="form-control">
              <el-option label="简单" :value="1" />
              <el-option label="中等" :value="2" />
              <el-option label="困难" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="题干内容">
          <el-input
            v-model="formModel.title"
            type="textarea"
            :rows="3"
            placeholder="请输入题干内容"
          />
        </el-form-item>
        <el-form-item label="题目解析">
          <el-input
            v-model="formModel.analysis"
            type="textarea"
            :rows="3"
            placeholder="请输入题目解析"
          />
        </el-form-item>
        <el-form-item label="标准答案文本">
          <el-input v-model="formModel.answerText" placeholder="请输入标准答案文本" />
        </el-form-item>
        <el-form-item label="题目默认分值">
          <el-input-number
            v-model="formModel.score"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="题目状态">
          <el-select v-model="formModel.status" placeholder="请选择题目状态" class="form-control">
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
import { questionApi } from '@/api/modules/question'
import { subjectApi } from '@/api/modules/subject'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const questionTypeOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  1: { label: "单选题", type: "primary" },
  2: { label: "多选题", type: "warning" },
  3: { label: "判断题", type: "success" },
  4: { label: "填空题", type: "info" },
  5: { label: "简答题", type: "danger" },
}

const difficultyOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  1: { label: "简单", type: "success" },
  2: { label: "中等", type: "warning" },
  3: { label: "困难", type: "danger" },
}

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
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
  subjectId: undefined,
  creatorId: undefined,
  questionType: '',
  difficulty: '',
  title: '',
  analysis: '',
  answerText: '',
  score: undefined,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑题库题目' : '新增题库题目'))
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
  formModel.subjectId = undefined
  formModel.creatorId = undefined
  formModel.questionType = ''
  formModel.difficulty = ''
  formModel.title = ''
  formModel.analysis = ''
  formModel.answerText = ''
  formModel.score = undefined
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await questionApi.page({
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
  formModel.subjectId = row.subjectId ?? undefined
  formModel.creatorId = row.creatorId ?? undefined
  formModel.questionType = row.questionType ?? ''
  formModel.difficulty = row.difficulty ?? ''
  formModel.title = row.title ?? ''
  formModel.analysis = row.analysis ?? ''
  formModel.answerText = row.answerText ?? ''
  formModel.score = row.score ?? undefined
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await questionApi.update(editingId.value, formModel)
    } else {
      await questionApi.create(formModel)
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
  await questionApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadSubjectOptions(), loadSysUserOptions()])
  await fetchPage()
})
</script>
