<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>dish</p>
        <h2>菜品</h2>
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
        label="菜品主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="所属店铺ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(shopOptions, row.shopId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="所属分类ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(dishCategoryOptions, row.categoryId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="dishName"
        label="菜品名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="dishDescription"
        label="菜品描述"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="dishImage"
        label="菜品图片地址"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="price"
        label="菜品销售单价"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="originalPrice"
        label="菜品原价"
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
        <el-form-item label="所属店铺ID">
          <el-select
            v-model="formModel.shopId"
            filterable
            clearable
            placeholder="请选择所属店铺ID"
            class="form-control"
          >
            <el-option
              v-for="item in shopOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="所属分类ID">
          <el-select
            v-model="formModel.categoryId"
            filterable
            clearable
            placeholder="请选择所属分类ID"
            class="form-control"
          >
            <el-option
              v-for="item in dishCategoryOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="菜品名称">
          <el-input v-model="formModel.dishName" placeholder="请输入菜品名称" />
        </el-form-item>
        <el-form-item label="菜品描述">
          <el-input
            v-model="formModel.dishDescription"
            type="textarea"
            :rows="3"
            placeholder="请输入菜品描述"
          />
        </el-form-item>
        <el-form-item label="菜品图片地址">
          <el-input v-model="formModel.dishImage" placeholder="请输入菜品图片地址" />
        </el-form-item>
        <el-form-item label="菜品销售单价">
          <el-input-number
            v-model="formModel.price"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="菜品原价">
          <el-input-number
            v-model="formModel.originalPrice"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="库存数量">
          <el-input-number
            v-model="formModel.stockQuantity"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="菜品累计销量">
          <el-input-number
            v-model="formModel.salesCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="单份打包费">
          <el-input-number
            v-model="formModel.packingFee"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="口味标签">
          <el-input v-model="formModel.tasteTag" placeholder="请输入口味标签" />
        </el-form-item>
        <el-form-item label="排序值">
          <el-input-number
            v-model="formModel.sortOrder"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="菜品状态">
          <el-input-number
            v-model="formModel.dishStatus"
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
import { dishApi } from '@/api/modules/dish'
import { shopApi } from '@/api/modules/shop'
import { dishCategoryApi } from '@/api/modules/dish_category'

type Row = Record<string, any>


const shopOptions = ref<Array<{ id: number | string; label: string }>>([])
const dishCategoryOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  shopId: undefined,
  categoryId: undefined,
  dishName: '',
  dishDescription: '',
  dishImage: '',
  price: undefined,
  originalPrice: undefined,
  stockQuantity: undefined,
  salesCount: undefined,
  packingFee: undefined,
  tasteTag: '',
  sortOrder: undefined,
  dishStatus: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑菜品' : '新增菜品'))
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

async function loadShopOptions() {
  const response = await shopApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  shopOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadDishCategoryOptions() {
  const response = await dishCategoryApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  dishCategoryOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.shopId = undefined
  formModel.categoryId = undefined
  formModel.dishName = ''
  formModel.dishDescription = ''
  formModel.dishImage = ''
  formModel.price = undefined
  formModel.originalPrice = undefined
  formModel.stockQuantity = undefined
  formModel.salesCount = undefined
  formModel.packingFee = undefined
  formModel.tasteTag = ''
  formModel.sortOrder = undefined
  formModel.dishStatus = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await dishApi.page({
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
  formModel.shopId = row.shopId ?? undefined
  formModel.categoryId = row.categoryId ?? undefined
  formModel.dishName = row.dishName ?? ''
  formModel.dishDescription = row.dishDescription ?? ''
  formModel.dishImage = row.dishImage ?? ''
  formModel.price = row.price ?? undefined
  formModel.originalPrice = row.originalPrice ?? undefined
  formModel.stockQuantity = row.stockQuantity ?? undefined
  formModel.salesCount = row.salesCount ?? undefined
  formModel.packingFee = row.packingFee ?? undefined
  formModel.tasteTag = row.tasteTag ?? ''
  formModel.sortOrder = row.sortOrder ?? undefined
  formModel.dishStatus = row.dishStatus ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await dishApi.update(editingId.value, formModel)
    } else {
      await dishApi.create(formModel)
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
  await dishApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadShopOptions(), loadDishCategoryOptions()])
  await fetchPage()
})
</script>
