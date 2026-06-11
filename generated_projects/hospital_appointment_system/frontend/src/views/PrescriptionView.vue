<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>prescription</p>
        <h2>处方主</h2>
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
        label="处方主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="prescriptionNo"
        label="处方单号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="关联电子病历ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(medicalRecordOptions, row.medicalRecordId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="关联预约挂号ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(appointmentOptions, row.appointmentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="患者ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(patientOptions, row.patientId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="开方医生ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(doctorOptions, row.doctorId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="totalAmount"
        label="处方药品总金额"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="prescriptionStatus"
        label="处方状态"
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
        <el-form-item label="处方单号">
          <el-input v-model="formModel.prescriptionNo" placeholder="请输入处方单号" />
        </el-form-item>
        <el-form-item label="关联电子病历ID">
          <el-select
            v-model="formModel.medicalRecordId"
            filterable
            clearable
            placeholder="请选择关联电子病历ID"
            class="form-control"
          >
            <el-option
              v-for="item in medicalRecordOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="关联预约挂号ID">
          <el-select
            v-model="formModel.appointmentId"
            filterable
            clearable
            placeholder="请选择关联预约挂号ID"
            class="form-control"
          >
            <el-option
              v-for="item in appointmentOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="患者ID">
          <el-select
            v-model="formModel.patientId"
            filterable
            clearable
            placeholder="请选择患者ID"
            class="form-control"
          >
            <el-option
              v-for="item in patientOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="开方医生ID">
          <el-select
            v-model="formModel.doctorId"
            filterable
            clearable
            placeholder="请选择开方医生ID"
            class="form-control"
          >
            <el-option
              v-for="item in doctorOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="处方药品总金额">
          <el-input-number
            v-model="formModel.totalAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="处方状态">
          <el-input-number
            v-model="formModel.prescriptionStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="处方备注">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入处方备注"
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
import { prescriptionApi } from '@/api/modules/prescription'
import { medicalRecordApi } from '@/api/modules/medical_record'
import { appointmentApi } from '@/api/modules/appointment'
import { patientApi } from '@/api/modules/patient'
import { doctorApi } from '@/api/modules/doctor'

type Row = Record<string, any>


const medicalRecordOptions = ref<Array<{ id: number | string; label: string }>>([])
const appointmentOptions = ref<Array<{ id: number | string; label: string }>>([])
const patientOptions = ref<Array<{ id: number | string; label: string }>>([])
const doctorOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  prescriptionNo: '',
  medicalRecordId: undefined,
  appointmentId: undefined,
  patientId: undefined,
  doctorId: undefined,
  totalAmount: undefined,
  prescriptionStatus: undefined,
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑处方主' : '新增处方主'))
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

async function loadMedicalRecordOptions() {
  const response = await medicalRecordApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  medicalRecordOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadAppointmentOptions() {
  const response = await appointmentApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  appointmentOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadPatientOptions() {
  const response = await patientApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  patientOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadDoctorOptions() {
  const response = await doctorApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  doctorOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.prescriptionNo = ''
  formModel.medicalRecordId = undefined
  formModel.appointmentId = undefined
  formModel.patientId = undefined
  formModel.doctorId = undefined
  formModel.totalAmount = undefined
  formModel.prescriptionStatus = undefined
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await prescriptionApi.page({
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
  formModel.prescriptionNo = row.prescriptionNo ?? ''
  formModel.medicalRecordId = row.medicalRecordId ?? undefined
  formModel.appointmentId = row.appointmentId ?? undefined
  formModel.patientId = row.patientId ?? undefined
  formModel.doctorId = row.doctorId ?? undefined
  formModel.totalAmount = row.totalAmount ?? undefined
  formModel.prescriptionStatus = row.prescriptionStatus ?? undefined
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await prescriptionApi.update(editingId.value, formModel)
    } else {
      await prescriptionApi.create(formModel)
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
  await prescriptionApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadMedicalRecordOptions(), loadAppointmentOptions(), loadPatientOptions(), loadDoctorOptions()])
  await fetchPage()
})
</script>
