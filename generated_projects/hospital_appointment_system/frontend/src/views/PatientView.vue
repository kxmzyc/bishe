<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>patient</p>
        <h2>患者档案</h2>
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
        label="患者主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="关联系统用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.userId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="patientNo"
        label="患者编号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="name"
        label="患者姓名"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="患者性别" min-width="140">
        <template #default="{ row }">
          <el-tag :type="genderOptions[row.gender]?.type || 'info'" effect="plain">
            {{ genderOptions[row.gender]?.label ?? row.gender ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        prop="birthDate"
        label="出生日期"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="idCard"
        label="身份证号码"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="phone"
        label="患者联系电话"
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
        <el-form-item label="关联系统用户ID">
          <el-select
            v-model="formModel.userId"
            filterable
            clearable
            placeholder="请选择关联系统用户ID"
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
        <el-form-item label="患者编号">
          <el-input v-model="formModel.patientNo" placeholder="请输入患者编号" />
        </el-form-item>
        <el-form-item label="患者姓名">
          <el-input v-model="formModel.name" placeholder="请输入患者姓名" />
        </el-form-item>
        <el-form-item label="患者性别">
          <el-select v-model="formModel.gender" placeholder="请选择患者性别" class="form-control">
              <el-option label="未知" :value="0" />
              <el-option label="男" :value="1" />
              <el-option label="女" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="出生日期">
          <el-date-picker
            v-model="formModel.birthDate"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择出生日期"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="身份证号码">
          <el-input v-model="formModel.idCard" placeholder="请输入身份证号码" />
        </el-form-item>
        <el-form-item label="患者联系电话">
          <el-input v-model="formModel.phone" placeholder="请输入患者联系电话" />
        </el-form-item>
        <el-form-item label="患者联系地址">
          <el-input v-model="formModel.address" placeholder="请输入患者联系地址" />
        </el-form-item>
        <el-form-item label="紧急联系人姓名">
          <el-input v-model="formModel.emergencyContact" placeholder="请输入紧急联系人姓名" />
        </el-form-item>
        <el-form-item label="紧急联系人电话">
          <el-input v-model="formModel.emergencyPhone" placeholder="请输入紧急联系人电话" />
        </el-form-item>
        <el-form-item label="过敏史说明">
          <el-input
            v-model="formModel.allergyHistory"
            type="textarea"
            :rows="3"
            placeholder="请输入过敏史说明"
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
import { patientApi } from '@/api/modules/patient'
import { sysUserApi } from '@/api/modules/sys_user'

type Row = Record<string, any>

const genderOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "未知", type: "info" },
  1: { label: "男", type: "primary" },
  2: { label: "女", type: "danger" },
}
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
  patientNo: '',
  name: '',
  gender: '',
  birthDate: null,
  idCard: '',
  phone: '',
  address: '',
  emergencyContact: '',
  emergencyPhone: '',
  allergyHistory: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑患者档案' : '新增患者档案'))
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
  formModel.patientNo = ''
  formModel.name = ''
  formModel.gender = ''
  formModel.birthDate = null
  formModel.idCard = ''
  formModel.phone = ''
  formModel.address = ''
  formModel.emergencyContact = ''
  formModel.emergencyPhone = ''
  formModel.allergyHistory = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await patientApi.page({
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
  formModel.patientNo = row.patientNo ?? ''
  formModel.name = row.name ?? ''
  formModel.gender = row.gender ?? ''
  formModel.birthDate = row.birthDate ?? null
  formModel.idCard = row.idCard ?? ''
  formModel.phone = row.phone ?? ''
  formModel.address = row.address ?? ''
  formModel.emergencyContact = row.emergencyContact ?? ''
  formModel.emergencyPhone = row.emergencyPhone ?? ''
  formModel.allergyHistory = row.allergyHistory ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await patientApi.update(editingId.value, formModel)
    } else {
      await patientApi.create(formModel)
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
  await patientApi.remove(row.id)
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
