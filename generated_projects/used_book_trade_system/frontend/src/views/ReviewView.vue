<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>review</p>
        <h2>交易评价</h2>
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
        label="评价主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="所属订单ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(tradeOrderOptions, row.orderId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="被评价图书ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(bookOptions, row.bookId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="评价人用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.buyerId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="被评价卖家用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.sellerId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="score"
        label="评分"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="content"
        label="评价内容"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="replyContent"
        label="卖家回复内容"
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
        <el-form-item label="所属订单ID">
          <el-select
            v-model="formModel.orderId"
            filterable
            clearable
            placeholder="请选择所属订单ID"
            class="form-control"
          >
            <el-option
              v-for="item in tradeOrderOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="被评价图书ID">
          <el-select
            v-model="formModel.bookId"
            filterable
            clearable
            placeholder="请选择被评价图书ID"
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
        <el-form-item label="评价人用户ID">
          <el-select
            v-model="formModel.buyerId"
            filterable
            clearable
            placeholder="请选择评价人用户ID"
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
        <el-form-item label="被评价卖家用户ID">
          <el-select
            v-model="formModel.sellerId"
            filterable
            clearable
            placeholder="请选择被评价卖家用户ID"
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
        <el-form-item label="评分">
          <el-input-number
            v-model="formModel.score"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="评价内容">
          <el-input
            v-model="formModel.content"
            type="textarea"
            :rows="3"
            placeholder="请输入评价内容"
          />
        </el-form-item>
        <el-form-item label="卖家回复内容">
          <el-input
            v-model="formModel.replyContent"
            type="textarea"
            :rows="3"
            placeholder="请输入卖家回复内容"
          />
        </el-form-item>
        <el-form-item label="卖家回复时间">
          <el-date-picker
            v-model="formModel.replyTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择卖家回复时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="评价状态">
          <el-select v-model="formModel.status" placeholder="请选择评价状态" class="form-control">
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
import { reviewApi } from '@/api/modules/review'
import { tradeOrderApi } from '@/api/modules/trade_order'
import { bookApi } from '@/api/modules/book'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const tradeOrderOptions = ref<Array<{ id: number | string; label: string }>>([])
const bookOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  orderId: undefined,
  bookId: undefined,
  buyerId: undefined,
  sellerId: undefined,
  score: undefined,
  content: '',
  replyContent: '',
  replyTime: null,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑交易评价' : '新增交易评价'))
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

async function loadTradeOrderOptions() {
  const response = await tradeOrderApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  tradeOrderOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadBookOptions() {
  const response = await bookApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  bookOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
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
  formModel.orderId = undefined
  formModel.bookId = undefined
  formModel.buyerId = undefined
  formModel.sellerId = undefined
  formModel.score = undefined
  formModel.content = ''
  formModel.replyContent = ''
  formModel.replyTime = null
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await reviewApi.page({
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
  formModel.orderId = row.orderId ?? undefined
  formModel.bookId = row.bookId ?? undefined
  formModel.buyerId = row.buyerId ?? undefined
  formModel.sellerId = row.sellerId ?? undefined
  formModel.score = row.score ?? undefined
  formModel.content = row.content ?? ''
  formModel.replyContent = row.replyContent ?? ''
  formModel.replyTime = row.replyTime ?? null
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await reviewApi.update(editingId.value, formModel)
    } else {
      await reviewApi.create(formModel)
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
  await reviewApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadTradeOrderOptions(), loadBookOptions(), loadSysUserOptions()])
  await fetchPage()
})
</script>
