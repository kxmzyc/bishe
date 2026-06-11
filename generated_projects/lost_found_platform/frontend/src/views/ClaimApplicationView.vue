<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>claim_application</p>
        <h2>认领申请</h2>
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
        label="认领申请主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="被认领的拾物信息ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(foundItemOptions, row.foundItemId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="申请认领的用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.applicantId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="处理认领申请的发布人或管理员用户" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.handlerId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="claimReason"
        label="认领理由"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="proofDescription"
        label="证明信息"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="contactPhone"
        label="申请人联系电话"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="申请状态" min-width="140">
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
        <el-form-item label="被认领的拾物信息ID">
          <el-select
            v-model="formModel.foundItemId"
            filterable
            clearable
            placeholder="请选择被认领的拾物信息ID"
            class="form-control"
          >
            <el-option
              v-for="item in foundItemOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="申请认领的用户ID">
          <el-select
            v-model="formModel.applicantId"
            filterable
            clearable
            placeholder="请选择申请认领的用户ID"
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
        <el-form-item label="处理认领申请的发布人或管理员用户">
          <el-select
            v-model="formModel.handlerId"
            filterable
            clearable
            placeholder="请选择处理认领申请的发布人或管理员用户"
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
        <el-form-item label="认领理由">
          <el-input
            v-model="formModel.claimReason"
            type="textarea"
            :rows="3"
            placeholder="请输入认领理由"
          />
        </el-form-item>
        <el-form-item label="证明信息">
          <el-input
            v-model="formModel.proofDescription"
            type="textarea"
            :rows="3"
            placeholder="请输入证明信息"
          />
        </el-form-item>
        <el-form-item label="申请人联系电话">
          <el-input v-model="formModel.contactPhone" placeholder="请输入申请人联系电话" />
        </el-form-item>
        <el-form-item label="申请状态">
          <el-select v-model="formModel.status" placeholder="请选择申请状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="审核处理备注">
          <el-input
            v-model="formModel.handleRemark"
            type="textarea"
            :rows="3"
            placeholder="请输入审核处理备注"
          />
        </el-form-item>
        <el-form-item label="审核处理时间">
          <el-date-picker
            v-model="formModel.handleTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择审核处理时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="物品实际归还时间">
          <el-date-picker
            v-model="formModel.returnTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择物品实际归还时间"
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
import { claimApplicationApi } from '@/api/modules/claim_application'
import { foundItemApi } from '@/api/modules/found_item'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const foundItemOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  foundItemId: undefined,
  applicantId: undefined,
  handlerId: undefined,
  claimReason: '',
  proofDescription: '',
  contactPhone: '',
  status: '',
  handleRemark: '',
  handleTime: null,
  returnTime: null,
})

const dialogTitle = computed(() => (editingId.value ? '编辑认领申请' : '新增认领申请'))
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

async function loadFoundItemOptions() {
  const response = await foundItemApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  foundItemOptions.value = (page.records ?? []).map((item: Row) => ({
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

function resetForm() {
  editingId.value = undefined
  formModel.foundItemId = undefined
  formModel.applicantId = undefined
  formModel.handlerId = undefined
  formModel.claimReason = ''
  formModel.proofDescription = ''
  formModel.contactPhone = ''
  formModel.status = ''
  formModel.handleRemark = ''
  formModel.handleTime = null
  formModel.returnTime = null
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await claimApplicationApi.page({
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
  formModel.foundItemId = row.foundItemId ?? undefined
  formModel.applicantId = row.applicantId ?? undefined
  formModel.handlerId = row.handlerId ?? undefined
  formModel.claimReason = row.claimReason ?? ''
  formModel.proofDescription = row.proofDescription ?? ''
  formModel.contactPhone = row.contactPhone ?? ''
  formModel.status = row.status ?? ''
  formModel.handleRemark = row.handleRemark ?? ''
  formModel.handleTime = row.handleTime ?? null
  formModel.returnTime = row.returnTime ?? null
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await claimApplicationApi.update(editingId.value, formModel)
    } else {
      await claimApplicationApi.create(formModel)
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
  await claimApplicationApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadFoundItemOptions(), loadSysUserOptions()])
  await fetchPage()
})
</script>
