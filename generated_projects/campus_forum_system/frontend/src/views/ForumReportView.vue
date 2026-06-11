<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>forum_report</p>
        <h2>内容举报</h2>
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
        label="举报主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="举报人用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(campusUserOptions, row.reporterId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="targetType"
        label="举报对象类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="targetId"
        label="举报对象ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="reasonType"
        label="举报原因类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="reasonDetail"
        label="举报补充说明"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="evidenceUrl"
        label="举报证据图片或附件地址"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="处理状态" min-width="140">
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
        <el-form-item label="举报人用户ID">
          <el-select
            v-model="formModel.reporterId"
            filterable
            clearable
            placeholder="请选择举报人用户ID"
            class="form-control"
          >
            <el-option
              v-for="item in campusUserOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="举报对象类型">
          <el-input-number
            v-model="formModel.targetType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="举报对象ID">
          <el-input-number
            v-model="formModel.targetId"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="举报原因类型">
          <el-input-number
            v-model="formModel.reasonType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="举报补充说明">
          <el-input
            v-model="formModel.reasonDetail"
            type="textarea"
            :rows="3"
            placeholder="请输入举报补充说明"
          />
        </el-form-item>
        <el-form-item label="举报证据图片或附件地址">
          <el-input v-model="formModel.evidenceUrl" placeholder="请输入举报证据图片或附件地址" />
        </el-form-item>
        <el-form-item label="处理状态">
          <el-select v-model="formModel.status" placeholder="请选择处理状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="处理人用户ID">
          <el-select
            v-model="formModel.handlerId"
            filterable
            clearable
            placeholder="请选择处理人用户ID"
            class="form-control"
          >
            <el-option
              v-for="item in campusUserOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="处理时间">
          <el-date-picker
            v-model="formModel.handleTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择处理时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="处理结果说明">
          <el-input
            v-model="formModel.handleResult"
            type="textarea"
            :rows="3"
            placeholder="请输入处理结果说明"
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
import { forumReportApi } from '@/api/modules/forum_report'
import { campusUserApi } from '@/api/modules/campus_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const campusUserOptions = ref<Array<{ id: number | string; label: string }>>([])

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
  reporterId: undefined,
  targetType: undefined,
  targetId: undefined,
  reasonType: undefined,
  reasonDetail: '',
  evidenceUrl: '',
  status: '',
  handlerId: undefined,
  handleTime: null,
  handleResult: '',
})

const dialogTitle = computed(() => (editingId.value ? '编辑内容举报' : '新增内容举报'))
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

async function loadCampusUserOptions() {
  const response = await campusUserApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  campusUserOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
}

function resetForm() {
  editingId.value = undefined
  formModel.reporterId = undefined
  formModel.targetType = undefined
  formModel.targetId = undefined
  formModel.reasonType = undefined
  formModel.reasonDetail = ''
  formModel.evidenceUrl = ''
  formModel.status = ''
  formModel.handlerId = undefined
  formModel.handleTime = null
  formModel.handleResult = ''
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await forumReportApi.page({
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
  formModel.reporterId = row.reporterId ?? undefined
  formModel.targetType = row.targetType ?? undefined
  formModel.targetId = row.targetId ?? undefined
  formModel.reasonType = row.reasonType ?? undefined
  formModel.reasonDetail = row.reasonDetail ?? ''
  formModel.evidenceUrl = row.evidenceUrl ?? ''
  formModel.status = row.status ?? ''
  formModel.handlerId = row.handlerId ?? undefined
  formModel.handleTime = row.handleTime ?? null
  formModel.handleResult = row.handleResult ?? ''
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await forumReportApi.update(editingId.value, formModel)
    } else {
      await forumReportApi.create(formModel)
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
  await forumReportApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadCampusUserOptions()])
  await fetchPage()
})
</script>
