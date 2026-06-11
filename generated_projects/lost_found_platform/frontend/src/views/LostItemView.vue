<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>lost_item</p>
        <h2>失物发布</h2>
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
        label="失物信息主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="发布失物信息的用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.publisherId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="物品分类ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(itemCategoryOptions, row.categoryId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="疑似丢失地点ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(campusLocationOptions, row.locationId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="title"
        label="失物标题"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="itemName"
        label="丢失物品名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="itemColor"
        label="物品主要颜色"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="brand"
        label="物品品牌或显著标识"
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
        <el-form-item label="发布失物信息的用户ID">
          <el-select
            v-model="formModel.publisherId"
            filterable
            clearable
            placeholder="请选择发布失物信息的用户ID"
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
        <el-form-item label="物品分类ID">
          <el-select
            v-model="formModel.categoryId"
            filterable
            clearable
            placeholder="请选择物品分类ID"
            class="form-control"
          >
            <el-option
              v-for="item in itemCategoryOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="疑似丢失地点ID">
          <el-select
            v-model="formModel.locationId"
            filterable
            clearable
            placeholder="请选择疑似丢失地点ID"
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
        <el-form-item label="失物标题">
          <el-input v-model="formModel.title" placeholder="请输入失物标题" />
        </el-form-item>
        <el-form-item label="丢失物品名称">
          <el-input v-model="formModel.itemName" placeholder="请输入丢失物品名称" />
        </el-form-item>
        <el-form-item label="物品主要颜色">
          <el-input v-model="formModel.itemColor" placeholder="请输入物品主要颜色" />
        </el-form-item>
        <el-form-item label="物品品牌或显著标识">
          <el-input v-model="formModel.brand" placeholder="请输入物品品牌或显著标识" />
        </el-form-item>
        <el-form-item label="物品丢失时间或估计丢失时间">
          <el-date-picker
            v-model="formModel.lostTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择物品丢失时间或估计丢失时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="丢失物品详细描述">
          <el-input
            v-model="formModel.detailDescription"
            type="textarea"
            :rows="3"
            placeholder="请输入丢失物品详细描述"
          />
        </el-form-item>
        <el-form-item label="联系人姓名">
          <el-input v-model="formModel.contactName" placeholder="请输入联系人姓名" />
        </el-form-item>
        <el-form-item label="联系人手机号">
          <el-input v-model="formModel.contactPhone" placeholder="请输入联系人手机号" />
        </el-form-item>
        <el-form-item label="酬谢金额">
          <el-input-number
            v-model="formModel.rewardAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="失物状态">
          <el-select v-model="formModel.status" placeholder="请选择失物状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="浏览次数">
          <el-input-number
            v-model="formModel.viewCount"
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
import { lostItemApi } from '@/api/modules/lost_item'
import { sysUserApi } from '@/api/modules/sys_user'
import { itemCategoryApi } from '@/api/modules/item_category'
import { campusLocationApi } from '@/api/modules/campus_location'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])
const itemCategoryOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  publisherId: undefined,
  categoryId: undefined,
  locationId: undefined,
  title: '',
  itemName: '',
  itemColor: '',
  brand: '',
  lostTime: null,
  detailDescription: '',
  contactName: '',
  contactPhone: '',
  rewardAmount: undefined,
  status: '',
  viewCount: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑失物发布' : '新增失物发布'))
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

async function loadItemCategoryOptions() {
  const response = await itemCategoryApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  itemCategoryOptions.value = (page.records ?? []).map((item: Row) => ({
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
  formModel.publisherId = undefined
  formModel.categoryId = undefined
  formModel.locationId = undefined
  formModel.title = ''
  formModel.itemName = ''
  formModel.itemColor = ''
  formModel.brand = ''
  formModel.lostTime = null
  formModel.detailDescription = ''
  formModel.contactName = ''
  formModel.contactPhone = ''
  formModel.rewardAmount = undefined
  formModel.status = ''
  formModel.viewCount = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await lostItemApi.page({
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
  formModel.publisherId = row.publisherId ?? undefined
  formModel.categoryId = row.categoryId ?? undefined
  formModel.locationId = row.locationId ?? undefined
  formModel.title = row.title ?? ''
  formModel.itemName = row.itemName ?? ''
  formModel.itemColor = row.itemColor ?? ''
  formModel.brand = row.brand ?? ''
  formModel.lostTime = row.lostTime ?? null
  formModel.detailDescription = row.detailDescription ?? ''
  formModel.contactName = row.contactName ?? ''
  formModel.contactPhone = row.contactPhone ?? ''
  formModel.rewardAmount = row.rewardAmount ?? undefined
  formModel.status = row.status ?? ''
  formModel.viewCount = row.viewCount ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await lostItemApi.update(editingId.value, formModel)
    } else {
      await lostItemApi.create(formModel)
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
  await lostItemApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadSysUserOptions(), loadItemCategoryOptions(), loadCampusLocationOptions()])
  await fetchPage()
})
</script>
