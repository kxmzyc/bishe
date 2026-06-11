<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>department</p>
        <h2>医院科室</h2>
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
        label="科室主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="上级科室ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(departmentOptions, row.parentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="deptCode"
        label="科室编码"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="deptName"
        label="科室名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="deptLevel"
        label="科室层级"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="location"
        label="科室所在位置"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="telephone"
        label="科室联系电话"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="sortOrder"
        label="排序号"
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
        <el-form-item label="上级科室ID">
          <el-select
            v-model="formModel.parentId"
            filterable
            clearable
            placeholder="请选择上级科室ID"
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
        <el-form-item label="科室编码">
          <el-input v-model="formModel.deptCode" placeholder="请输入科室编码" />
        </el-form-item>
        <el-form-item label="科室名称">
          <el-input v-model="formModel.deptName" placeholder="请输入科室名称" />
        </el-form-item>
        <el-form-item label="科室层级">
          <el-input-number
            v-model="formModel.deptLevel"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="科室所在位置">
          <el-input v-model="formModel.location" placeholder="请输入科室所在位置" />
        </el-form-item>
        <el-form-item label="科室联系电话">
          <el-input v-model="formModel.telephone" placeholder="请输入科室联系电话" />
        </el-form-item>
        <el-form-item label="排序号">
          <el-input-number
            v-model="formModel.sortOrder"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="科室状态">
          <el-select v-model="formModel.status" placeholder="请选择科室状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="科室简介">
          <el-input v-model="formModel.description" placeholder="请输入科室简介" />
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
import { departmentApi } from '@/api/modules/department'


type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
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
  parentId: undefined,
  deptCode: '',
  deptName: '',
  deptLevel: undefined,
  location: '',
  telephone: '',
  sortOrder: undefined,
  status: '',
  description: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑医院科室' : '新增医院科室'))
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
  formModel.parentId = undefined
  formModel.deptCode = ''
  formModel.deptName = ''
  formModel.deptLevel = undefined
  formModel.location = ''
  formModel.telephone = ''
  formModel.sortOrder = undefined
  formModel.status = ''
  formModel.description = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await departmentApi.page({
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
  formModel.parentId = row.parentId ?? undefined
  formModel.deptCode = row.deptCode ?? ''
  formModel.deptName = row.deptName ?? ''
  formModel.deptLevel = row.deptLevel ?? undefined
  formModel.location = row.location ?? ''
  formModel.telephone = row.telephone ?? ''
  formModel.sortOrder = row.sortOrder ?? undefined
  formModel.status = row.status ?? ''
  formModel.description = row.description ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await departmentApi.update(editingId.value, formModel)
    } else {
      await departmentApi.create(formModel)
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
  await departmentApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadDepartmentOptions()])
  await fetchPage()
})
</script>
