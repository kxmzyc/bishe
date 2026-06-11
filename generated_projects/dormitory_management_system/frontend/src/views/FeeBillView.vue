<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>fee_bill</p>
        <h2>费用账单</h2>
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
        label="主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="billNo"
        label="账单编号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="缴费学生ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(studentOptions, row.studentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="关联房间ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(dormRoomOptions, row.roomId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="feeType"
        label="费用类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="billPeriod"
        label="账单周期"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="amount"
        label="应缴金额"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="paidAmount"
        label="已缴金额"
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
        <el-form-item label="账单编号">
          <el-input v-model="formModel.billNo" placeholder="请输入账单编号" />
        </el-form-item>
        <el-form-item label="缴费学生ID">
          <el-select
            v-model="formModel.studentId"
            filterable
            clearable
            placeholder="请选择缴费学生ID"
            class="form-control"
          >
            <el-option
              v-for="item in studentOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="关联房间ID">
          <el-select
            v-model="formModel.roomId"
            filterable
            clearable
            placeholder="请选择关联房间ID"
            class="form-control"
          >
            <el-option
              v-for="item in dormRoomOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="费用类型">
          <el-input-number
            v-model="formModel.feeType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="账单周期">
          <el-input v-model="formModel.billPeriod" placeholder="请输入账单周期" />
        </el-form-item>
        <el-form-item label="应缴金额">
          <el-input-number
            v-model="formModel.amount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="已缴金额">
          <el-input-number
            v-model="formModel.paidAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="缴费截止日期">
          <el-date-picker
            v-model="formModel.dueDate"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择缴费截止日期"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="缴费完成时间">
          <el-date-picker
            v-model="formModel.payTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择缴费完成时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="支付方式">
          <el-input-number
            v-model="formModel.payMethod"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="账单状态">
          <el-select v-model="formModel.status" placeholder="请选择账单状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="账单备注">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入账单备注"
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
import { feeBillApi } from '@/api/modules/fee_bill'
import { studentApi } from '@/api/modules/student'
import { dormRoomApi } from '@/api/modules/dorm_room'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const studentOptions = ref<Array<{ id: number | string; label: string }>>([])
const dormRoomOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  billNo: '',
  studentId: undefined,
  roomId: undefined,
  feeType: undefined,
  billPeriod: '',
  amount: undefined,
  paidAmount: undefined,
  dueDate: null,
  payTime: null,
  payMethod: undefined,
  status: '',
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑费用账单' : '新增费用账单'))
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

async function loadStudentOptions() {
  const response = await studentApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  studentOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadDormRoomOptions() {
  const response = await dormRoomApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  dormRoomOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.billNo = ''
  formModel.studentId = undefined
  formModel.roomId = undefined
  formModel.feeType = undefined
  formModel.billPeriod = ''
  formModel.amount = undefined
  formModel.paidAmount = undefined
  formModel.dueDate = null
  formModel.payTime = null
  formModel.payMethod = undefined
  formModel.status = ''
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await feeBillApi.page({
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
  formModel.billNo = row.billNo ?? ''
  formModel.studentId = row.studentId ?? undefined
  formModel.roomId = row.roomId ?? undefined
  formModel.feeType = row.feeType ?? undefined
  formModel.billPeriod = row.billPeriod ?? ''
  formModel.amount = row.amount ?? undefined
  formModel.paidAmount = row.paidAmount ?? undefined
  formModel.dueDate = row.dueDate ?? null
  formModel.payTime = row.payTime ?? null
  formModel.payMethod = row.payMethod ?? undefined
  formModel.status = row.status ?? ''
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await feeBillApi.update(editingId.value, formModel)
    } else {
      await feeBillApi.create(formModel)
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
  await feeBillApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadStudentOptions(), loadDormRoomOptions()])
  await fetchPage()
})
</script>
