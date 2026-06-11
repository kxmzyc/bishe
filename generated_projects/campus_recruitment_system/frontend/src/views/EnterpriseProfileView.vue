<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>enterprise_profile</p>
        <h2>企业档案</h2>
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
        label="企业档案主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="企业主账号用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.userId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="enterpriseName"
        label="企业名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="unifiedCreditCode"
        label="统一社会信用代码"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="industry"
        label="所属行业"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="companySize"
        label="企业规模"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="province"
        label="企业所在省份"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="city"
        label="企业所在城市"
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
        <el-form-item label="企业主账号用户ID">
          <el-select
            v-model="formModel.userId"
            filterable
            clearable
            placeholder="请选择企业主账号用户ID"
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
        <el-form-item label="企业名称">
          <el-input v-model="formModel.enterpriseName" placeholder="请输入企业名称" />
        </el-form-item>
        <el-form-item label="统一社会信用代码">
          <el-input v-model="formModel.unifiedCreditCode" placeholder="请输入统一社会信用代码" />
        </el-form-item>
        <el-form-item label="所属行业">
          <el-input v-model="formModel.industry" placeholder="请输入所属行业" />
        </el-form-item>
        <el-form-item label="企业规模">
          <el-input-number
            v-model="formModel.companySize"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="企业所在省份">
          <el-input v-model="formModel.province" placeholder="请输入企业所在省份" />
        </el-form-item>
        <el-form-item label="企业所在城市">
          <el-input v-model="formModel.city" placeholder="请输入企业所在城市" />
        </el-form-item>
        <el-form-item label="企业详细办公地址">
          <el-input v-model="formModel.address" placeholder="请输入企业详细办公地址" />
        </el-form-item>
        <el-form-item label="企业官方网站地址">
          <el-input v-model="formModel.website" placeholder="请输入企业官方网站地址" />
        </el-form-item>
        <el-form-item label="企业简介">
          <el-input
            v-model="formModel.description"
            type="textarea"
            :rows="3"
            placeholder="请输入企业简介"
          />
        </el-form-item>
        <el-form-item label="审核状态">
          <el-input-number
            v-model="formModel.auditStatus"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="审核备注">
          <el-input
            v-model="formModel.auditRemark"
            type="textarea"
            :rows="3"
            placeholder="请输入审核备注"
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
import { enterpriseProfileApi } from '@/api/modules/enterprise_profile'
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
  enterpriseName: '',
  unifiedCreditCode: '',
  industry: '',
  companySize: undefined,
  province: '',
  city: '',
  address: '',
  website: '',
  description: '',
  auditStatus: undefined,
  auditRemark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑企业档案' : '新增企业档案'))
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
  formModel.enterpriseName = ''
  formModel.unifiedCreditCode = ''
  formModel.industry = ''
  formModel.companySize = undefined
  formModel.province = ''
  formModel.city = ''
  formModel.address = ''
  formModel.website = ''
  formModel.description = ''
  formModel.auditStatus = undefined
  formModel.auditRemark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await enterpriseProfileApi.page({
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
  formModel.enterpriseName = row.enterpriseName ?? ''
  formModel.unifiedCreditCode = row.unifiedCreditCode ?? ''
  formModel.industry = row.industry ?? ''
  formModel.companySize = row.companySize ?? undefined
  formModel.province = row.province ?? ''
  formModel.city = row.city ?? ''
  formModel.address = row.address ?? ''
  formModel.website = row.website ?? ''
  formModel.description = row.description ?? ''
  formModel.auditStatus = row.auditStatus ?? undefined
  formModel.auditRemark = row.auditRemark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await enterpriseProfileApi.update(editingId.value, formModel)
    } else {
      await enterpriseProfileApi.create(formModel)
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
  await enterpriseProfileApi.remove(row.id)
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
