<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>payment_record</p>
        <h2>支付记录</h2>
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
        label="支付记录主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="订单ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(orderInfoOptions, row.orderId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="paymentNo"
        label="系统支付流水号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="channelTradeNo"
        label="第三方支付平台交易号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="payChannel"
        label="支付渠道"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="payAmount"
        label="支付金额"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="paymentStatus"
        label="支付记录状态"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="payTime"
        label="支付成功时间"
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
        <el-form-item label="订单ID">
          <el-select
            v-model="formModel.orderId"
            filterable
            clearable
            placeholder="请选择订单ID"
            class="form-control"
          >
            <el-option
              v-for="item in orderInfoOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="系统支付流水号">
          <el-input v-model="formModel.paymentNo" placeholder="请输入系统支付流水号" />
        </el-form-item>
        <el-form-item label="第三方支付平台交易号">
          <el-input v-model="formModel.channelTradeNo" placeholder="请输入第三方支付平台交易号" />
        </el-form-item>
        <el-form-item label="支付渠道">
          <el-input-number
            v-model="formModel.payChannel"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="支付金额">
          <el-input-number
            v-model="formModel.payAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="支付记录状态">
          <el-input-number
            v-model="formModel.paymentStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="支付成功时间">
          <el-date-picker
            v-model="formModel.payTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择支付成功时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="已退款金额">
          <el-input-number
            v-model="formModel.refundAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="最近一次退款时间">
          <el-date-picker
            v-model="formModel.refundTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择最近一次退款时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="支付平台回调摘要内容">
          <el-input
            v-model="formModel.notifyContent"
            type="textarea"
            :rows="3"
            placeholder="请输入支付平台回调摘要内容"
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
import { paymentRecordApi } from '@/api/modules/payment_record'
import { orderInfoApi } from '@/api/modules/order_info'

type Row = Record<string, any>


const orderInfoOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  paymentNo: '',
  channelTradeNo: '',
  payChannel: undefined,
  payAmount: undefined,
  paymentStatus: undefined,
  payTime: null,
  refundAmount: undefined,
  refundTime: null,
  notifyContent: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑支付记录' : '新增支付记录'))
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

async function loadOrderInfoOptions() {
  const response = await orderInfoApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  orderInfoOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.orderId = undefined
  formModel.paymentNo = ''
  formModel.channelTradeNo = ''
  formModel.payChannel = undefined
  formModel.payAmount = undefined
  formModel.paymentStatus = undefined
  formModel.payTime = null
  formModel.refundAmount = undefined
  formModel.refundTime = null
  formModel.notifyContent = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await paymentRecordApi.page({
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
  formModel.paymentNo = row.paymentNo ?? ''
  formModel.channelTradeNo = row.channelTradeNo ?? ''
  formModel.payChannel = row.payChannel ?? undefined
  formModel.payAmount = row.payAmount ?? undefined
  formModel.paymentStatus = row.paymentStatus ?? undefined
  formModel.payTime = row.payTime ?? null
  formModel.refundAmount = row.refundAmount ?? undefined
  formModel.refundTime = row.refundTime ?? null
  formModel.notifyContent = row.notifyContent ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await paymentRecordApi.update(editingId.value, formModel)
    } else {
      await paymentRecordApi.create(formModel)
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
  await paymentRecordApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadOrderInfoOptions()])
  await fetchPage()
})
</script>
