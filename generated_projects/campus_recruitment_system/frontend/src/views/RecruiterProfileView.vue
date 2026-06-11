<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>recruiter_profile</p>
        <h2>企业招聘人员</h2>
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
        label="招聘人员档案主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="招聘人员用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.userId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="所属企业ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(enterpriseProfileOptions, row.enterpriseId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="positionTitle"
        label="招聘人员职务"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="contactName"
        label="招聘联系人姓名"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="contactMobile"
        label="招聘联系人手机号码"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="contactEmail"
        label="招聘联系人邮箱"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="isPrimaryContact"
        label="是否为企业主联系人"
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
        <el-form-item label="招聘人员用户ID">
          <el-select
            v-model="formModel.userId"
            filterable
            clearable
            placeholder="请选择招聘人员用户ID"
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
        <el-form-item label="所属企业ID">
          <el-select
            v-model="formModel.enterpriseId"
            filterable
            clearable
            placeholder="请选择所属企业ID"
            class="form-control"
          >
            <el-option
              v-for="item in enterpriseProfileOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="招聘人员职务">
          <el-input v-model="formModel.positionTitle" placeholder="请输入招聘人员职务" />
        </el-form-item>
        <el-form-item label="招聘联系人姓名">
          <el-input v-model="formModel.contactName" placeholder="请输入招聘联系人姓名" />
        </el-form-item>
        <el-form-item label="招聘联系人手机号码">
          <el-input v-model="formModel.contactMobile" placeholder="请输入招聘联系人手机号码" />
        </el-form-item>
        <el-form-item label="招聘联系人邮箱">
          <el-input v-model="formModel.contactEmail" placeholder="请输入招聘联系人邮箱" />
        </el-form-item>
        <el-form-item label="是否为企业主联系人">
          <el-input-number
            v-model="formModel.isPrimaryContact"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="招聘人员状态">
          <el-select v-model="formModel.status" placeholder="请选择招聘人员状态" class="form-control">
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
import { recruiterProfileApi } from '@/api/modules/recruiter_profile'
import { sysUserApi } from '@/api/modules/sys_user'
import { enterpriseProfileApi } from '@/api/modules/enterprise_profile'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const sysUserOptions = ref<Array<{ id: number | string; label: string }>>([])
const enterpriseProfileOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  enterpriseId: undefined,
  positionTitle: '',
  contactName: '',
  contactMobile: '',
  contactEmail: '',
  isPrimaryContact: undefined,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑企业招聘人员' : '新增企业招聘人员'))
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

async function loadEnterpriseProfileOptions() {
  const response = await enterpriseProfileApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  enterpriseProfileOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.userId = undefined
  formModel.enterpriseId = undefined
  formModel.positionTitle = ''
  formModel.contactName = ''
  formModel.contactMobile = ''
  formModel.contactEmail = ''
  formModel.isPrimaryContact = undefined
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await recruiterProfileApi.page({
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
  formModel.enterpriseId = row.enterpriseId ?? undefined
  formModel.positionTitle = row.positionTitle ?? ''
  formModel.contactName = row.contactName ?? ''
  formModel.contactMobile = row.contactMobile ?? ''
  formModel.contactEmail = row.contactEmail ?? ''
  formModel.isPrimaryContact = row.isPrimaryContact ?? undefined
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await recruiterProfileApi.update(editingId.value, formModel)
    } else {
      await recruiterProfileApi.create(formModel)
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
  await recruiterProfileApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadSysUserOptions(), loadEnterpriseProfileOptions()])
  await fetchPage()
})
</script>
