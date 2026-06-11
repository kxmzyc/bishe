<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>doctor</p>
        <h2>医生信息</h2>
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
        label="医生主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="关联系统用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.userId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="所属科室ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(departmentOptions, row.departmentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="doctorNo"
        label="医生工号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="name"
        label="医生姓名"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="医生性别" min-width="140">
        <template #default="{ row }">
          <el-tag :type="genderOptions[row.gender]?.type || 'info'" effect="plain">
            {{ genderOptions[row.gender]?.label ?? row.gender ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        prop="title"
        label="医生职称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="specialty"
        label="医生擅长方向"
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
        <el-form-item label="关联系统用户ID">
          <el-select
            v-model="formModel.userId"
            filterable
            clearable
            placeholder="请选择关联系统用户ID"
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
        <el-form-item label="所属科室ID">
          <el-select
            v-model="formModel.departmentId"
            filterable
            clearable
            placeholder="请选择所属科室ID"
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
        <el-form-item label="医生工号">
          <el-input v-model="formModel.doctorNo" placeholder="请输入医生工号" />
        </el-form-item>
        <el-form-item label="医生姓名">
          <el-input v-model="formModel.name" placeholder="请输入医生姓名" />
        </el-form-item>
        <el-form-item label="医生性别">
          <el-select v-model="formModel.gender" placeholder="请选择医生性别" class="form-control">
              <el-option label="未知" :value="0" />
              <el-option label="男" :value="1" />
              <el-option label="女" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="医生职称">
          <el-input v-model="formModel.title" placeholder="请输入医生职称" />
        </el-form-item>
        <el-form-item label="医生擅长方向">
          <el-input v-model="formModel.specialty" placeholder="请输入医生擅长方向" />
        </el-form-item>
        <el-form-item label="医生个人简介">
          <el-input v-model="formModel.introduction" placeholder="请输入医生个人简介" />
        </el-form-item>
        <el-form-item label="挂号咨询费用">
          <el-input-number
            v-model="formModel.consultationFee"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="从业年限">
          <el-input-number
            v-model="formModel.workingYears"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="医生状态">
          <el-select v-model="formModel.status" placeholder="请选择医生状态" class="form-control">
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
import { doctorApi } from '@/api/modules/doctor'
import { sysUserApi } from '@/api/modules/sys_user'
import { departmentApi } from '@/api/modules/department'

type Row = Record<string, any>

const genderOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "未知", type: "info" },
  1: { label: "男", type: "primary" },
  2: { label: "女", type: "danger" },
}

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  userId: undefined,
  departmentId: undefined,
  doctorNo: '',
  name: '',
  gender: '',
  title: '',
  specialty: '',
  introduction: '',
  consultationFee: undefined,
  workingYears: undefined,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑医生信息' : '新增医生信息'))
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

async function loadSysUserOptions() {
  const response = await sysUserApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  sysUserOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.realName ? `${item.realName}` : `用户#${item.id}`,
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
  formModel.userId = undefined
  formModel.departmentId = undefined
  formModel.doctorNo = ''
  formModel.name = ''
  formModel.gender = ''
  formModel.title = ''
  formModel.specialty = ''
  formModel.introduction = ''
  formModel.consultationFee = undefined
  formModel.workingYears = undefined
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await doctorApi.page({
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
  formModel.userId = row.userId ?? undefined
  formModel.departmentId = row.departmentId ?? undefined
  formModel.doctorNo = row.doctorNo ?? ''
  formModel.name = row.name ?? ''
  formModel.gender = row.gender ?? ''
  formModel.title = row.title ?? ''
  formModel.specialty = row.specialty ?? ''
  formModel.introduction = row.introduction ?? ''
  formModel.consultationFee = row.consultationFee ?? undefined
  formModel.workingYears = row.workingYears ?? undefined
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await doctorApi.update(editingId.value, formModel)
    } else {
      await doctorApi.create(formModel)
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
  await doctorApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadSysUserOptions(), loadDepartmentOptions()])
  await fetchPage()
})
</script>
