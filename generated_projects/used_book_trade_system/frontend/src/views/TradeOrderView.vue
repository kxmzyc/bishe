<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>trade_order</p>
        <h2>交易订单</h2>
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
        label="订单主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="orderNo"
        label="订单编号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="买家用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.buyerId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="卖家用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.sellerId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="收货地址ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(userAddressOptions, row.addressId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="totalAmount"
        label="订单商品总金额"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="freightAmount"
        label="运费金额"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="payAmount"
        label="应付金额"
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
        <el-form-item label="订单编号">
          <el-input v-model="formModel.orderNo" placeholder="请输入订单编号" />
        </el-form-item>
        <el-form-item label="买家用户ID">
          <el-select
            v-model="formModel.buyerId"
            filterable
            clearable
            placeholder="请选择买家用户ID"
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
        <el-form-item label="收货地址ID">
          <el-select
            v-model="formModel.addressId"
            filterable
            clearable
            placeholder="请选择收货地址ID"
            class="form-control"
          >
            <el-option
              v-for="item in userAddressOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="订单商品总金额">
          <el-input-number
            v-model="formModel.totalAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="运费金额">
          <el-input-number
            v-model="formModel.freightAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="应付金额">
          <el-input-number
            v-model="formModel.payAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="交易方式">
          <el-input-number
            v-model="formModel.tradeType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="支付状态">
          <el-input-number
            v-model="formModel.payStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="订单状态">
          <el-input-number
            v-model="formModel.orderStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="买家下单备注">
          <el-input
            v-model="formModel.buyerRemark"
            type="textarea"
            :rows="3"
            placeholder="请输入买家下单备注"
          />
        </el-form-item>
        <el-form-item label="订单取消原因">
          <el-input v-model="formModel.cancelReason" placeholder="请输入订单取消原因" />
        </el-form-item>
        <el-form-item label="支付完成时间">
          <el-date-picker
            v-model="formModel.payTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择支付完成时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="卖家发货时间">
          <el-date-picker
            v-model="formModel.shipTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择卖家发货时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="订单完成时间">
          <el-date-picker
            v-model="formModel.finishTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择订单完成时间"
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
import { tradeOrderApi } from '@/api/modules/trade_order'
import { sysUserApi } from '@/api/modules/sys_user'
import { userAddressApi } from '@/api/modules/user_address'

type Row = Record<string, any>


const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])
const userAddressOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  orderNo: '',
  buyerId: undefined,
  sellerId: undefined,
  addressId: undefined,
  totalAmount: undefined,
  freightAmount: undefined,
  payAmount: undefined,
  tradeType: undefined,
  payStatus: undefined,
  orderStatus: undefined,
  buyerRemark: '',
  cancelReason: '',
  payTime: null,
  shipTime: null,
  finishTime: null,
})

const dialogTitle = computed(() => (editingId.value ? '编辑交易订单' : '新增交易订单'))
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

async function loadUserAddressOptions() {
  const response = await userAddressApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  userAddressOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.orderNo = ''
  formModel.buyerId = undefined
  formModel.sellerId = undefined
  formModel.addressId = undefined
  formModel.totalAmount = undefined
  formModel.freightAmount = undefined
  formModel.payAmount = undefined
  formModel.tradeType = undefined
  formModel.payStatus = undefined
  formModel.orderStatus = undefined
  formModel.buyerRemark = ''
  formModel.cancelReason = ''
  formModel.payTime = null
  formModel.shipTime = null
  formModel.finishTime = null
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await tradeOrderApi.page({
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
  formModel.orderNo = row.orderNo ?? ''
  formModel.buyerId = row.buyerId ?? undefined
  formModel.sellerId = row.sellerId ?? undefined
  formModel.addressId = row.addressId ?? undefined
  formModel.totalAmount = row.totalAmount ?? undefined
  formModel.freightAmount = row.freightAmount ?? undefined
  formModel.payAmount = row.payAmount ?? undefined
  formModel.tradeType = row.tradeType ?? undefined
  formModel.payStatus = row.payStatus ?? undefined
  formModel.orderStatus = row.orderStatus ?? undefined
  formModel.buyerRemark = row.buyerRemark ?? ''
  formModel.cancelReason = row.cancelReason ?? ''
  formModel.payTime = row.payTime ?? null
  formModel.shipTime = row.shipTime ?? null
  formModel.finishTime = row.finishTime ?? null
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await tradeOrderApi.update(editingId.value, formModel)
    } else {
      await tradeOrderApi.create(formModel)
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
  await tradeOrderApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadSysUserOptions(), loadUserAddressOptions()])
  await fetchPage()
})
</script>
