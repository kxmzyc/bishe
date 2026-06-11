<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>fine_record</p>
        <h2>罚款记录</h2>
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
        label="罚款记录主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="借阅记录ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(borrowRecordOptions, row.borrowId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.userId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="fineType"
        label="罚款类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="amount"
        label="罚款金额"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="paidAmount"
        label="已支付金额"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="缴费状态" min-width="140">
        <template #default="{ row }">
          <el-tag :type="statusOptions[row.status]?.type || 'info'" effect="plain">
            {{ statusOptions[row.status]?.label ?? row.status ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        prop="generateTime"
        label="生成时间"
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
        <el-form-item label="借阅记录ID">
          <el-select
            v-model="formModel.borrowId"
            filterable
            clearable
            placeholder="请选择借阅记录ID"
            class="form-control"
          >
            <el-option
              v-for="item in borrowRecordOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="用户ID">
          <el-select
            v-model="formModel.userId"
            filterable
            clearable
            placeholder="请选择用户ID"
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
        <el-form-item label="罚款类型">
          <el-input-number
            v-model="formModel.fineType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="罚款金额">
          <el-input-number
            v-model="formModel.amount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="已支付金额">
          <el-input-number
            v-model="formModel.paidAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="缴费状态">
          <el-select v-model="formModel.status" placeholder="请选择缴费状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="生成时间">
          <el-date-picker
            v-model="formModel.generateTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择生成时间"
            class="form-control"
          />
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
        <el-form-item label="罚款备注">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入罚款备注"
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
import { fineRecordApi } from '@/api/modules/fine_record'
import { borrowRecordApi } from '@/api/modules/borrow_record'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const borrowRecordOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  borrowId: undefined,
  userId: undefined,
  fineType: undefined,
  amount: undefined,
  paidAmount: undefined,
  status: '',
  generateTime: null,
  payTime: null,
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑罚款记录' : '新增罚款记录'))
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

async function loadBorrowRecordOptions() {
  const response = await borrowRecordApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  borrowRecordOptions.value = (page.records ?? []).map((item: Row) => ({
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
  formModel.borrowId = undefined
  formModel.userId = undefined
  formModel.fineType = undefined
  formModel.amount = undefined
  formModel.paidAmount = undefined
  formModel.status = ''
  formModel.generateTime = null
  formModel.payTime = null
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await fineRecordApi.page({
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
  formModel.borrowId = row.borrowId ?? undefined
  formModel.userId = row.userId ?? undefined
  formModel.fineType = row.fineType ?? undefined
  formModel.amount = row.amount ?? undefined
  formModel.paidAmount = row.paidAmount ?? undefined
  formModel.status = row.status ?? ''
  formModel.generateTime = row.generateTime ?? null
  formModel.payTime = row.payTime ?? null
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await fineRecordApi.update(editingId.value, formModel)
    } else {
      await fineRecordApi.create(formModel)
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
  await fineRecordApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadBorrowRecordOptions(), loadSysUserOptions()])
  await fetchPage()
})
</script>
