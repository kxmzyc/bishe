<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>schedule_slot</p>
        <h2>排班号源时段</h2>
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
        label="号源时段主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="关联医生排班ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(doctorScheduleOptions, row.scheduleId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="slotNo"
        label="号源序号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="startTime"
        label="号源开始时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="endTime"
        label="号源结束时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="quota"
        label="该时间段可预约人数"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="bookedCount"
        label="该时间段已预约人数"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="slotStatus"
        label="号源状态"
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
        <el-form-item label="关联医生排班ID">
          <el-select
            v-model="formModel.scheduleId"
            filterable
            clearable
            placeholder="请选择关联医生排班ID"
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
        <el-form-item label="号源序号">
          <el-input-number
            v-model="formModel.slotNo"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="号源开始时间">
          <el-date-picker
            v-model="formModel.startTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择号源开始时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="号源结束时间">
          <el-date-picker
            v-model="formModel.endTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择号源结束时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="该时间段可预约人数">
          <el-input-number
            v-model="formModel.quota"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="该时间段已预约人数">
          <el-input-number
            v-model="formModel.bookedCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="号源状态">
          <el-input-number
            v-model="formModel.slotStatus"
            :min="0"
            controls-position="right"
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
import { scheduleSlotApi } from '@/api/modules/schedule_slot'
import { doctorScheduleApi } from '@/api/modules/doctor_schedule'

type Row = Record<string, any>


const doctorScheduleOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  scheduleId: undefined,
  slotNo: undefined,
  startTime: null,
  endTime: null,
  quota: undefined,
  bookedCount: undefined,
  slotStatus: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑排班号源时段' : '新增排班号源时段'))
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

async function loadDoctorScheduleOptions() {
  const response = await doctorScheduleApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  doctorScheduleOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.scheduleId = undefined
  formModel.slotNo = undefined
  formModel.startTime = null
  formModel.endTime = null
  formModel.quota = undefined
  formModel.bookedCount = undefined
  formModel.slotStatus = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await scheduleSlotApi.page({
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
  formModel.scheduleId = row.scheduleId ?? undefined
  formModel.slotNo = row.slotNo ?? undefined
  formModel.startTime = row.startTime ?? null
  formModel.endTime = row.endTime ?? null
  formModel.quota = row.quota ?? undefined
  formModel.bookedCount = row.bookedCount ?? undefined
  formModel.slotStatus = row.slotStatus ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await scheduleSlotApi.update(editingId.value, formModel)
    } else {
      await scheduleSlotApi.create(formModel)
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
  await scheduleSlotApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadDoctorScheduleOptions()])
  await fetchPage()
})
</script>
