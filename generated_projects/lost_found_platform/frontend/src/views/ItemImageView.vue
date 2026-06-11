<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>item_image</p>
        <h2>物品图片</h2>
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
        label="物品图片主键ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="businessType"
        label="图片所属业务类型"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="businessId"
        label="图片所属业务记录ID"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="imageUrl"
        label="图片访问地址"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="imageName"
        label="图片原始文件名或展示名称"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="imageSize"
        label="图片文件大小"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="sortOrder"
        label="图片排序值"
        min-width="150"
        show-overflow-tooltip
      />
      <el-table-column
        prop="isCover"
        label="是否封面图"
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
        <el-form-item label="图片所属业务类型">
          <el-input-number
            v-model="formModel.businessType"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="图片所属业务记录ID">
          <el-input-number
            v-model="formModel.businessId"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="图片访问地址">
          <el-input v-model="formModel.imageUrl" placeholder="请输入图片访问地址" />
        </el-form-item>
        <el-form-item label="图片原始文件名或展示名称">
          <el-input v-model="formModel.imageName" placeholder="请输入图片原始文件名或展示名称" />
        </el-form-item>
        <el-form-item label="图片文件大小">
          <el-input-number
            v-model="formModel.imageSize"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="图片排序值">
          <el-input-number
            v-model="formModel.sortOrder"
            :min="0"
            controls-position="right"
            class="form-control"
          />
        </el-form-item>
        <el-form-item label="是否封面图">
          <el-input-number
            v-model="formModel.isCover"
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
import { itemImageApi } from '@/api/modules/item_image'


type Row = Record<string, any>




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
  businessType: undefined,
  businessId: undefined,
  imageUrl: '',
  imageName: '',
  imageSize: undefined,
  sortOrder: undefined,
  isCover: undefined,
})

const dialogTitle = computed(() => (editingId.value ? '编辑物品图片' : '新增物品图片'))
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
  formModel.businessType = undefined
  formModel.businessId = undefined
  formModel.imageUrl = ''
  formModel.imageName = ''
  formModel.imageSize = undefined
  formModel.sortOrder = undefined
  formModel.isCover = undefined
}

async function fetchPage() {
  loading.value = true
  try {
    const response = await itemImageApi.page({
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
  formModel.businessType = row.businessType ?? undefined
  formModel.businessId = row.businessId ?? undefined
  formModel.imageUrl = row.imageUrl ?? ''
  formModel.imageName = row.imageName ?? ''
  formModel.imageSize = row.imageSize ?? undefined
  formModel.sortOrder = row.sortOrder ?? undefined
  formModel.isCover = row.isCover ?? undefined
  dialogVisible.value = true
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await itemImageApi.update(editingId.value, formModel)
    } else {
      await itemImageApi.create(formModel)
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
  await itemImageApi.remove(row.id)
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
