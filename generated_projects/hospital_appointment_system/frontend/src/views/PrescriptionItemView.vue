<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>prescription_item</p>
        <h2>处方明细</h2>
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
        label="处方明细主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="处方主表ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(prescriptionOptions, row.prescriptionId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="药品ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(medicineOptions, row.medicineId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="medicineName"
        label="开方时药品名称快照"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="specification"
        label="开方时药品规格快照"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="dosage"
        label="单次用量"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="frequency"
        label="用药频次"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="usageMethod"
        label="用药方式"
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
        <el-form-item label="处方主表ID">
          <el-select
            v-model="formModel.prescriptionId"
            filterable
            clearable
            placeholder="请选择处方主表ID"
            class="form-control"
          >
            <el-option
              v-for="item in prescriptionOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="药品ID">
          <el-select
            v-model="formModel.medicineId"
            filterable
            clearable
            placeholder="请选择药品ID"
            class="form-control"
          >
            <el-option
              v-for="item in medicineOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="开方时药品名称快照">
          <el-input v-model="formModel.medicineName" placeholder="请输入开方时药品名称快照" />
        </el-form-item>
        <el-form-item label="开方时药品规格快照">
          <el-input v-model="formModel.specification" placeholder="请输入开方时药品规格快照" />
        </el-form-item>
        <el-form-item label="单次用量">
          <el-input v-model="formModel.dosage" placeholder="请输入单次用量" />
        </el-form-item>
        <el-form-item label="用药频次">
          <el-input v-model="formModel.frequency" placeholder="请输入用药频次" />
        </el-form-item>
        <el-form-item label="用药方式">
          <el-input v-model="formModel.usageMethod" placeholder="请输入用药方式" />
        </el-form-item>
        <el-form-item label="用药天数">
          <el-input-number
            v-model="formModel.days"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="开药数量">
          <el-input-number
            v-model="formModel.quantity"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="开方时药品单价">
          <el-input-number
            v-model="formModel.unitPrice"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="该药品明细金额">
          <el-input-number
            v-model="formModel.amount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="单项药品备注">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入单项药品备注"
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
import { prescriptionItemApi } from '@/api/modules/prescription_item'
import { prescriptionApi } from '@/api/modules/prescription'
import { medicineApi } from '@/api/modules/medicine'

type Row = Record<string, any>


const prescriptionOptions = ref<Array<{ id: number | string; label: string }>>([])
const medicineOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  prescriptionId: undefined,
  medicineId: undefined,
  medicineName: '',
  specification: '',
  dosage: '',
  frequency: '',
  usageMethod: '',
  days: undefined,
  quantity: undefined,
  unitPrice: undefined,
  amount: undefined,
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑处方明细' : '新增处方明细'))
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

async function loadPrescriptionOptions() {
  const response = await prescriptionApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  prescriptionOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadMedicineOptions() {
  const response = await medicineApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  medicineOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.prescriptionId = undefined
  formModel.medicineId = undefined
  formModel.medicineName = ''
  formModel.specification = ''
  formModel.dosage = ''
  formModel.frequency = ''
  formModel.usageMethod = ''
  formModel.days = undefined
  formModel.quantity = undefined
  formModel.unitPrice = undefined
  formModel.amount = undefined
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await prescriptionItemApi.page({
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
  formModel.prescriptionId = row.prescriptionId ?? undefined
  formModel.medicineId = row.medicineId ?? undefined
  formModel.medicineName = row.medicineName ?? ''
  formModel.specification = row.specification ?? ''
  formModel.dosage = row.dosage ?? ''
  formModel.frequency = row.frequency ?? ''
  formModel.usageMethod = row.usageMethod ?? ''
  formModel.days = row.days ?? undefined
  formModel.quantity = row.quantity ?? undefined
  formModel.unitPrice = row.unitPrice ?? undefined
  formModel.amount = row.amount ?? undefined
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await prescriptionItemApi.update(editingId.value, formModel)
    } else {
      await prescriptionItemApi.create(formModel)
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
  await prescriptionItemApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadPrescriptionOptions(), loadMedicineOptions()])
  await fetchPage()
})
</script>
