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
      <el-table-column label="所属订单ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(tradeOrderOptions, row.orderId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="orderNo"
        label="订单编号快照"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="payNo"
        label="支付流水号"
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
        label="实际支付金额"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="payStatus"
        label="支付流水状态"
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
        <el-form-item label="订单编号快照">
          <el-input v-model="formModel.orderNo" placeholder="请输入订单编号快照" />
        </el-form-item>
        <el-form-item label="支付流水号">
          <el-input v-model="formModel.payNo" placeholder="请输入支付流水号" />
        </el-form-item>
        <el-form-item label="支付渠道">
          <el-input-number
            v-model="formModel.payChannel"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="实际支付金额">
          <el-input-number
            v-model="formModel.payAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="支付流水状态">
          <el-input-number
            v-model="formModel.payStatus"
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
        <el-form-item label="退款完成时间">
          <el-date-picker
            v-model="formModel.refundTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择退款完成时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="支付备注">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入支付备注"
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
import { tradeOrderApi } from '@/api/modules/trade_order'

type Row = Record<string, any>


const tradeOrderOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  orderNo: '',
  payNo: '',
  payChannel: undefined,
  payAmount: undefined,
  payStatus: undefined,
  payTime: null,
  refundTime: null,
  remark: '',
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

async function loadTradeOrderOptions() {
  const response = await tradeOrderApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  tradeOrderOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.orderId = undefined
  formModel.orderNo = ''
  formModel.payNo = ''
  formModel.payChannel = undefined
  formModel.payAmount = undefined
  formModel.payStatus = undefined
  formModel.payTime = null
  formModel.refundTime = null
  formModel.remark = ''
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
  formModel.orderNo = row.orderNo ?? ''
  formModel.payNo = row.payNo ?? ''
  formModel.payChannel = row.payChannel ?? undefined
  formModel.payAmount = row.payAmount ?? undefined
  formModel.payStatus = row.payStatus ?? undefined
  formModel.payTime = row.payTime ?? null
  formModel.refundTime = row.refundTime ?? null
  formModel.remark = row.remark ?? ''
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
  await Promise.all([loadTradeOrderOptions()])
  await fetchPage()
})
</script>
