<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>forum_post</p>
        <h2>论坛帖子</h2>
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
        label="帖子主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column label="所属板块ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(forumCategoryOptions, row.categoryId) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="发帖用户ID" min-width="180">
        <template #default="{ row }">
          <span class="ref-text">{{ optionLabel(campusUserOptions, row.userId) }}</span>
        </template>
      </el-table-column>
      <el-table-column
        prop="title"
        label="帖子标题"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="summary"
        label="帖子摘要"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="content"
        label="帖子正文内容"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="coverUrl"
        label="帖子封面图片地址"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="postType"
        label="帖子类型"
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
        <el-form-item label="所属板块ID">
          <el-select
            v-model="formModel.categoryId"
            filterable
            clearable
            placeholder="请选择所属板块ID"
            class="form-control"
          >
            <el-option
              v-for="item in forumCategoryOptions"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="发帖用户ID">
          <el-select
            v-model="formModel.userId"
            filterable
            clearable
            placeholder="请选择发帖用户ID"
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
        <el-form-item label="帖子标题">
          <el-input v-model="formModel.title" placeholder="请输入帖子标题" />
        </el-form-item>
        <el-form-item label="帖子摘要">
          <el-input v-model="formModel.summary" placeholder="请输入帖子摘要" />
        </el-form-item>
        <el-form-item label="帖子正文内容">
          <el-input
            v-model="formModel.content"
            type="textarea"
            :rows="3"
            placeholder="请输入帖子正文内容"
          />
        </el-form-item>
        <el-form-item label="帖子封面图片地址">
          <el-input v-model="formModel.coverUrl" placeholder="请输入帖子封面图片地址" />
        </el-form-item>
        <el-form-item label="帖子类型">
          <el-input-number
            v-model="formModel.postType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="帖子状态">
          <el-select v-model="formModel.status" placeholder="请选择帖子状态" class="form-control">
              <el-option label="停用" :value="0" />
              <el-option label="启用" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="是否置顶">
          <el-input-number
            v-model="formModel.isTop"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="是否精华">
          <el-input-number
            v-model="formModel.isEssence"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="浏览次数">
          <el-input-number
            v-model="formModel.viewCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="评论数量">
          <el-input-number
            v-model="formModel.commentCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="点赞数量">
          <el-input-number
            v-model="formModel.likeCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="收藏数量">
          <el-input-number
            v-model="formModel.favoriteCount"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="发布时间">
          <el-date-picker
            v-model="formModel.publishTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择发布时间"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="最近回复时间">
          <el-date-picker
            v-model="formModel.lastReplyTime"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择最近回复时间"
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
import { forumPostApi } from '@/api/modules/forum_post'
import { forumCategoryApi } from '@/api/modules/forum_category'
import { campusUserApi } from '@/api/modules/campus_user'

type Row = Record<string, any>

const statusOptions: Record<number, { label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }> = {
  0: { label: "停用", type: "info" },
  1: { label: "启用", type: "success" },
}
const forumCategoryOptions = ref<Array<{ id: number | string; label: string }>>([])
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
  categoryId: undefined,
  userId: undefined,
  title: '',
  summary: '',
  content: '',
  coverUrl: '',
  postType: undefined,
  status: '',
  isTop: undefined,
  isEssence: undefined,
  viewCount: undefined,
  commentCount: undefined,
  likeCount: undefined,
  favoriteCount: undefined,
  publishTime: null,
  lastReplyTime: null,
})

const dialogTitle = computed(() => (editingId.value ? '编辑论坛帖子' : '新增论坛帖子'))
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

async function loadForumCategoryOptions() {
  const response = await forumCategoryApi.page({ current: 1, size: 100 }) as any
  const page = pagePayload(response)
  forumCategoryOptions.value = (page.records ?? []).map((item: Row) => ({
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
  formModel.categoryId = undefined
  formModel.userId = undefined
  formModel.title = ''
  formModel.summary = ''
  formModel.content = ''
  formModel.coverUrl = ''
  formModel.postType = undefined
  formModel.status = ''
  formModel.isTop = undefined
  formModel.isEssence = undefined
  formModel.viewCount = undefined
  formModel.commentCount = undefined
  formModel.likeCount = undefined
  formModel.favoriteCount = undefined
  formModel.publishTime = null
  formModel.lastReplyTime = null
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await forumPostApi.page({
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
  formModel.categoryId = row.categoryId ?? undefined
  formModel.userId = row.userId ?? undefined
  formModel.title = row.title ?? ''
  formModel.summary = row.summary ?? ''
  formModel.content = row.content ?? ''
  formModel.coverUrl = row.coverUrl ?? ''
  formModel.postType = row.postType ?? undefined
  formModel.status = row.status ?? ''
  formModel.isTop = row.isTop ?? undefined
  formModel.isEssence = row.isEssence ?? undefined
  formModel.viewCount = row.viewCount ?? undefined
  formModel.commentCount = row.commentCount ?? undefined
  formModel.likeCount = row.likeCount ?? undefined
  formModel.favoriteCount = row.favoriteCount ?? undefined
  formModel.publishTime = row.publishTime ?? null
  formModel.lastReplyTime = row.lastReplyTime ?? null
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await forumPostApi.update(editingId.value, formModel)
    } else {
      await forumPostApi.create(formModel)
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
  await forumPostApi.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}

function handleSizeChange(size: number) {
  pager.size = size
  pager.current = 1
  fetchPage()
}

onMounted(async () => {
  await Promise.all([loadForumCategoryOptions(), loadCampusUserOptions()])
  await fetchPage()
})
</script>
