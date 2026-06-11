<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>campus_user</p>
        <h2>校园论坛用户</h2>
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
        label="用户主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="username"
        label="登录用户名"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="passwordHash"
        label="用户密码加密后的哈希值"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="nickname"
        label="用户昵称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="avatarUrl"
        label="用户头像图片访问地址"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="email"
        label="用户邮箱"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="mobile"
        label="用户手机号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="studentNo"
        label="学生学号或教职工工号"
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
        <el-form-item label="登录用户名">
          <el-input v-model="formModel.username" placeholder="请输入登录用户名" />
        </el-form-item>
        <el-form-item label="用户密码加密后的哈希值">
          <el-input
            v-model="formModel.passwordHash"
            type="password"
            show-password
            placeholder="请输入用户密码加密后的哈希值"
          />
        </el-form-item>
        <el-form-item label="用户昵称">
          <el-input v-model="formModel.nickname" placeholder="请输入用户昵称" />
        </el-form-item>
        <el-form-item label="用户头像图片访问地址">
          <el-input v-model="formModel.avatarUrl" placeholder="请输入用户头像图片访问地址" />
        </el-form-item>
        <el-form-item label="用户邮箱">
          <el-input v-model="formModel.email" placeholder="请输入用户邮箱" />
        </el-form-item>
        <el-form-item label="用户手机号">
          <el-input v-model="formModel.mobile" placeholder="请输入用户手机号" />
        </el-form-item>
        <el-form-item label="学生学号或教职工工号">
          <el-input v-model="formModel.studentNo" placeholder="请输入学生学号或教职工工号" />
        </el-form-item>
        <el-form-item label="真实姓名">
          <el-input v-model="formModel.realName" placeholder="请输入真实姓名" />
        </el-form-item>
        <el-form-item label="性别">
          <el-select v-model="formModel.gender" placeholder="请选择性别" class="form-control">
              <el-option label="未知" :value="0" />
              <el-option label="男" :value="1" />
              <el-option label="女" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="用户类型">
          <el-input-number
            v-model="formModel.userType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="账号状态">
          <el-select v-model="formModel.status" placeholder="请选择账号状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="个人简介">
          <el-input v-model="formModel.bio" placeholder="请输入个人简介" />
        </el-form-item>
        <el-form-item label="最近一次登录时间">
          <el-date-picker
            v-model="formModel.lastLoginTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择最近一次登录时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="最近一次登录IP地址">
          <el-input v-model="formModel.lastLoginIp" placeholder="请输入最近一次登录IP地址" />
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
import { campusUserApi } from '@/api/modules/campus_user'


type Row = Record<string, any>

const genderOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "未知", type: "info" },
  1: { label: "男", type: "primary" },
  2: { label: "女", type: "danger" },
}

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}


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
  username: '',
  passwordHash: '',
  nickname: '',
  avatarUrl: '',
  email: '',
  mobile: '',
  studentNo: '',
  realName: '',
  gender: '',
  userType: undefined,
  status: '',
  bio: '',
  lastLoginTime: null,
  lastLoginIp: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑校园论坛用户' : '新增校园论坛用户'))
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



function resetForm() {
  editingId.value = undefined
  formModel.username = ''
  formModel.passwordHash = ''
  formModel.nickname = ''
  formModel.avatarUrl = ''
  formModel.email = ''
  formModel.mobile = ''
  formModel.studentNo = ''
  formModel.realName = ''
  formModel.gender = ''
  formModel.userType = undefined
  formModel.status = ''
  formModel.bio = ''
  formModel.lastLoginTime = null
  formModel.lastLoginIp = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await campusUserApi.page({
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
  formModel.username = row.username ?? ''
  formModel.passwordHash = row.passwordHash ?? ''
  formModel.nickname = row.nickname ?? ''
  formModel.avatarUrl = row.avatarUrl ?? ''
  formModel.email = row.email ?? ''
  formModel.mobile = row.mobile ?? ''
  formModel.studentNo = row.studentNo ?? ''
  formModel.realName = row.realName ?? ''
  formModel.gender = row.gender ?? ''
  formModel.userType = row.userType ?? undefined
  formModel.status = row.status ?? ''
  formModel.bio = row.bio ?? ''
  formModel.lastLoginTime = row.lastLoginTime ?? null
  formModel.lastLoginIp = row.lastLoginIp ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await campusUserApi.update(editingId.value, formModel)
    } else {
      await campusUserApi.create(formModel)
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
  await campusUserApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {

  await fetchPage()
})
</script>
