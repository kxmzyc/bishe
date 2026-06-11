<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>appointment</p>
        <h2>预约挂号</h2>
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
        label="预约挂号主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="appointmentNo"
        label="预约单号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="患者ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(patientOptions, row.patientId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="医生ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(doctorOptions, row.doctorId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="科室ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(departmentOptions, row.departmentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="医生排班ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(doctorScheduleOptions, row.scheduleId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="号源时段ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(scheduleSlotOptions, row.slotId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="visitDate"
        label="就诊日期"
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
        <el-form-item label="预约单号">
          <el-input v-model="formModel.appointmentNo" placeholder="请输入预约单号" />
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
        <el-form-item label="医生ID">
          <el-select
            v-model="formModel.doctorId"
            filterable
            clearable
            placeholder="请选择医生ID"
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
        <el-form-item label="科室ID">
          <el-select
            v-model="formModel.departmentId"
            filterable
            clearable
            placeholder="请选择科室ID"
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
        <el-form-item label="医生排班ID">
          <el-select
            v-model="formModel.scheduleId"
            filterable
            clearable
            placeholder="请选择医生排班ID"
            class="form-control"
          >
            <el-option
              v-for="item in doctorScheduleOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="号源时段ID">
          <el-select
            v-model="formModel.slotId"
            filterable
            clearable
            placeholder="请选择号源时段ID"
            class="form-control"
          >
            <el-option
              v-for="item in scheduleSlotOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="就诊日期">
          <el-date-picker
            v-model="formModel.visitDate"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择就诊日期"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="预计就诊开始时间">
          <el-date-picker
            v-model="formModel.visitStartTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择预计就诊开始时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="预计就诊结束时间">
          <el-date-picker
            v-model="formModel.visitEndTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择预计就诊结束时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="就诊排队号">
          <el-input-number
            v-model="formModel.queueNo"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="挂号费用金额">
          <el-input-number
            v-model="formModel.feeAmount"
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
        <el-form-item label="预约状态">
          <el-input-number
            v-model="formModel.appointmentStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="取消原因">
          <el-input v-model="formModel.cancelReason" placeholder="请输入取消原因" />
        </el-form-item>
        <el-form-item label="取消时间">
          <el-date-picker
            v-model="formModel.cancelTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择取消时间"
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
import { appointmentApi } from '@/api/modules/appointment'
import { patientApi } from '@/api/modules/patient'
import { doctorApi } from '@/api/modules/doctor'
import { departmentApi } from '@/api/modules/department'
import { doctorScheduleApi } from '@/api/modules/doctor_schedule'
import { scheduleSlotApi } from '@/api/modules/schedule_slot'

type Row = Record<string, any>


const patientOptions = ref<Array<{ id: number | string; label: string }>>([])
const doctorOptions = ref<Array<{ id: number | string; label: string }>>([])
const departmentOptions = ref<Array<{ id: number | string; label: string }>>([])
const doctorScheduleOptions = ref<Array<{ id: number | string; label: string }>>([])
const scheduleSlotOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  appointmentNo: '',
  patientId: undefined,
  doctorId: undefined,
  departmentId: undefined,
  scheduleId: undefined,
  slotId: undefined,
  visitDate: null,
  visitStartTime: null,
  visitEndTime: null,
  queueNo: undefined,
  feeAmount: undefined,
  payStatus: undefined,
  appointmentStatus: undefined,
  cancelReason: '',
  cancelTime: null,
})

const dialogTitle = computed(() => (editingId.value ? '编辑预约挂号' : '新增预约挂号'))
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

async function loadDoctorScheduleOptions() {
  const response = await doctorScheduleApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  doctorScheduleOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadScheduleSlotOptions() {
  const response = await scheduleSlotApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  scheduleSlotOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.appointmentNo = ''
  formModel.patientId = undefined
  formModel.doctorId = undefined
  formModel.departmentId = undefined
  formModel.scheduleId = undefined
  formModel.slotId = undefined
  formModel.visitDate = null
  formModel.visitStartTime = null
  formModel.visitEndTime = null
  formModel.queueNo = undefined
  formModel.feeAmount = undefined
  formModel.payStatus = undefined
  formModel.appointmentStatus = undefined
  formModel.cancelReason = ''
  formModel.cancelTime = null
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await appointmentApi.page({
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
  formModel.appointmentNo = row.appointmentNo ?? ''
  formModel.patientId = row.patientId ?? undefined
  formModel.doctorId = row.doctorId ?? undefined
  formModel.departmentId = row.departmentId ?? undefined
  formModel.scheduleId = row.scheduleId ?? undefined
  formModel.slotId = row.slotId ?? undefined
  formModel.visitDate = row.visitDate ?? null
  formModel.visitStartTime = row.visitStartTime ?? null
  formModel.visitEndTime = row.visitEndTime ?? null
  formModel.queueNo = row.queueNo ?? undefined
  formModel.feeAmount = row.feeAmount ?? undefined
  formModel.payStatus = row.payStatus ?? undefined
  formModel.appointmentStatus = row.appointmentStatus ?? undefined
  formModel.cancelReason = row.cancelReason ?? ''
  formModel.cancelTime = row.cancelTime ?? null
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await appointmentApi.update(editingId.value, formModel)
    } else {
      await appointmentApi.create(formModel)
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
  await appointmentApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadPatientOptions(), loadDoctorOptions(), loadDepartmentOptions(), loadDoctorScheduleOptions(), loadScheduleSlotOptions()])
  await fetchPage()
})
</script>
