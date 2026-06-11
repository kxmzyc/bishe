<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>campus_location</p>
        <h2>校内地点</h2>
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
        label="校内地点主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="所属学院ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(collegeOptions, row.collegeId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="locationName"
        label="地点名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="locationType"
        label="地点类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="父级地点ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(campusLocationOptions, row.parentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="addressDetail"
        label="地点详细描述"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="longitude"
        label="经度坐标"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="latitude"
        label="纬度坐标"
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
        <el-form-item label="所属学院ID">
          <el-select
            v-model="formModel.collegeId"
            filterable
            clearable
            placeholder="请选择所属学院ID"
            class="form-control"
          >
            <el-option
              v-for="item in collegeOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="地点名称">
          <el-input v-model="formModel.locationName" placeholder="请输入地点名称" />
        </el-form-item>
        <el-form-item label="地点类型">
          <el-input-number
            v-model="formModel.locationType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="父级地点ID">
          <el-select
            v-model="formModel.parentId"
            filterable
            clearable
            placeholder="请选择父级地点ID"
            class="form-control"
          >
            <el-option
              v-for="item in campusLocationOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="地点详细描述">
          <el-input
            v-model="formModel.addressDetail"
            type="textarea"
            :rows="3"
            placeholder="请输入地点详细描述"
          />
        </el-form-item>
        <el-form-item label="经度坐标">
          <el-input-number
            v-model="formModel.longitude"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="纬度坐标">
          <el-input-number
            v-model="formModel.latitude"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="地点状态">
          <el-select v-model="formModel.status" placeholder="请选择地点状态" class="form-control">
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
import { campusLocationApi } from '@/api/modules/campus_location'
import { collegeApi } from '@/api/modules/college'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const collegeOptions = ref<Array<{ id: number | string; label: string }>>([])
const campusLocationOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  collegeId: undefined,
  locationName: '',
  locationType: undefined,
  parentId: undefined,
  addressDetail: '',
  longitude: undefined,
  latitude: undefined,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑校内地点' : '新增校内地点'))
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

async function loadCollegeOptions() {
  const response = await collegeApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  collegeOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadCampusLocationOptions() {
  const response = await campusLocationApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  campusLocationOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.collegeId = undefined
  formModel.locationName = ''
  formModel.locationType = undefined
  formModel.parentId = undefined
  formModel.addressDetail = ''
  formModel.longitude = undefined
  formModel.latitude = undefined
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await campusLocationApi.page({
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
  formModel.collegeId = row.collegeId ?? undefined
  formModel.locationName = row.locationName ?? ''
  formModel.locationType = row.locationType ?? undefined
  formModel.parentId = row.parentId ?? undefined
  formModel.addressDetail = row.addressDetail ?? ''
  formModel.longitude = row.longitude ?? undefined
  formModel.latitude = row.latitude ?? undefined
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await campusLocationApi.update(editingId.value, formModel)
    } else {
      await campusLocationApi.create(formModel)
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
  await campusLocationApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadCollegeOptions(), loadCampusLocationOptions()])
  await fetchPage()
})
</script>
