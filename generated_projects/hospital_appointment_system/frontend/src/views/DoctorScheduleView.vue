<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>doctor_schedule</p>
        <h2>医生排班</h2>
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
        label="医生排班主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="医生ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(doctorOptions, row.doctorId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="排班科室ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(departmentOptions, row.departmentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="workDate"
        label="出诊日期"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="periodType"
        label="出诊时段类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="startTime"
        label="出诊开始时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="endTime"
        label="出诊结束时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="totalQuota"
        label="本次排班总号源数量"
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
        <el-form-item label="排班科室ID">
          <el-select
            v-model="formModel.departmentId"
            filterable
            clearable
            placeholder="请选择排班科室ID"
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
        <el-form-item label="出诊日期">
          <el-date-picker
            v-model="formModel.workDate"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择出诊日期"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="出诊时段类型">
          <el-input-number
            v-model="formModel.periodType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="出诊开始时间">
          <el-date-picker
            v-model="formModel.startTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择出诊开始时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="出诊结束时间">
          <el-date-picker
            v-model="formModel.endTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择出诊结束时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="本次排班总号源数量">
          <el-input-number
            v-model="formModel.totalQuota"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="本次排班剩余号源数量">
          <el-input-number
            v-model="formModel.remainingQuota"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="诊室编号或诊室名称">
          <el-input v-model="formModel.roomNo" placeholder="请输入诊室编号或诊室名称" />
        </el-form-item>
        <el-form-item label="排班状态">
          <el-input-number
            v-model="formModel.scheduleStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="排班备注">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入排班备注"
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
import { doctorScheduleApi } from '@/api/modules/doctor_schedule'
import { doctorApi } from '@/api/modules/doctor'
import { departmentApi } from '@/api/modules/department'

type Row = Record<string, any>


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
  doctorId: undefined,
  departmentId: undefined,
  workDate: null,
  periodType: undefined,
  startTime: null,
  endTime: null,
  totalQuota: undefined,
  remainingQuota: undefined,
  roomNo: '',
  scheduleStatus: undefined,
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑医生排班' : '新增医生排班'))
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
  formModel.doctorId = undefined
  formModel.departmentId = undefined
  formModel.workDate = null
  formModel.periodType = undefined
  formModel.startTime = null
  formModel.endTime = null
  formModel.totalQuota = undefined
  formModel.remainingQuota = undefined
  formModel.roomNo = ''
  formModel.scheduleStatus = undefined
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await doctorScheduleApi.page({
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
  formModel.doctorId = row.doctorId ?? undefined
  formModel.departmentId = row.departmentId ?? undefined
  formModel.workDate = row.workDate ?? null
  formModel.periodType = row.periodType ?? undefined
  formModel.startTime = row.startTime ?? null
  formModel.endTime = row.endTime ?? null
  formModel.totalQuota = row.totalQuota ?? undefined
  formModel.remainingQuota = row.remainingQuota ?? undefined
  formModel.roomNo = row.roomNo ?? ''
  formModel.scheduleStatus = row.scheduleStatus ?? undefined
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await doctorScheduleApi.update(editingId.value, formModel)
    } else {
      await doctorScheduleApi.create(formModel)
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
  await doctorScheduleApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadDoctorOptions(), loadDepartmentOptions()])
  await fetchPage()
})
</script>
