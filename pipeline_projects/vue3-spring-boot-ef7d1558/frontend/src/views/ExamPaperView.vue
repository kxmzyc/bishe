<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>exam_paper</p>
        <h2>考试试卷</h2>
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
        label="试卷主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="paperName"
        label="试卷名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="所属科目ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(subjectOptions, row.subjectId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="创建试卷的教师或管理员ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.creatorId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="totalScore"
        label="试卷总分"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="passScore"
        label="及格分数"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="questionCount"
        label="试卷题目数量"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="试卷类型" min-width="140">
        <template #default="{ row }">
          <el-tag :type="paperTypeOptions[row.paperType]?.type || 'info'" effect="plain">
            {{ paperTypeOptions[row.paperType]?.label ?? row.paperType ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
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
        <el-form-item label="试卷名称">
          <el-input v-model="formModel.paperName" placeholder="请输入试卷名称" />
        </el-form-item>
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
        <el-form-item label="创建试卷的教师或管理员ID">
          <el-select
            v-model="formModel.creatorId"
            filterable
            clearable
            placeholder="请选择创建试卷的教师或管理员ID"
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
        <el-form-item label="试卷总分">
          <el-input-number
            v-model="formModel.totalScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="及格分数">
          <el-input-number
            v-model="formModel.passScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="试卷题目数量">
          <el-input-number
            v-model="formModel.questionCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="试卷类型">
          <el-select v-model="formModel.paperType" placeholder="请选择试卷类型" class="form-control">
              <el-option label="固定试卷" :value="1" />
              <el-option label="随机试卷" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="试卷状态">
          <el-select v-model="formModel.status" placeholder="请选择试卷状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="试卷说明">
          <el-input
            v-model="formModel.description"
            type="textarea"
            :rows="3"
            placeholder="请输入试卷说明"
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
import { examPaperApi } from '@/api/modules/exam_paper'
import { subjectApi } from '@/api/modules/subject'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const paperTypeOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  1: { label: "固定试卷", type: "primary" },
  2: { label: "随机试卷", type: "warning" },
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
  paperName: '',
  subjectId: undefined,
  creatorId: undefined,
  totalScore: undefined,
  passScore: undefined,
  questionCount: undefined,
  paperType: '',
  status: '',
  description: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑考试试卷' : '新增考试试卷'))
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
  formModel.paperName = ''
  formModel.subjectId = undefined
  formModel.creatorId = undefined
  formModel.totalScore = undefined
  formModel.passScore = undefined
  formModel.questionCount = undefined
  formModel.paperType = ''
  formModel.status = ''
  formModel.description = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await examPaperApi.page({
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
  formModel.paperName = row.paperName ?? ''
  formModel.subjectId = row.subjectId ?? undefined
  formModel.creatorId = row.creatorId ?? undefined
  formModel.totalScore = row.totalScore ?? undefined
  formModel.passScore = row.passScore ?? undefined
  formModel.questionCount = row.questionCount ?? undefined
  formModel.paperType = row.paperType ?? ''
  formModel.status = row.status ?? ''
  formModel.description = row.description ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await examPaperApi.update(editingId.value, formModel)
    } else {
      await examPaperApi.create(formModel)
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
  await examPaperApi.remove(row.id)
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
