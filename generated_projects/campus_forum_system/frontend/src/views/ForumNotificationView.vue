<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>forum_notification</p>
        <h2>用户通知</h2>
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
        label="通知主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="通知接收人用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(campusUserOptions, row.receiverId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="通知触发人用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(campusUserOptions, row.senderId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="notificationType"
        label="通知类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="title"
        label="通知标题"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="content"
        label="通知内容"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="relatedType"
        label="关联业务类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="relatedId"
        label="关联业务ID"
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
        <el-form-item label="通知接收人用户ID">
          <el-select
            v-model="formModel.receiverId"
            filterable
            clearable
            placeholder="请选择通知接收人用户ID"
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
        <el-form-item label="通知触发人用户ID">
          <el-select
            v-model="formModel.senderId"
            filterable
            clearable
            placeholder="请选择通知触发人用户ID"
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
        <el-form-item label="通知类型">
          <el-input-number
            v-model="formModel.notificationType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="通知标题">
          <el-input v-model="formModel.title" placeholder="请输入通知标题" />
        </el-form-item>
        <el-form-item label="通知内容">
          <el-input
            v-model="formModel.content"
            type="textarea"
            :rows="3"
            placeholder="请输入通知内容"
          />
        </el-form-item>
        <el-form-item label="关联业务类型">
          <el-input-number
            v-model="formModel.relatedType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="关联业务ID">
          <el-input-number
            v-model="formModel.relatedId"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="是否已读">
          <el-input-number
            v-model="formModel.isRead"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="阅读时间">
          <el-date-picker
            v-model="formModel.readTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择阅读时间"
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
import { forumNotificationApi } from '@/api/modules/forum_notification'
import { campusUserApi } from '@/api/modules/campus_user'

type Row = Record<string, any>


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
  receiverId: undefined,
  senderId: undefined,
  notificationType: undefined,
  title: '',
  content: '',
  relatedType: undefined,
  relatedId: undefined,
  isRead: undefined,
  readTime: null,
})

const dialogTitle = computed(() => (editingId.value ? '编辑用户通知' : '新增用户通知'))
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
  formModel.receiverId = undefined
  formModel.senderId = undefined
  formModel.notificationType = undefined
  formModel.title = ''
  formModel.content = ''
  formModel.relatedType = undefined
  formModel.relatedId = undefined
  formModel.isRead = undefined
  formModel.readTime = null
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await forumNotificationApi.page({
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
  formModel.receiverId = row.receiverId ?? undefined
  formModel.senderId = row.senderId ?? undefined
  formModel.notificationType = row.notificationType ?? undefined
  formModel.title = row.title ?? ''
  formModel.content = row.content ?? ''
  formModel.relatedType = row.relatedType ?? undefined
  formModel.relatedId = row.relatedId ?? undefined
  formModel.isRead = row.isRead ?? undefined
  formModel.readTime = row.readTime ?? null
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await forumNotificationApi.update(editingId.value, formModel)
    } else {
      await forumNotificationApi.create(formModel)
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
  await forumNotificationApi.remove(row.id)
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
