<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>dish_review</p>
        <h2>菜品与店铺评价</h2>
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
        label="评价主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="订单ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(orderInfoOptions, row.orderId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="评价用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.userId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="被评价店铺ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(shopOptions, row.shopId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="rating"
        label="综合评分"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="tasteScore"
        label="口味评分"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="deliveryScore"
        label="配送评分"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="content"
        label="评价文字内容"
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
        <el-form-item label="订单ID">
          <el-select
            v-model="formModel.orderId"
            filterable
            clearable
            placeholder="请选择订单ID"
            class="form-control"
          >
            <el-option
              v-for="item in orderInfoOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="评价用户ID">
          <el-select
            v-model="formModel.userId"
            filterable
            clearable
            placeholder="请选择评价用户ID"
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
        <el-form-item label="被评价店铺ID">
          <el-select
            v-model="formModel.shopId"
            filterable
            clearable
            placeholder="请选择被评价店铺ID"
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
        <el-form-item label="综合评分">
          <el-input-number
            v-model="formModel.rating"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="口味评分">
          <el-input-number
            v-model="formModel.tasteScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="配送评分">
          <el-input-number
            v-model="formModel.deliveryScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="评价文字内容">
          <el-input
            v-model="formModel.content"
            type="textarea"
            :rows="3"
            placeholder="请输入评价文字内容"
          />
        </el-form-item>
        <el-form-item label="评价图片地址集合">
          <el-input v-model="formModel.imageUrls" placeholder="请输入评价图片地址集合" />
        </el-form-item>
        <el-form-item label="商家回复内容">
          <el-input
            v-model="formModel.replyContent"
            type="textarea"
            :rows="3"
            placeholder="请输入商家回复内容"
          />
        </el-form-item>
        <el-form-item label="商家回复时间">
          <el-date-picker
            v-model="formModel.replyTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择商家回复时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="评价状态">
          <el-input-number
            v-model="formModel.reviewStatus"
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
import { dishReviewApi } from '@/api/modules/dish_review'
import { orderInfoApi } from '@/api/modules/order_info'
import { sysUserApi } from '@/api/modules/sys_user'
import { shopApi } from '@/api/modules/shop'

type Row = Record<string, any>


const orderInfoOptions = ref<Array<{ id: number | string; label: string }>>([])
const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])
const shopOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  orderId: undefined,
  userId: undefined,
  shopId: undefined,
  rating: undefined,
  tasteScore: undefined,
  deliveryScore: undefined,
  content: '',
  imageUrls: '',
  replyContent: '',
  replyTime: null,
  reviewStatus: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑菜品与店铺评价' : '新增菜品与店铺评价'))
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

async function loadOrderInfoOptions() {
  const response = await orderInfoApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  orderInfoOptions.value = (page.records ?? []).map((item: Row) => ({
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

async function loadShopOptions() {
  const response = await shopApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  shopOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.orderId = undefined
  formModel.userId = undefined
  formModel.shopId = undefined
  formModel.rating = undefined
  formModel.tasteScore = undefined
  formModel.deliveryScore = undefined
  formModel.content = ''
  formModel.imageUrls = ''
  formModel.replyContent = ''
  formModel.replyTime = null
  formModel.reviewStatus = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await dishReviewApi.page({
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
  formModel.orderId = row.orderId ?? undefined
  formModel.userId = row.userId ?? undefined
  formModel.shopId = row.shopId ?? undefined
  formModel.rating = row.rating ?? undefined
  formModel.tasteScore = row.tasteScore ?? undefined
  formModel.deliveryScore = row.deliveryScore ?? undefined
  formModel.content = row.content ?? ''
  formModel.imageUrls = row.imageUrls ?? ''
  formModel.replyContent = row.replyContent ?? ''
  formModel.replyTime = row.replyTime ?? null
  formModel.reviewStatus = row.reviewStatus ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await dishReviewApi.update(editingId.value, formModel)
    } else {
      await dishReviewApi.create(formModel)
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
  await dishReviewApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadOrderInfoOptions(), loadSysUserOptions(), loadShopOptions()])
  await fetchPage()
})
</script>
