<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>student</p>
        <h2>学生信息</h2>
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
        label="主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="studentNo"
        label="学号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="name"
        label="学生姓名"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="性别" min-width="140">
        <template #default="{ row }">
          <el-tag :type="genderOptions[row.gender]?.type || 'info'" effect="plain">
            {{ genderOptions[row.gender]?.label ?? row.gender ?? '-' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        prop="idCardNo"
        label="身份证号"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="phone"
        label="学生联系电话"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="college"
        label="学院名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="major"
        label="专业名称"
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
        <el-form-item label="学号">
          <el-input v-model="formModel.studentNo" placeholder="请输入学号" />
        </el-form-item>
        <el-form-item label="学生姓名">
          <el-input v-model="formModel.name" placeholder="请输入学生姓名" />
        </el-form-item>
        <el-form-item label="性别">
          <el-select v-model="formModel.gender" placeholder="请选择性别" class="form-control">
              <el-option label="未知" :value="0" />
              <el-option label="男" :value="1" />
              <el-option label="女" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="身份证号">
          <el-input v-model="formModel.idCardNo" placeholder="请输入身份证号" />
        </el-form-item>
        <el-form-item label="学生联系电话">
          <el-input v-model="formModel.phone" placeholder="请输入学生联系电话" />
        </el-form-item>
        <el-form-item label="学院名称">
          <el-input v-model="formModel.college" placeholder="请输入学院名称" />
        </el-form-item>
        <el-form-item label="专业名称">
          <el-input v-model="formModel.major" placeholder="请输入专业名称" />
        </el-form-item>
        <el-form-item label="班级名称">
          <el-input v-model="formModel.className" placeholder="请输入班级名称" />
        </el-form-item>
        <el-form-item label="入学年份">
          <el-input-number
            v-model="formModel.gradeYear"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="学生状态">
          <el-select v-model="formModel.status" placeholder="请选择学生状态" class="form-control">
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
import { studentApi } from '@/api/modules/student'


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
  studentNo: '',
  name: '',
  gender: '',
  idCardNo: '',
  phone: '',
  college: '',
  major: '',
  className: '',
  gradeYear: undefined,
  status: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑学生信息' : '新增学生信息'))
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
  formModel.studentNo = ''
  formModel.name = ''
  formModel.gender = ''
  formModel.idCardNo = ''
  formModel.phone = ''
  formModel.college = ''
  formModel.major = ''
  formModel.className = ''
  formModel.gradeYear = undefined
  formModel.status = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await studentApi.page({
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
  formModel.studentNo = row.studentNo ?? ''
  formModel.name = row.name ?? ''
  formModel.gender = row.gender ?? ''
  formModel.idCardNo = row.idCardNo ?? ''
  formModel.phone = row.phone ?? ''
  formModel.college = row.college ?? ''
  formModel.major = row.major ?? ''
  formModel.className = row.className ?? ''
  formModel.gradeYear = row.gradeYear ?? undefined
  formModel.status = row.status ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await studentApi.update(editingId.value, formModel)
    } else {
      await studentApi.create(formModel)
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
  await studentApi.remove(row.id)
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
