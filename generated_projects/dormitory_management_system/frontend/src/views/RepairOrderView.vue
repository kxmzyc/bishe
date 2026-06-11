<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>repair_order</p>
        <h2>报修工单</h2>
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
        prop="orderNo"
        label="报修单号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="报修学生ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(studentOptions, row.studentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="报修所属宿舍楼ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(dormBuildingOptions, row.buildingId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="报修所属房间ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(dormRoomOptions, row.roomId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="repairType"
        label="报修类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="title"
        label="报修标题"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="content"
        label="报修详细内容"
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
        <el-form-item label="报修单号">
          <el-input v-model="formModel.orderNo" placeholder="请输入报修单号" />
        </el-form-item>
        <el-form-item label="报修学生ID">
          <el-select
            v-model="formModel.studentId"
            filterable
            clearable
            placeholder="请选择报修学生ID"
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
        <el-form-item label="报修所属宿舍楼ID">
          <el-select
            v-model="formModel.buildingId"
            filterable
            clearable
            placeholder="请选择报修所属宿舍楼ID"
            class="form-control"
          >
            <el-option
              v-for="item in dormBuildingOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="报修所属房间ID">
          <el-select
            v-model="formModel.roomId"
            filterable
            clearable
            placeholder="请选择报修所属房间ID"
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
        <el-form-item label="报修类型">
          <el-input-number
            v-model="formModel.repairType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="报修标题">
          <el-input
            v-model="formModel.title"
            type="textarea"
            :rows="3"
            placeholder="请输入报修标题"
          />
        </el-form-item>
        <el-form-item label="报修详细内容">
          <el-input
            v-model="formModel.content"
            type="textarea"
            :rows="3"
            placeholder="请输入报修详细内容"
          />
        </el-form-item>
        <el-form-item label="联系人姓名">
          <el-input v-model="formModel.contactName" placeholder="请输入联系人姓名" />
        </el-form-item>
        <el-form-item label="联系人电话">
          <el-input v-model="formModel.contactPhone" placeholder="请输入联系人电话" />
        </el-form-item>
        <el-form-item label="工单状态">
          <el-select v-model="formModel.status" placeholder="请选择工单状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="处理人员用户ID">
          <el-select
            v-model="formModel.handlerUserId"
            filterable
            clearable
            placeholder="请选择处理人员用户ID"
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
        <el-form-item label="处理结果说明">
          <el-input
            v-model="formModel.handleResult"
            type="textarea"
            :rows="3"
            placeholder="请输入处理结果说明"
          />
        </el-form-item>
        <el-form-item label="维修完成时间">
          <el-date-picker
            v-model="formModel.finishTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择维修完成时间"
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
import { repairOrderApi } from '@/api/modules/repair_order'
import { studentApi } from '@/api/modules/student'
import { dormBuildingApi } from '@/api/modules/dorm_building'
import { dormRoomApi } from '@/api/modules/dorm_room'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const studentOptions = ref<Array<{ id: number | string; label: string }>>([])
const dormBuildingOptions = ref<Array<{ id: number | string; label: string }>>([])
const dormRoomOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  orderNo: '',
  studentId: undefined,
  buildingId: undefined,
  roomId: undefined,
  repairType: undefined,
  title: '',
  content: '',
  contactName: '',
  contactPhone: '',
  status: '',
  handlerUserId: undefined,
  handleResult: '',
  finishTime: null,
})

const dialogTitle = computed(() => (editingId.value ? '编辑报修工单' : '新增报修工单'))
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

async function loadDormBuildingOptions() {
  const response = await dormBuildingApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  dormBuildingOptions.value = (page.records ?? []).map((item: Row) => ({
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
  formModel.orderNo = ''
  formModel.studentId = undefined
  formModel.buildingId = undefined
  formModel.roomId = undefined
  formModel.repairType = undefined
  formModel.title = ''
  formModel.content = ''
  formModel.contactName = ''
  formModel.contactPhone = ''
  formModel.status = ''
  formModel.handlerUserId = undefined
  formModel.handleResult = ''
  formModel.finishTime = null
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await repairOrderApi.page({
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
  formModel.orderNo = row.orderNo ?? ''
  formModel.studentId = row.studentId ?? undefined
  formModel.buildingId = row.buildingId ?? undefined
  formModel.roomId = row.roomId ?? undefined
  formModel.repairType = row.repairType ?? undefined
  formModel.title = row.title ?? ''
  formModel.content = row.content ?? ''
  formModel.contactName = row.contactName ?? ''
  formModel.contactPhone = row.contactPhone ?? ''
  formModel.status = row.status ?? ''
  formModel.handlerUserId = row.handlerUserId ?? undefined
  formModel.handleResult = row.handleResult ?? ''
  formModel.finishTime = row.finishTime ?? null
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await repairOrderApi.update(editingId.value, formModel)
    } else {
      await repairOrderApi.create(formModel)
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
  await repairOrderApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadStudentOptions(), loadDormBuildingOptions(), loadDormRoomOptions(), loadSysUserOptions()])
  await fetchPage()
})
</script>
