<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>shopping_cart</p>
        <h2>购物车</h2>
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
        label="购物车主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="顾客用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.userId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="店铺ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(shopOptions, row.shopId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="菜品ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(dishOptions, row.dishId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="quantity"
        label="购买数量"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="selected"
        label="是否选中结算"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="remark"
        label="购物车菜品备注"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="createTime"
        label="创建时间"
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
        <el-form-item label="顾客用户ID">
          <el-select
            v-model="formModel.userId"
            filterable
            clearable
            placeholder="请选择顾客用户ID"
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
        <el-form-item label="店铺ID">
          <el-select
            v-model="formModel.shopId"
            filterable
            clearable
            placeholder="请选择店铺ID"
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
        <el-form-item label="菜品ID">
          <el-select
            v-model="formModel.dishId"
            filterable
            clearable
            placeholder="请选择菜品ID"
            class="form-control"
          >
            <el-option
              v-for="item in dishOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="购买数量">
          <el-input-number
            v-model="formModel.quantity"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="是否选中结算">
          <el-input-number
            v-model="formModel.selected"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="购物车菜品备注">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入购物车菜品备注"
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
import { shoppingCartApi } from '@/api/modules/shopping_cart'
import { sysUserApi } from '@/api/modules/sys_user'
import { shopApi } from '@/api/modules/shop'
import { dishApi } from '@/api/modules/dish'

type Row = Record<string, any>


const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])
const shopOptions = ref<Array<{ id: number | string; label: string }>>([])
const dishOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  shopId: undefined,
  dishId: undefined,
  quantity: undefined,
  selected: undefined,
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑购物车' : '新增购物车'))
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

async function loadShopOptions() {
  const response = await shopApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  shopOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

async function loadDishOptions() {
  const response = await dishApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  dishOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.userId = undefined
  formModel.shopId = undefined
  formModel.dishId = undefined
  formModel.quantity = undefined
  formModel.selected = undefined
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await shoppingCartApi.page({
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
  formModel.shopId = row.shopId ?? undefined
  formModel.dishId = row.dishId ?? undefined
  formModel.quantity = row.quantity ?? undefined
  formModel.selected = row.selected ?? undefined
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await shoppingCartApi.update(editingId.value, formModel)
    } else {
      await shoppingCartApi.create(formModel)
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
  await shoppingCartApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadSysUserOptions(), loadShopOptions(), loadDishOptions()])
  await fetchPage()
})
</script>
