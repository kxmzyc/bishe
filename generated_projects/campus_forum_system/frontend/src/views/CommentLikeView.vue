<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>comment_like</p>
        <h2>评论点赞</h2>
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
        label="评论点赞主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="被点赞评论ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(forumCommentOptions, row.commentId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="点赞用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(campusUserOptions, row.userId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="likeTime"
        label="点赞时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="createTime"
        label="创建时间"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="updateTime"
        label="更新时间"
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
        <el-form-item label="被点赞评论ID">
          <el-select
            v-model="formModel.commentId"
            filterable
            clearable
            placeholder="请选择被点赞评论ID"
            class="form-control"
          >
            <el-option
              v-for="item in forumCommentOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="点赞用户ID">
          <el-select
            v-model="formModel.userId"
            filterable
            clearable
            placeholder="请选择点赞用户ID"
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
        <el-form-item label="点赞时间">
          <el-date-picker
            v-model="formModel.likeTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择点赞时间"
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
import { commentLikeApi } from '@/api/modules/comment_like'
import { forumCommentApi } from '@/api/modules/forum_comment'
import { campusUserApi } from '@/api/modules/campus_user'

type Row = Record<string, any>


const forumCommentOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  commentId: undefined,
  userId: undefined,
  likeTime: null,
})

const dialogTitle = computed(() => (editingId.value ? '编辑评论点赞' : '新增评论点赞'))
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

async function loadForumCommentOptions() {
  const response = await forumCommentApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  forumCommentOptions.value = (page.records ?? []).map((item: Row) => ({
    id: item.id,
    label: item.id ? `${item.id}` : `记录#${item.id}`,
  }))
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
  formModel.commentId = undefined
  formModel.userId = undefined
  formModel.likeTime = null
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await commentLikeApi.page({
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
  formModel.commentId = row.commentId ?? undefined
  formModel.userId = row.userId ?? undefined
  formModel.likeTime = row.likeTime ?? null
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await commentLikeApi.update(editingId.value, formModel)
    } else {
      await commentLikeApi.create(formModel)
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
  await commentLikeApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadForumCommentOptions(), loadCampusUserOptions()])
  await fetchPage()
})
</script>
