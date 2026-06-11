<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>shop</p>
        <h2>店铺</h2>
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
        label="店铺主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="店铺负责人用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.ownerUserId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="shopName"
        label="店铺名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="shopLogo"
        label="店铺Logo图片地址"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="shopNotice"
        label="店铺公告"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="contactPhone"
        label="店铺联系电话"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="province"
        label="店铺所在省份"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="city"
        label="店铺所在城市"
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
        <el-form-item label="店铺负责人用户ID">
          <el-select
            v-model="formModel.ownerUserId"
            filterable
            clearable
            placeholder="请选择店铺负责人用户ID"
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
        <el-form-item label="店铺名称">
          <el-input v-model="formModel.shopName" placeholder="请输入店铺名称" />
        </el-form-item>
        <el-form-item label="店铺Logo图片地址">
          <el-input v-model="formModel.shopLogo" placeholder="请输入店铺Logo图片地址" />
        </el-form-item>
        <el-form-item label="店铺公告">
          <el-input
            v-model="formModel.shopNotice"
            type="textarea"
            :rows="3"
            placeholder="请输入店铺公告"
          />
        </el-form-item>
        <el-form-item label="店铺联系电话">
          <el-input v-model="formModel.contactPhone" placeholder="请输入店铺联系电话" />
        </el-form-item>
        <el-form-item label="店铺所在省份">
          <el-input v-model="formModel.province" placeholder="请输入店铺所在省份" />
        </el-form-item>
        <el-form-item label="店铺所在城市">
          <el-input v-model="formModel.city" placeholder="请输入店铺所在城市" />
        </el-form-item>
        <el-form-item label="店铺所在区县">
          <el-input v-model="formModel.district" placeholder="请输入店铺所在区县" />
        </el-form-item>
        <el-form-item label="店铺详细地址">
          <el-input v-model="formModel.detailAddress" placeholder="请输入店铺详细地址" />
        </el-form-item>
        <el-form-item label="店铺经度">
          <el-input-number
            v-model="formModel.longitude"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="店铺纬度">
          <el-input-number
            v-model="formModel.latitude"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="每日营业开始时间">
          <el-date-picker
            v-model="formModel.businessStartTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择每日营业开始时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="每日营业结束时间">
          <el-date-picker
            v-model="formModel.businessEndTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择每日营业结束时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="起送金额">
          <el-input-number
            v-model="formModel.minimumOrderAmount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="基础配送费">
          <el-input-number
            v-model="formModel.deliveryFee"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="店铺平均评分">
          <el-input-number
            v-model="formModel.averageScore"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="店铺月销量">
          <el-input-number
            v-model="formModel.monthlySales"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="店铺状态">
          <el-input-number
            v-model="formModel.shopStatus"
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
import { shopApi } from '@/api/modules/shop'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>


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
  ownerUserId: undefined,
  shopName: '',
  shopLogo: '',
  shopNotice: '',
  contactPhone: '',
  province: '',
  city: '',
  district: '',
  detailAddress: '',
  longitude: undefined,
  latitude: undefined,
  businessStartTime: null,
  businessEndTime: null,
  minimumOrderAmount: undefined,
  deliveryFee: undefined,
  averageScore: undefined,
  monthlySales: undefined,
  shopStatus: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑店铺' : '新增店铺'))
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
  formModel.ownerUserId = undefined
  formModel.shopName = ''
  formModel.shopLogo = ''
  formModel.shopNotice = ''
  formModel.contactPhone = ''
  formModel.province = ''
  formModel.city = ''
  formModel.district = ''
  formModel.detailAddress = ''
  formModel.longitude = undefined
  formModel.latitude = undefined
  formModel.businessStartTime = null
  formModel.businessEndTime = null
  formModel.minimumOrderAmount = undefined
  formModel.deliveryFee = undefined
  formModel.averageScore = undefined
  formModel.monthlySales = undefined
  formModel.shopStatus = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await shopApi.page({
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
  formModel.ownerUserId = row.ownerUserId ?? undefined
  formModel.shopName = row.shopName ?? ''
  formModel.shopLogo = row.shopLogo ?? ''
  formModel.shopNotice = row.shopNotice ?? ''
  formModel.contactPhone = row.contactPhone ?? ''
  formModel.province = row.province ?? ''
  formModel.city = row.city ?? ''
  formModel.district = row.district ?? ''
  formModel.detailAddress = row.detailAddress ?? ''
  formModel.longitude = row.longitude ?? undefined
  formModel.latitude = row.latitude ?? undefined
  formModel.businessStartTime = row.businessStartTime ?? null
  formModel.businessEndTime = row.businessEndTime ?? null
  formModel.minimumOrderAmount = row.minimumOrderAmount ?? undefined
  formModel.deliveryFee = row.deliveryFee ?? undefined
  formModel.averageScore = row.averageScore ?? undefined
  formModel.monthlySales = row.monthlySales ?? undefined
  formModel.shopStatus = row.shopStatus ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await shopApi.update(editingId.value, formModel)
    } else {
      await shopApi.create(formModel)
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
  await shopApi.remove(row.id)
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
