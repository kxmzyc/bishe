<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>medicine</p>
        <h2>药品字典</h2>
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
        label="药品主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="medicineCode"
        label="药品编码"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="medicineName"
        label="药品名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="specification"
        label="药品规格"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="dosageForm"
        label="剂型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="manufacturer"
        label="生产厂家"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="unit"
        label="最小销售单位"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="unitPrice"
        label="药品单价"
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
        <el-form-item label="药品编码">
          <el-input v-model="formModel.medicineCode" placeholder="请输入药品编码" />
        </el-form-item>
        <el-form-item label="药品名称">
          <el-input v-model="formModel.medicineName" placeholder="请输入药品名称" />
        </el-form-item>
        <el-form-item label="药品规格">
          <el-input v-model="formModel.specification" placeholder="请输入药品规格" />
        </el-form-item>
        <el-form-item label="剂型">
          <el-input v-model="formModel.dosageForm" placeholder="请输入剂型" />
        </el-form-item>
        <el-form-item label="生产厂家">
          <el-input v-model="formModel.manufacturer" placeholder="请输入生产厂家" />
        </el-form-item>
        <el-form-item label="最小销售单位">
          <el-input v-model="formModel.unit" placeholder="请输入最小销售单位" />
        </el-form-item>
        <el-form-item label="药品单价">
          <el-input-number
            v-model="formModel.unitPrice"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="当前库存数量">
          <el-input-number
            v-model="formModel.stockQuantity"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="药品状态">
          <el-select v-model="formModel.status" placeholder="请选择药品状态" class="form-control">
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
import { medicineApi } from '@/api/modules/medicine'


type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}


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
  medicineCode: '',
  medicineName: '',
  specification: '',
  dosageForm: '',
  manufacturer: '',
  unit: '',
  unitPrice: undefined,
  stockQuantity: undefined,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑药品字典' : '新增药品字典'))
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



function resetForm() {
  editingId.value = undefined
  formModel.medicineCode = ''
  formModel.medicineName = ''
  formModel.specification = ''
  formModel.dosageForm = ''
  formModel.manufacturer = ''
  formModel.unit = ''
  formModel.unitPrice = undefined
  formModel.stockQuantity = undefined
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await medicineApi.page({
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
  formModel.medicineCode = row.medicineCode ?? ''
  formModel.medicineName = row.medicineName ?? ''
  formModel.specification = row.specification ?? ''
  formModel.dosageForm = row.dosageForm ?? ''
  formModel.manufacturer = row.manufacturer ?? ''
  formModel.unit = row.unit ?? ''
  formModel.unitPrice = row.unitPrice ?? undefined
  formModel.stockQuantity = row.stockQuantity ?? undefined
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await medicineApi.update(editingId.value, formModel)
    } else {
      await medicineApi.create(formModel)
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
  await medicineApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {

  await fetchPage()
})
</script>
