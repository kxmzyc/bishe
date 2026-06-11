<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>visitor_record</p>
        <h2>访客登记</h2>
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
        prop="visitorName"
        label="访客姓名"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="visitorPhone"
        label="访客联系电话"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="visitorIdCardNo"
        label="访客身份证号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="被访学生ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(studentOptions, row.studentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="访问宿舍楼ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(dormBuildingOptions, row.buildingId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="visitReason"
        label="访问事由"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="enterTime"
        label="进入时间"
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
        <el-form-item label="访客姓名">
          <el-input v-model="formModel.visitorName" placeholder="请输入访客姓名" />
        </el-form-item>
        <el-form-item label="访客联系电话">
          <el-input v-model="formModel.visitorPhone" placeholder="请输入访客联系电话" />
        </el-form-item>
        <el-form-item label="访客身份证号">
          <el-input v-model="formModel.visitorIdCardNo" placeholder="请输入访客身份证号" />
        </el-form-item>
        <el-form-item label="被访学生ID">
          <el-select
            v-model="formModel.studentId"
            filterable
            clearable
            placeholder="请选择被访学生ID"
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
        <el-form-item label="访问宿舍楼ID">
          <el-select
            v-model="formModel.buildingId"
            filterable
            clearable
            placeholder="请选择访问宿舍楼ID"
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
        <el-form-item label="访问事由">
          <el-input v-model="formModel.visitReason" placeholder="请输入访问事由" />
        </el-form-item>
        <el-form-item label="进入时间">
          <el-date-picker
            v-model="formModel.enterTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择进入时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="离开时间">
          <el-date-picker
            v-model="formModel.leaveTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择离开时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="登记人员用户ID">
          <el-select
            v-model="formModel.registerUserId"
            filterable
            clearable
            placeholder="请选择登记人员用户ID"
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
        <el-form-item label="访问状态">
          <el-select v-model="formModel.status" placeholder="请选择访问状态" class="form-control">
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
import { visitorRecordApi } from '@/api/modules/visitor_record'
import { studentApi } from '@/api/modules/student'
import { dormBuildingApi } from '@/api/modules/dorm_building'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const studentOptions = ref<Array<{ id: number | string; label: string }>>([])
const dormBuildingOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  visitorName: '',
  visitorPhone: '',
  visitorIdCardNo: '',
  studentId: undefined,
  buildingId: undefined,
  visitReason: '',
  enterTime: null,
  leaveTime: null,
  registerUserId: undefined,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑访客登记' : '新增访客登记'))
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
  formModel.visitorName = ''
  formModel.visitorPhone = ''
  formModel.visitorIdCardNo = ''
  formModel.studentId = undefined
  formModel.buildingId = undefined
  formModel.visitReason = ''
  formModel.enterTime = null
  formModel.leaveTime = null
  formModel.registerUserId = undefined
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await visitorRecordApi.page({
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
  formModel.visitorName = row.visitorName ?? ''
  formModel.visitorPhone = row.visitorPhone ?? ''
  formModel.visitorIdCardNo = row.visitorIdCardNo ?? ''
  formModel.studentId = row.studentId ?? undefined
  formModel.buildingId = row.buildingId ?? undefined
  formModel.visitReason = row.visitReason ?? ''
  formModel.enterTime = row.enterTime ?? null
  formModel.leaveTime = row.leaveTime ?? null
  formModel.registerUserId = row.registerUserId ?? undefined
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await visitorRecordApi.update(editingId.value, formModel)
    } else {
      await visitorRecordApi.create(formModel)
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
  await visitorRecordApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadStudentOptions(), loadDormBuildingOptions(), loadSysUserOptions()])
  await fetchPage()
})
</script>
