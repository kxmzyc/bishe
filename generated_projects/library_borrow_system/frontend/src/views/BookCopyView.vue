<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>book_copy</p>
        <h2>图书副本</h2>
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
        label="图书副本主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="图书ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(bookOptions, row.bookId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="copyCode"
        label="馆藏条码号或副本编号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="location"
        label="馆藏位置"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="acquisitionDate"
        label="入馆日期"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="副本状态" min-width="140">
        <template #default="{ row }">
          <el-tag :type="statusOptions[row.status]?.type || 'info'" effect="plain">
            {{ statusOptions[row.status]?.label ?? row.status ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        prop="remark"
        label="副本备注"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="createTime"
        label="创建时间"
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
        <el-form-item label="图书ID">
          <el-select
            v-model="formModel.bookId"
            filterable
            clearable
            placeholder="请选择图书ID"
            class="form-control"
          >
            <el-option
              v-for="item in bookOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="馆藏条码号或副本编号">
          <el-input v-model="formModel.copyCode" placeholder="请输入馆藏条码号或副本编号" />
        </el-form-item>
        <el-form-item label="馆藏位置">
          <el-input v-model="formModel.location" placeholder="请输入馆藏位置" />
        </el-form-item>
        <el-form-item label="入馆日期">
          <el-date-picker
            v-model="formModel.acquisitionDate"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择入馆日期"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="副本状态">
          <el-select v-model="formModel.status" placeholder="请选择副本状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="副本备注">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入副本备注"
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
import { bookCopyApi } from '@/api/modules/book_copy'
import { bookApi } from '@/api/modules/book'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const bookOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  bookId: undefined,
  copyCode: '',
  location: '',
  acquisitionDate: null,
  status: '',
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑图书副本' : '新增图书副本'))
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

async function loadBookOptions() {
  const response = await bookApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  bookOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.bookId = undefined
  formModel.copyCode = ''
  formModel.location = ''
  formModel.acquisitionDate = null
  formModel.status = ''
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await bookCopyApi.page({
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
  formModel.bookId = row.bookId ?? undefined
  formModel.copyCode = row.copyCode ?? ''
  formModel.location = row.location ?? ''
  formModel.acquisitionDate = row.acquisitionDate ?? null
  formModel.status = row.status ?? ''
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await bookCopyApi.update(editingId.value, formModel)
    } else {
      await bookCopyApi.create(formModel)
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
  await bookCopyApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadBookOptions()])
  await fetchPage()
})
</script>
