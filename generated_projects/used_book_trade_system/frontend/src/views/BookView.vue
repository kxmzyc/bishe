<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>book</p>
        <h2>二手书商品</h2>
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
      <el-table-column label="卖家用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.sellerId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="图书分类ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(bookCategoryOptions, row.categoryId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="title"
        label="图书标题"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="author"
        label="图书作者"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="publisher"
        label="出版社名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="isbn"
        label="ISBN书号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="originalPrice"
        label="图书原价"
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
        <el-form-item label="卖家用户ID">
          <el-select
            v-model="formModel.sellerId"
            filterable
            clearable
            placeholder="请选择卖家用户ID"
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
        <el-form-item label="图书分类ID">
          <el-select
            v-model="formModel.categoryId"
            filterable
            clearable
            placeholder="请选择图书分类ID"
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
        <el-form-item label="图书标题">
          <el-input v-model="formModel.title" placeholder="请输入图书标题" />
        </el-form-item>
        <el-form-item label="图书作者">
          <el-input v-model="formModel.author" placeholder="请输入图书作者" />
        </el-form-item>
        <el-form-item label="出版社名称">
          <el-input v-model="formModel.publisher" placeholder="请输入出版社名称" />
        </el-form-item>
        <el-form-item label="ISBN书号">
          <el-input v-model="formModel.isbn" placeholder="请输入ISBN书号" />
        </el-form-item>
        <el-form-item label="图书原价">
          <el-input-number
            v-model="formModel.originalPrice"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="二手出售价格">
          <el-input-number
            v-model="formModel.salePrice"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="可售库存数量">
          <el-input-number
            v-model="formModel.stock"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="成色等级">
          <el-input-number
            v-model="formModel.conditionLevel"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="图书详情描述">
          <el-input
            v-model="formModel.description"
            type="textarea"
            :rows="3"
            placeholder="请输入图书详情描述"
          />
        </el-form-item>
        <el-form-item label="所在校区或交易地点">
          <el-input v-model="formModel.campus" placeholder="请输入所在校区或交易地点" />
        </el-form-item>
        <el-form-item label="浏览次数">
          <el-input-number
            v-model="formModel.viewCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="图书状态">
          <el-select v-model="formModel.status" placeholder="请选择图书状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="审核备注">
          <el-input
            v-model="formModel.auditRemark"
            type="textarea"
            :rows="3"
            placeholder="请输入审核备注"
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
import { bookApi } from '@/api/modules/book'
import { sysUserApi } from '@/api/modules/sys_user'
import { bookCategoryApi } from '@/api/modules/book_category'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])
const bookCategoryOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  sellerId: undefined,
  categoryId: undefined,
  title: '',
  author: '',
  publisher: '',
  isbn: '',
  originalPrice: undefined,
  salePrice: undefined,
  stock: undefined,
  conditionLevel: undefined,
  description: '',
  campus: '',
  viewCount: undefined,
  status: '',
  auditRemark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑二手书商品' : '新增二手书商品'))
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

async function loadSysUserOptions() {
  const response = await sysUserApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  sysUserOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.realName ? `${item.realName}` : `用户#${item.id}`,
  }))
}

async function loadBookCategoryOptions() {
  const response = await bookCategoryApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  bookCategoryOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.sellerId = undefined
  formModel.categoryId = undefined
  formModel.title = ''
  formModel.author = ''
  formModel.publisher = ''
  formModel.isbn = ''
  formModel.originalPrice = undefined
  formModel.salePrice = undefined
  formModel.stock = undefined
  formModel.conditionLevel = undefined
  formModel.description = ''
  formModel.campus = ''
  formModel.viewCount = undefined
  formModel.status = ''
  formModel.auditRemark = ''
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
  formModel.sellerId = row.sellerId ?? undefined
  formModel.categoryId = row.categoryId ?? undefined
  formModel.title = row.title ?? ''
  formModel.author = row.author ?? ''
  formModel.publisher = row.publisher ?? ''
  formModel.isbn = row.isbn ?? ''
  formModel.originalPrice = row.originalPrice ?? undefined
  formModel.salePrice = row.salePrice ?? undefined
  formModel.stock = row.stock ?? undefined
  formModel.conditionLevel = row.conditionLevel ?? undefined
  formModel.description = row.description ?? ''
  formModel.campus = row.campus ?? ''
  formModel.viewCount = row.viewCount ?? undefined
  formModel.status = row.status ?? ''
  formModel.auditRemark = row.auditRemark ?? ''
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
  await Promise.all([loadSysUserOptions(), loadBookCategoryOptions()])
  await fetchPage()
})
</script>
