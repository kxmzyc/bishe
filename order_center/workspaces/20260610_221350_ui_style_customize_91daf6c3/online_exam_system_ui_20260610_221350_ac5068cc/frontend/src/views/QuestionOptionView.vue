<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>question_option</p>
        <h2>题目选项</h2>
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
        label="题目选项主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="所属题目ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(questionOptions, row.questionId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="optionLabel"
        label="选项标识"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="optionContent"
        label="选项内容"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="是否正确答案" min-width="140">
        <template #default="{ row }">
          <el-tag :type="isCorrectOptions[row.isCorrect]?.type || 'info'" effect="plain">
            {{ isCorrectOptions[row.isCorrect]?.label ?? row.isCorrect ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        prop="sortOrder"
        label="选项排序号"
        min-width="150"
        show-overflow-tooltip
      />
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
        <el-form-item label="所属题目ID">
          <el-select
            v-model="formModel.questionId"
            filterable
            clearable
            placeholder="请选择所属题目ID"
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
        <el-form-item label="选项标识">
          <el-input v-model="formModel.optionLabel" placeholder="请输入选项标识" />
        </el-form-item>
        <el-form-item label="选项内容">
          <el-input
            v-model="formModel.optionContent"
            type="textarea"
            :rows="3"
            placeholder="请输入选项内容"
          />
        </el-form-item>
        <el-form-item label="是否正确答案">
          <el-select v-model="formModel.isCorrect" placeholder="请选择是否正确答案" class="form-control">
              <el-option label="错误" :value="0" />
              <el-option label="正确" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="选项排序号">
          <el-input-number
            v-model="formModel.sortOrder"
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
import { questionOptionApi } from '@/api/modules/question_option'
import { questionApi } from '@/api/modules/question'

type Row = Record<string, any>

const isCorrectOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "错误", type: "danger" },
  1: { label: "正确", type: "success" },
}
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
  questionId: undefined,
  optionLabel: '',
  optionContent: '',
  isCorrect: '',
  sortOrder: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑题目选项' : '新增题目选项'))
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
  formModel.questionId = undefined
  formModel.optionLabel = ''
  formModel.optionContent = ''
  formModel.isCorrect = ''
  formModel.sortOrder = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await questionOptionApi.page({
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
  formModel.questionId = row.questionId ?? undefined
  formModel.optionLabel = row.optionLabel ?? ''
  formModel.optionContent = row.optionContent ?? ''
  formModel.isCorrect = row.isCorrect ?? ''
  formModel.sortOrder = row.sortOrder ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await questionOptionApi.update(editingId.value, formModel)
    } else {
      await questionOptionApi.create(formModel)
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
  await questionOptionApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadQuestionOptions()])
  await fetchPage()
})
</script>
