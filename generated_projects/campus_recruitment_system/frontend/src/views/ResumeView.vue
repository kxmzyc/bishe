<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>resume</p>
        <h2>学生简历</h2>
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
        label="简历主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="学生档案ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(studentProfileOptions, row.studentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="resumeName"
        label="简历名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="expectedPosition"
        label="期望岗位名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="expectedCity"
        label="期望工作城市"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="expectedSalary"
        label="期望月薪"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="selfEvaluation"
        label="自我评价"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="skills"
        label="技能特长"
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
        <el-form-item label="学生档案ID">
          <el-select
            v-model="formModel.studentId"
            filterable
            clearable
            placeholder="请选择学生档案ID"
            class="form-control"
          >
            <el-option
              v-for="item in studentProfileOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="简历名称">
          <el-input v-model="formModel.resumeName" placeholder="请输入简历名称" />
        </el-form-item>
        <el-form-item label="期望岗位名称">
          <el-input v-model="formModel.expectedPosition" placeholder="请输入期望岗位名称" />
        </el-form-item>
        <el-form-item label="期望工作城市">
          <el-input v-model="formModel.expectedCity" placeholder="请输入期望工作城市" />
        </el-form-item>
        <el-form-item label="期望月薪">
          <el-input-number
            v-model="formModel.expectedSalary"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="自我评价">
          <el-input
            v-model="formModel.selfEvaluation"
            type="textarea"
            :rows="3"
            placeholder="请输入自我评价"
          />
        </el-form-item>
        <el-form-item label="技能特长">
          <el-input
            v-model="formModel.skills"
            type="textarea"
            :rows="3"
            placeholder="请输入技能特长"
          />
        </el-form-item>
        <el-form-item label="项目经历">
          <el-input
            v-model="formModel.projectExperience"
            type="textarea"
            :rows="3"
            placeholder="请输入项目经历"
          />
        </el-form-item>
        <el-form-item label="实习经历">
          <el-input
            v-model="formModel.internshipExperience"
            type="textarea"
            :rows="3"
            placeholder="请输入实习经历"
          />
        </el-form-item>
        <el-form-item label="证书信息">
          <el-input
            v-model="formModel.certificateInfo"
            type="textarea"
            :rows="3"
            placeholder="请输入证书信息"
          />
        </el-form-item>
        <el-form-item label="附件简历文件地址">
          <el-input v-model="formModel.attachmentUrl" placeholder="请输入附件简历文件地址" />
        </el-form-item>
        <el-form-item label="是否默认简历">
          <el-input-number
            v-model="formModel.isDefault"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="简历可见性">
          <el-input-number
            v-model="formModel.visibility"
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
import { resumeApi } from '@/api/modules/resume'
import { studentProfileApi } from '@/api/modules/student_profile'

type Row = Record<string, any>


const studentProfileOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  studentId: undefined,
  resumeName: '',
  expectedPosition: '',
  expectedCity: '',
  expectedSalary: undefined,
  selfEvaluation: '',
  skills: '',
  projectExperience: '',
  internshipExperience: '',
  certificateInfo: '',
  attachmentUrl: '',
  isDefault: undefined,
  visibility: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑学生简历' : '新增学生简历'))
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

async function loadStudentProfileOptions() {
  const response = await studentProfileApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  studentProfileOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.studentId = undefined
  formModel.resumeName = ''
  formModel.expectedPosition = ''
  formModel.expectedCity = ''
  formModel.expectedSalary = undefined
  formModel.selfEvaluation = ''
  formModel.skills = ''
  formModel.projectExperience = ''
  formModel.internshipExperience = ''
  formModel.certificateInfo = ''
  formModel.attachmentUrl = ''
  formModel.isDefault = undefined
  formModel.visibility = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await resumeApi.page({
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
  formModel.studentId = row.studentId ?? undefined
  formModel.resumeName = row.resumeName ?? ''
  formModel.expectedPosition = row.expectedPosition ?? ''
  formModel.expectedCity = row.expectedCity ?? ''
  formModel.expectedSalary = row.expectedSalary ?? undefined
  formModel.selfEvaluation = row.selfEvaluation ?? ''
  formModel.skills = row.skills ?? ''
  formModel.projectExperience = row.projectExperience ?? ''
  formModel.internshipExperience = row.internshipExperience ?? ''
  formModel.certificateInfo = row.certificateInfo ?? ''
  formModel.attachmentUrl = row.attachmentUrl ?? ''
  formModel.isDefault = row.isDefault ?? undefined
  formModel.visibility = row.visibility ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await resumeApi.update(editingId.value, formModel)
    } else {
      await resumeApi.create(formModel)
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
  await resumeApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadStudentProfileOptions()])
  await fetchPage()
})
</script>
