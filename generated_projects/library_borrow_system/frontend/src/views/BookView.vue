<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>book</p>
        <h2>图书书目</h2>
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
        label="图书主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="分类ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(bookCategoryOptions, row.categoryId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="出版社ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(publisherOptions, row.publisherId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="isbn"
        label="ISBN编号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="bookName"
        label="图书名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="author"
        label="作者名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="translator"
        label="译者名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="publishDate"
        label="出版日期"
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
        <el-form-item label="分类ID">
          <el-select
            v-model="formModel.categoryId"
            filterable
            clearable
            placeholder="请选择分类ID"
            class="form-control"
          >
            <el-option
              v-for="item in bookCategoryOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="出版社ID">
          <el-select
            v-model="formModel.publisherId"
            filterable
            clearable
            placeholder="请选择出版社ID"
            class="form-control"
          >
            <el-option
              v-for="item in publisherOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="ISBN编号">
          <el-input v-model="formModel.isbn" placeholder="请输入ISBN编号" />
        </el-form-item>
        <el-form-item label="图书名称">
          <el-input v-model="formModel.bookName" placeholder="请输入图书名称" />
        </el-form-item>
        <el-form-item label="作者名称">
          <el-input v-model="formModel.author" placeholder="请输入作者名称" />
        </el-form-item>
        <el-form-item label="译者名称">
          <el-input v-model="formModel.translator" placeholder="请输入译者名称" />
        </el-form-item>
        <el-form-item label="出版日期">
          <el-date-picker
            v-model="formModel.publishDate"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择出版日期"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="图书定价">
          <el-input-number
            v-model="formModel.price"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="图书页数">
          <el-input-number
            v-model="formModel.pages"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="图书语言">
          <el-input v-model="formModel.language" placeholder="请输入图书语言" />
        </el-form-item>
        <el-form-item label="图书简介">
          <el-input
            v-model="formModel.description"
            type="textarea"
            :rows="3"
            placeholder="请输入图书简介"
          />
        </el-form-item>
        <el-form-item label="封面图片地址">
          <el-input v-model="formModel.coverUrl" placeholder="请输入封面图片地址" />
        </el-form-item>
        <el-form-item label="书目状态">
          <el-select v-model="formModel.status" placeholder="请选择书目状态" class="form-control">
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
import { bookApi } from '@/api/modules/book'
import { bookCategoryApi } from '@/api/modules/book_category'
import { publisherApi } from '@/api/modules/publisher'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const bookCategoryOptions = ref<Array<{ id: number | string; label: string }>>([])
const publisherOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  categoryId: undefined,
  publisherId: undefined,
  isbn: '',
  bookName: '',
  author: '',
  translator: '',
  publishDate: null,
  price: undefined,
  pages: undefined,
  language: '',
  description: '',
  coverUrl: '',
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑图书书目' : '新增图书书目'))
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

async function loadBookCategoryOptions() {
  const response = await bookCategoryApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  bookCategoryOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadPublisherOptions() {
  const response = await publisherApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  publisherOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.categoryId = undefined
  formModel.publisherId = undefined
  formModel.isbn = ''
  formModel.bookName = ''
  formModel.author = ''
  formModel.translator = ''
  formModel.publishDate = null
  formModel.price = undefined
  formModel.pages = undefined
  formModel.language = ''
  formModel.description = ''
  formModel.coverUrl = ''
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await bookApi.page({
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
  formModel.categoryId = row.categoryId ?? undefined
  formModel.publisherId = row.publisherId ?? undefined
  formModel.isbn = row.isbn ?? ''
  formModel.bookName = row.bookName ?? ''
  formModel.author = row.author ?? ''
  formModel.translator = row.translator ?? ''
  formModel.publishDate = row.publishDate ?? null
  formModel.price = row.price ?? undefined
  formModel.pages = row.pages ?? undefined
  formModel.language = row.language ?? ''
  formModel.description = row.description ?? ''
  formModel.coverUrl = row.coverUrl ?? ''
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await bookApi.update(editingId.value, formModel)
    } else {
      await bookApi.create(formModel)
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
  await bookApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadBookCategoryOptions(), loadPublisherOptions()])
  await fetchPage()
})
</script>
