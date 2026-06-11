<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>order_item</p>
        <h2>订单明细</h2>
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
        label="订单明细主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="所属订单ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(tradeOrderOptions, row.orderId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="购买图书ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(bookOptions, row.bookId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="卖家用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.sellerId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="bookTitle"
        label="下单时图书标题快照"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="bookCoverUrl"
        label="下单时图书封面快照"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="unitPrice"
        label="下单时单价"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="quantity"
        label="购买数量"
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
        <el-form-item label="购买图书ID">
          <el-select
            v-model="formModel.bookId"
            filterable
            clearable
            placeholder="请选择购买图书ID"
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
        <el-form-item label="下单时图书标题快照">
          <el-input v-model="formModel.bookTitle" placeholder="请输入下单时图书标题快照" />
        </el-form-item>
        <el-form-item label="下单时图书封面快照">
          <el-input v-model="formModel.bookCoverUrl" placeholder="请输入下单时图书封面快照" />
        </el-form-item>
        <el-form-item label="下单时单价">
          <el-input-number
            v-model="formModel.unitPrice"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="购买数量">
          <el-input-number
            v-model="formModel.quantity"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="明细小计金额">
          <el-input-number
            v-model="formModel.subtotalAmount"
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
import { orderItemApi } from '@/api/modules/order_item'
import { tradeOrderApi } from '@/api/modules/trade_order'
import { bookApi } from '@/api/modules/book'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>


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
  sellerId: undefined,
  bookTitle: '',
  bookCoverUrl: '',
  unitPrice: undefined,
  quantity: undefined,
  subtotalAmount: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑订单明细' : '新增订单明细'))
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
  formModel.sellerId = undefined
  formModel.bookTitle = ''
  formModel.bookCoverUrl = ''
  formModel.unitPrice = undefined
  formModel.quantity = undefined
  formModel.subtotalAmount = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await orderItemApi.page({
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
  formModel.sellerId = row.sellerId ?? undefined
  formModel.bookTitle = row.bookTitle ?? ''
  formModel.bookCoverUrl = row.bookCoverUrl ?? ''
  formModel.unitPrice = row.unitPrice ?? undefined
  formModel.quantity = row.quantity ?? undefined
  formModel.subtotalAmount = row.subtotalAmount ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await orderItemApi.update(editingId.value, formModel)
    } else {
      await orderItemApi.create(formModel)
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
  await orderItemApi.remove(row.id)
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
