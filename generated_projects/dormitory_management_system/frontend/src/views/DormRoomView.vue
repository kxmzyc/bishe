<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>dorm_room</p>
        <h2>宿舍房间</h2>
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
      <el-table-column label="所属宿舍楼ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(dormBuildingOptions, row.buildingId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="roomNo"
        label="房间号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="floorNo"
        label="所在楼层"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="roomType"
        label="房间类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="capacity"
        label="房间床位容量"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="occupiedCount"
        label="已入住人数"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="monthlyFee"
        label="月住宿费标准"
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
        <el-form-item label="所属宿舍楼ID">
          <el-select
            v-model="formModel.buildingId"
            filterable
            clearable
            placeholder="请选择所属宿舍楼ID"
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
        <el-form-item label="房间号">
          <el-input v-model="formModel.roomNo" placeholder="请输入房间号" />
        </el-form-item>
        <el-form-item label="所在楼层">
          <el-input-number
            v-model="formModel.floorNo"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="房间类型">
          <el-input-number
            v-model="formModel.roomType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="房间床位容量">
          <el-input-number
            v-model="formModel.capacity"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="已入住人数">
          <el-input-number
            v-model="formModel.occupiedCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="月住宿费标准">
          <el-input-number
            v-model="formModel.monthlyFee"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="房间状态">
          <el-select v-model="formModel.status" placeholder="请选择房间状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="房间备注">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入房间备注"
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
import { dormRoomApi } from '@/api/modules/dorm_room'
import { dormBuildingApi } from '@/api/modules/dorm_building'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const dormBuildingOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  buildingId: undefined,
  roomNo: '',
  floorNo: undefined,
  roomType: undefined,
  capacity: undefined,
  occupiedCount: undefined,
  monthlyFee: undefined,
  status: '',
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑宿舍房间' : '新增宿舍房间'))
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

async function loadDormBuildingOptions() {
  const response = await dormBuildingApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  dormBuildingOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.buildingId = undefined
  formModel.roomNo = ''
  formModel.floorNo = undefined
  formModel.roomType = undefined
  formModel.capacity = undefined
  formModel.occupiedCount = undefined
  formModel.monthlyFee = undefined
  formModel.status = ''
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await dormRoomApi.page({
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
  formModel.buildingId = row.buildingId ?? undefined
  formModel.roomNo = row.roomNo ?? ''
  formModel.floorNo = row.floorNo ?? undefined
  formModel.roomType = row.roomType ?? undefined
  formModel.capacity = row.capacity ?? undefined
  formModel.occupiedCount = row.occupiedCount ?? undefined
  formModel.monthlyFee = row.monthlyFee ?? undefined
  formModel.status = row.status ?? ''
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await dormRoomApi.update(editingId.value, formModel)
    } else {
      await dormRoomApi.create(formModel)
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
  await dormRoomApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadDormBuildingOptions()])
  await fetchPage()
})
</script>
