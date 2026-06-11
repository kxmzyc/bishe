<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>student_class</p>
        <h2>学生班级</h2>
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
        label="班级主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="className"
        label="班级名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="gradeYear"
        label="入学年份或年级年份"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="majorName"
        label="专业名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="collegeName"
        label="学院名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="班主任或负责教师ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(sysUserOptions, row.headTeacherId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="remark"
        label="班级备注信息"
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
        <el-form-item label="班级名称">
          <el-input v-model="formModel.className" placeholder="请输入班级名称" />
        </el-form-item>
        <el-form-item label="入学年份或年级年份">
          <el-input-number
            v-model="formModel.gradeYear"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="专业名称">
          <el-input v-model="formModel.majorName" placeholder="请输入专业名称" />
        </el-form-item>
        <el-form-item label="学院名称">
          <el-input v-model="formModel.collegeName" placeholder="请输入学院名称" />
        </el-form-item>
        <el-form-item label="班主任或负责教师ID">
          <el-select
            v-model="formModel.headTeacherId"
            filterable
            clearable
            placeholder="请选择班主任或负责教师ID"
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
        <el-form-item label="班级备注信息">
          <el-input
            v-model="formModel.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入班级备注信息"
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
import { studentClassApi } from '@/api/modules/student_class'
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
  className: '',
  gradeYear: undefined,
  majorName: '',
  collegeName: '',
  headTeacherId: undefined,
  remark: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑学生班级' : '新增学生班级'))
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
  formModel.className = ''
  formModel.gradeYear = undefined
  formModel.majorName = ''
  formModel.collegeName = ''
  formModel.headTeacherId = undefined
  formModel.remark = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await studentClassApi.page({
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
  formModel.className = row.className ?? ''
  formModel.gradeYear = row.gradeYear ?? undefined
  formModel.majorName = row.majorName ?? ''
  formModel.collegeName = row.collegeName ?? ''
  formModel.headTeacherId = row.headTeacherId ?? undefined
  formModel.remark = row.remark ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await studentClassApi.update(editingId.value, formModel)
    } else {
      await studentClassApi.create(formModel)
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
  await studentClassApi.remove(row.id)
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
