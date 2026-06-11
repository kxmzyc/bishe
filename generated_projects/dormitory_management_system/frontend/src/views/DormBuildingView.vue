<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>dorm_building</p>
        <h2>宿舍楼</h2>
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
        prop="buildingNo"
        label="宿舍楼编号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="buildingName"
        label="宿舍楼名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="genderType"
        label="住宿性别类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="floorCount"
        label="楼层总数"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="address"
        label="宿舍楼详细地址或校区位置描述"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="负责宿管用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.managerUserId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="宿舍楼状态" min-width="140">
        <template #default="{ row }">
          <el-tag :type="statusOptions[row.status]?.type || 'info'" effect="plain">
            {{ statusOptions[row.status]?.label ?? row.status ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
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
        <el-form-item label="宿舍楼编号">
          <el-input v-model="formModel.buildingNo" placeholder="请输入宿舍楼编号" />
        </el-form-item>
        <el-form-item label="宿舍楼名称">
          <el-input v-model="formModel.buildingName" placeholder="请输入宿舍楼名称" />
        </el-form-item>
        <el-form-item label="住宿性别类型">
          <el-input-number
            v-model="formModel.genderType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="楼层总数">
          <el-input-number
            v-model="formModel.floorCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="宿舍楼详细地址或校区位置描述">
          <el-input
            v-model="formModel.address"
            type="textarea"
            :rows="3"
            placeholder="请输入宿舍楼详细地址或校区位置描述"
          />
        </el-form-item>
        <el-form-item label="负责宿管用户ID">
          <el-select
            v-model="formModel.managerUserId"
            filterable
            clearable
            placeholder="请选择负责宿管用户ID"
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
        <el-form-item label="宿舍楼状态">
          <el-select v-model="formModel.status" placeholder="请选择宿舍楼状态" class="form-control">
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
import { dormBuildingApi } from '@/api/modules/dorm_building'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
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
  buildingNo: '',
  buildingName: '',
  genderType: undefined,
  floorCount: undefined,
  address: '',
  managerUserId: undefined,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑宿舍楼' : '新增宿舍楼'))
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

function resetForm() {
  editingId.value = undefined
  formModel.buildingNo = ''
  formModel.buildingName = ''
  formModel.genderType = undefined
  formModel.floorCount = undefined
  formModel.address = ''
  formModel.managerUserId = undefined
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await dormBuildingApi.page({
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
  formModel.buildingNo = row.buildingNo ?? ''
  formModel.buildingName = row.buildingName ?? ''
  formModel.genderType = row.genderType ?? undefined
  formModel.floorCount = row.floorCount ?? undefined
  formModel.address = row.address ?? ''
  formModel.managerUserId = row.managerUserId ?? undefined
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await dormBuildingApi.update(editingId.value, formModel)
    } else {
      await dormBuildingApi.create(formModel)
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
  await dormBuildingApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadSysUserOptions()])
  await fetchPage()
})
</script>
