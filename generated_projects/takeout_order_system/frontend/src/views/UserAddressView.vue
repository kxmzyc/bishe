<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>user_address</p>
        <h2>用户收货地址</h2>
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
        label="收货地址主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="所属用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.userId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="receiverName"
        label="收货人姓名"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="receiverPhone"
        label="收货人手机号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="province"
        label="省份名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="city"
        label="城市名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="district"
        label="区县名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="detailAddress"
        label="详细地址"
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
        <el-form-item label="所属用户ID">
          <el-select
            v-model="formModel.userId"
            filterable
            clearable
            placeholder="请选择所属用户ID"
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
        <el-form-item label="收货人姓名">
          <el-input v-model="formModel.receiverName" placeholder="请输入收货人姓名" />
        </el-form-item>
        <el-form-item label="收货人手机号">
          <el-input v-model="formModel.receiverPhone" placeholder="请输入收货人手机号" />
        </el-form-item>
        <el-form-item label="省份名称">
          <el-input v-model="formModel.province" placeholder="请输入省份名称" />
        </el-form-item>
        <el-form-item label="城市名称">
          <el-input v-model="formModel.city" placeholder="请输入城市名称" />
        </el-form-item>
        <el-form-item label="区县名称">
          <el-input v-model="formModel.district" placeholder="请输入区县名称" />
        </el-form-item>
        <el-form-item label="详细地址">
          <el-input v-model="formModel.detailAddress" placeholder="请输入详细地址" />
        </el-form-item>
        <el-form-item label="地址经度">
          <el-input-number
            v-model="formModel.longitude"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="地址纬度">
          <el-input-number
            v-model="formModel.latitude"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="是否默认地址">
          <el-input-number
            v-model="formModel.isDefault"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="地址标签">
          <el-input v-model="formModel.addressTag" placeholder="请输入地址标签" />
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
import { userAddressApi } from '@/api/modules/user_address'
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
  userId: undefined,
  receiverName: '',
  receiverPhone: '',
  province: '',
  city: '',
  district: '',
  detailAddress: '',
  longitude: undefined,
  latitude: undefined,
  isDefault: undefined,
  addressTag: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑用户收货地址' : '新增用户收货地址'))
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
  formModel.userId = undefined
  formModel.receiverName = ''
  formModel.receiverPhone = ''
  formModel.province = ''
  formModel.city = ''
  formModel.district = ''
  formModel.detailAddress = ''
  formModel.longitude = undefined
  formModel.latitude = undefined
  formModel.isDefault = undefined
  formModel.addressTag = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await userAddressApi.page({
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
  formModel.receiverName = row.receiverName ?? ''
  formModel.receiverPhone = row.receiverPhone ?? ''
  formModel.province = row.province ?? ''
  formModel.city = row.city ?? ''
  formModel.district = row.district ?? ''
  formModel.detailAddress = row.detailAddress ?? ''
  formModel.longitude = row.longitude ?? undefined
  formModel.latitude = row.latitude ?? undefined
  formModel.isDefault = row.isDefault ?? undefined
  formModel.addressTag = row.addressTag ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await userAddressApi.update(editingId.value, formModel)
    } else {
      await userAddressApi.create(formModel)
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
  await userAddressApi.remove(row.id)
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
