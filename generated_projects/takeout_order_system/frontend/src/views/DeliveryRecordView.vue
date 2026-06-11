<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>delivery_record</p>
        <h2>配送记录</h2>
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
        label="配送记录主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="订单ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(orderInfoOptions, row.orderId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="配送员用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.riderUserId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="deliveryStatus"
        label="配送状态"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="pickupCode"
        label="取餐码"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="expectedDeliveryTime"
        label="预计送达时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="assignedTime"
        label="配送员接单或系统分配时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="pickupTime"
        label="骑手取餐时间"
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
        <el-form-item label="配送员用户ID">
          <el-select
            v-model="formModel.riderUserId"
            filterable
            clearable
            placeholder="请选择配送员用户ID"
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
        <el-form-item label="配送状态">
          <el-input-number
            v-model="formModel.deliveryStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="取餐码">
          <el-input v-model="formModel.pickupCode" placeholder="请输入取餐码" />
        </el-form-item>
        <el-form-item label="预计送达时间">
          <el-date-picker
            v-model="formModel.expectedDeliveryTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择预计送达时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="配送员接单或系统分配时间">
          <el-date-picker
            v-model="formModel.assignedTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择配送员接单或系统分配时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="骑手取餐时间">
          <el-date-picker
            v-model="formModel.pickupTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择骑手取餐时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="订单实际送达时间">
          <el-date-picker
            v-model="formModel.deliveredTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择订单实际送达时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="配送距离">
          <el-input-number
            v-model="formModel.deliveryDistance"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="配送备注">
          <el-input
            v-model="formModel.riderRemark"
            type="textarea"
            :rows="3"
            placeholder="请输入配送备注"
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
import { deliveryRecordApi } from '@/api/modules/delivery_record'
import { orderInfoApi } from '@/api/modules/order_info'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>


const orderInfoOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  riderUserId: undefined,
  deliveryStatus: undefined,
  pickupCode: '',
  expectedDeliveryTime: null,
  assignedTime: null,
  pickupTime: null,
  deliveredTime: null,
  deliveryDistance: undefined,
  riderRemark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑配送记录' : '新增配送记录'))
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
  formModel.riderUserId = undefined
  formModel.deliveryStatus = undefined
  formModel.pickupCode = ''
  formModel.expectedDeliveryTime = null
  formModel.assignedTime = null
  formModel.pickupTime = null
  formModel.deliveredTime = null
  formModel.deliveryDistance = undefined
  formModel.riderRemark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await deliveryRecordApi.page({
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
  formModel.riderUserId = row.riderUserId ?? undefined
  formModel.deliveryStatus = row.deliveryStatus ?? undefined
  formModel.pickupCode = row.pickupCode ?? ''
  formModel.expectedDeliveryTime = row.expectedDeliveryTime ?? null
  formModel.assignedTime = row.assignedTime ?? null
  formModel.pickupTime = row.pickupTime ?? null
  formModel.deliveredTime = row.deliveredTime ?? null
  formModel.deliveryDistance = row.deliveryDistance ?? undefined
  formModel.riderRemark = row.riderRemark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await deliveryRecordApi.update(editingId.value, formModel)
    } else {
      await deliveryRecordApi.create(formModel)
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
  await deliveryRecordApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadOrderInfoOptions(), loadSysUserOptions()])
  await fetchPage()
})
</script>
