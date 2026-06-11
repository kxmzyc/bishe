<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>medical_record</p>
        <h2>电子病历</h2>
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
        label="病历主键ID"
        min-width="150"
        show-overflow-tooltip
      />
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
      <el-table-column label="接诊医生ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(doctorOptions, row.doctorId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="接诊科室ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(departmentOptions, row.departmentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="chiefComplaint"
        label="主诉"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="presentIllness"
        label="现病史"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="pastHistory"
        label="既往史"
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
        <el-form-item label="接诊医生ID">
          <el-select
            v-model="formModel.doctorId"
            filterable
            clearable
            placeholder="请选择接诊医生ID"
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
        <el-form-item label="接诊科室ID">
          <el-select
            v-model="formModel.departmentId"
            filterable
            clearable
            placeholder="请选择接诊科室ID"
            class="form-control"
          >
            <el-option
              v-for="item in departmentOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="主诉">
          <el-input v-model="formModel.chiefComplaint" placeholder="请输入主诉" />
        </el-form-item>
        <el-form-item label="现病史">
          <el-input v-model="formModel.presentIllness" placeholder="请输入现病史" />
        </el-form-item>
        <el-form-item label="既往史">
          <el-input v-model="formModel.pastHistory" placeholder="请输入既往史" />
        </el-form-item>
        <el-form-item label="体格检查结果">
          <el-input v-model="formModel.physicalExam" placeholder="请输入体格检查结果" />
        </el-form-item>
        <el-form-item label="诊断结果">
          <el-input v-model="formModel.diagnosis" placeholder="请输入诊断结果" />
        </el-form-item>
        <el-form-item label="处理意见和医嘱">
          <el-input v-model="formModel.treatmentAdvice" placeholder="请输入处理意见和医嘱" />
        </el-form-item>
        <el-form-item label="实际就诊时间">
          <el-date-picker
            v-model="formModel.visitTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择实际就诊时间"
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
import { medicalRecordApi } from '@/api/modules/medical_record'
import { appointmentApi } from '@/api/modules/appointment'
import { patientApi } from '@/api/modules/patient'
import { doctorApi } from '@/api/modules/doctor'
import { departmentApi } from '@/api/modules/department'

type Row = Record<string, any>


const appointmentOptions = ref<Array<{ id: number | string; label: string }>>([])
const patientOptions = ref<Array<{ id: number | string; label: string }>>([])
const doctorOptions = ref<Array<{ id: number | string; label: string }>>([])
const departmentOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  appointmentId: undefined,
  patientId: undefined,
  doctorId: undefined,
  departmentId: undefined,
  chiefComplaint: '',
  presentIllness: '',
  pastHistory: '',
  physicalExam: '',
  diagnosis: '',
  treatmentAdvice: '',
  visitTime: null,
})

const dialogTitle = computed(() => (editingId.value ? '编辑电子病历' : '新增电子病历'))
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

async function loadDepartmentOptions() {
  const response = await departmentApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  departmentOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.appointmentId = undefined
  formModel.patientId = undefined
  formModel.doctorId = undefined
  formModel.departmentId = undefined
  formModel.chiefComplaint = ''
  formModel.presentIllness = ''
  formModel.pastHistory = ''
  formModel.physicalExam = ''
  formModel.diagnosis = ''
  formModel.treatmentAdvice = ''
  formModel.visitTime = null
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await medicalRecordApi.page({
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
  formModel.appointmentId = row.appointmentId ?? undefined
  formModel.patientId = row.patientId ?? undefined
  formModel.doctorId = row.doctorId ?? undefined
  formModel.departmentId = row.departmentId ?? undefined
  formModel.chiefComplaint = row.chiefComplaint ?? ''
  formModel.presentIllness = row.presentIllness ?? ''
  formModel.pastHistory = row.pastHistory ?? ''
  formModel.physicalExam = row.physicalExam ?? ''
  formModel.diagnosis = row.diagnosis ?? ''
  formModel.treatmentAdvice = row.treatmentAdvice ?? ''
  formModel.visitTime = row.visitTime ?? null
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await medicalRecordApi.update(editingId.value, formModel)
    } else {
      await medicalRecordApi.create(formModel)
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
  await medicalRecordApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadAppointmentOptions(), loadPatientOptions(), loadDoctorOptions(), loadDepartmentOptions()])
  await fetchPage()
})
</script>
