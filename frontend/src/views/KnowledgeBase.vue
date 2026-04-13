<template>
  <div class="knowledge-page page-wrapper">
    <!-- 品牌和车型管理 -->
    <el-card shadow="hover" class="knowledge-card">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span class="card-title"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px"><path d="M5 17H4C2.9 17 2 16.1 2 15V5C2 3.9 2.9 3 4 3H15C16.1 3 17 3.9 17 5V15C17 16.1 16.1 17 15 17H13L7 22V17H5Z"/></svg> 车型管理</span>
          <el-button type="primary" size="small" @click="showModelDialog()">新增车型</el-button>
        </div>
      </template>

      <!-- 筛选查询组件 -->
      <div class="filter-bar">
        <el-input
          v-model="filters.seriesName"
          placeholder="搜索车系名称"
          clearable
          style="width: 200px"
          @clear="fetchModels"
          @keyup.enter="fetchModels"
        >
          <template #prefix><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg></template>
        </el-input>
        <el-select
          v-model="filters.brandId"
          placeholder="选择品牌"
          clearable
          style="width: 150px"
          @change="fetchModels"
        >
          <el-option v-for="b in brands" :key="b.id" :label="b.name" :value="b.id" />
        </el-select>
        <el-select
          v-model="filters.category"
          placeholder="选择类型"
          clearable
          style="width: 120px"
          @change="fetchModels"
        >
          <el-option label="SUV" value="SUV" />
          <el-option label="轿车" value="SEDAN" />
          <el-option label="MPV" value="MPV" />
          <el-option label="纯电" value="EV" />
          <el-option label="插混" value="PHEV" />
        </el-select>
        <el-input-number
          v-model="filters.priceMin"
          placeholder="最低价"
          :precision="0"
          :min="0"
          style="width: 120px"
          @change="fetchModels"
        />
        <span style="margin: 0 8px; color: #909399">-</span>
        <el-input-number
          v-model="filters.priceMax"
          placeholder="最高价"
          :precision="0"
          :min="0"
          style="width: 120px"
          @change="fetchModels"
        />
        <el-button type="primary" @click="fetchModels">查询</el-button>
        <el-button @click="resetFilters">重置</el-button>
      </div>

      <el-table :data="carModels" v-loading="loadingModels" stripe size="small">
        <el-table-column prop="series_name" label="车系" width="120" />
        <el-table-column prop="model_name" label="车型名称" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.series_name && row.model_name">{{ row.series_name }} {{ row.model_name }}</span>
            <span v-else>{{ row.model_name || row.series_name }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="brand.name" label="品牌" width="100" />
        <el-table-column prop="price_range" label="价格 (万)" width="120">
          <template #default="{ row }">
            {{ (row.price_min / 10000).toFixed(2) }}-{{ (row.price_max / 10000).toFixed(2) }}万
          </template>
        </el-table-column>
        <el-table-column prop="category" label="类型" width="80" />
        <el-table-column label="操作" width="220" fixed="right" align="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="showPointManagerDialog(row)">查看卖点</el-button>
            <el-button text type="warning" size="small" @click="showModelDialog(row)">编辑</el-button>
            <el-popconfirm title="确定删除？" @confirm="deleteModel(row)">
              <template #reference><el-button text type="danger" size="small">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          small
          v-model:current-page="modelPage"
          :total="modelTotal"
          :page-size="10"
          layout="total, prev, pager, next"
          @current-change="fetchModels"
        />
      </div>
    </el-card>

    <!-- 车型对话框 -->
    <el-dialog v-model="modelDialogVisible" :title="editingModel ? '编辑车型' : '新增车型'" width="550px">
      <el-form :model="modelForm" label-width="100px">
        <el-form-item label="品牌">
          <el-select v-model="modelForm.brand_id" placeholder="选择品牌" style="width: 100%">
            <el-option v-for="b in brands" :key="b.id" :label="b.name" :value="b.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="车系名称">
          <el-input v-model="modelForm.series_name" placeholder="如：M8、GS8" />
        </el-form-item>
        <el-form-item label="车型全称">
          <el-input v-model="modelForm.model_name" placeholder="完整车型名称" />
        </el-form-item>
        <el-form-item label="价格区间">
          <el-input-number v-model="modelForm.price_min" :precision="2" :min="0" placeholder="最低价" /> 万 -
          <el-input-number v-model="modelForm.price_max" :precision="2" :min="0" placeholder="最高价" /> 万
        </el-form-item>
        <el-form-item label="车型类别">
          <el-select v-model="modelForm.category" placeholder="选择类型" style="width: 100%">
            <el-option label="SUV" value="SUV" />
            <el-option label="轿车" value="SEDAN" />
            <el-option label="MPV" value="MPV" />
            <el-option label="纯电" value="EV" />
            <el-option label="插混" value="PHEV" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="modelDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveModel">保存</el-button>
      </template>
    </el-dialog>

    <!-- 卖点对话框 -->
    <el-dialog v-model="pointDialogVisible" title="添加卖点" width="550px">
      <el-form :model="pointForm" label-width="90px">
        <el-form-item label="分类">
          <el-select v-model="pointForm.category" style="width: 100%">
            <el-option label="外观" value="外观" />
            <el-option label="内饰" value="内饰" />
            <el-option label="动力" value="动力" />
            <el-option label="智能" value="智能" />
            <el-option label="安全" value="安全" />
            <el-option label="舒适" value="舒适" />
            <el-option label="空间" value="空间" />
          </el-select>
        </el-form-item>
        <el-form-item label="标题"><el-input v-model="pointForm.title" placeholder="卖点标题" /></el-form-item>
        <el-form-item label="详细描述"><el-input v-model="pointForm.content" type="textarea" :rows="4" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="pointDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="savePoint">保存</el-button>
      </template>
    </el-dialog>

    <!-- 优惠对话框 -->
    <el-dialog v-model="promoDialogVisible" title="添加优惠" width="550px">
      <el-form :model="promoForm" label-width="90px">
        <el-form-item label="优惠类型">
          <el-select v-model="promoForm.promo_type" style="width: 100%">
            <el-option label="价格直降" value="PRICE_OFF" />
            <el-option label="置换补贴" value="SUBSIDY" />
            <el-option label="分期优惠" value="INSTALLMENT" />
            <el-option label="赠品" value="GIFT" />
            <el-option label="限时活动" value="LIMITED" />
          </el-select>
        </el-form-item>
        <el-form-item label="标题"><el-input v-model="promoForm.title" /></el-form-item>
        <el-form-item label="详情"><el-input v-model="promoForm.content" type="textarea" :rows="4" /></el-form-item>
        <el-form-item label="优惠金额"><el-input-number v-model="promoForm.discount_amount" :precision="2" /> 元</el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="promoDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="savePromo">保存</el-button>
      </template>
    </el-dialog>

    <!-- 卖点与优惠管理对话框 -->
    <el-dialog v-model="pointManagerDialogVisible" title="管理卖点与优惠" width="900px" destroy-on-close>
      <el-tabs v-model="managerActiveTab">
        <el-tab-pane label="核心卖点" name="points">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <span style="font-size: 14px; color: #606266;">{{ selectedModelName }} 的卖点</span>
            <el-button type="primary" size="small" @click="showPointDialog()">+ 添加卖点</el-button>
          </div>
          <el-table :data="sellingPoints" stripe size="small">
            <el-table-column prop="category" label="分类" width="90" />
            <el-table-column prop="title" label="标题" show-overflow-tooltip />
            <el-table-column prop="content" label="内容" show-overflow-tooltip />
            <el-table-column label="操作" width="70">
              <template #default="{ row }">
                <el-popconfirm title="确定删除？" @confirm="deletePoint(row)">
                  <template #reference><el-button text type="danger" size="small">删</el-button></template>
                </el-popconfirm>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="优惠政策" name="promotions">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <span style="font-size: 14px; color: #606266;">当前有效优惠</span>
            <el-button type="success" size="small" @click="showPromoDialog()">+ 添加优惠</el-button>
          </div>
          <el-table :data="promotions" stripe size="small">
            <el-table-column prop="promo_type" label="类型" width="100">
              <template #default="{ row }">
                <el-tag size="small" :type="promoTypeMap[row.promo_type] || ''">{{ row.promo_type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="title" label="标题" show-overflow-tooltip />
            <el-table-column prop="content" label="详情" show-overflow-tooltip />
            <el-table-column prop="is_active" label="状态" width="70" align="center">
              <template #default="{ row }">
                <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
                  {{ row.is_active ? '生效' : '失效' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="70">
              <template #default="{ row }">
                <el-popconfirm title="确定删除？" @confirm="deletePromo(row)">
                  <template #reference><el-button text type="danger" size="small">删</el-button></template>
                </el-popconfirm>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import api from '@/api'
import { ElMessage } from 'element-plus'

const loadingModels = ref(false)
const brands = ref<any[]>([])
const carModels = ref<any[]>([])
const modelPage = ref(1)
const modelTotal = ref(0)
const filters = reactive({
  seriesName: '',
  brandId: null,
  category: '',
  priceMin: null,
  priceMax: null
})

const selectedModelId = ref<number | null>(null)
const selectedModelName = ref('')
const activeTab = ref('points')
const managerActiveTab = ref('points')
const sellingPoints = ref<any[]>([])
const promotions = ref<any[]>([])

const promoTypeMap: Record<string, string> = {
  PRICE_OFF: 'danger',
  SUBSIDY: '',
  INSTALLMENT: 'warning',
  GIFT: 'success',
  LIMITED: ''
}

// 对话框状态
const modelDialogVisible = ref(false)
const pointDialogVisible = ref(false)
const promoDialogVisible = ref(false)
const pointManagerDialogVisible = ref(false)
const editingModel = ref<any>(null)

const modelForm = reactive({
  brand_id: null as number | null,
  series_name: '',
  model_name: '',
  price_min: undefined as number | undefined,
  price_max: undefined as number | undefined,
  category: '' as string
})

const pointForm = reactive({
  category: '',
  title: '',
  content: ''
})

const promoForm = reactive({
  promo_type: '',
  title: '',
  content: '',
  discount_amount: undefined as number | undefined
})

onMounted(async () => {
  await Promise.all([fetchBrands(), fetchModels()])
})

async function fetchBrands() {
  const res = await api.get('/knowledge/brands')
  brands.value = res.data
}

async function fetchModels() {
  loadingModels.value = true
  try {
    const params: any = {
      page: modelPage.value,
      page_size: 10
    }
    if (filters.seriesName) params.series_name = filters.seriesName
    if (filters.brandId) params.brand_id = filters.brandId
    if (filters.category) params.category = filters.category
    if (filters.priceMin) params.price_min = filters.priceMin
    if (filters.priceMax) params.price_max = filters.priceMax
    const res = await api.get('/knowledge/models', { params })
    const data = res.data.data || res.data
    carModels.value = data.items || data.list || []
    modelTotal.value = data.total || 0
  } catch (e: any) {
    console.error('加载车型失败:', e)
    ElMessage.error(e.response?.data?.detail || e.message || '加载失败')
  } finally {
    loadingModels.value = false
  }
}

function resetFilters() {
  filters.seriesName = ''
  filters.brandId = null
  filters.category = ''
  filters.priceMin = null
  filters.priceMax = null
  modelPage.value = 1
  fetchModels()
}

function selectModel(model: any) {
  selectedModelId.value = model.id
  selectedModelName.value = model.model_name || model.series_name || '未知车型'
}

async function fetchSellingPoints() {
  if (!selectedModelId.value) return
  const res = await api.get(`/knowledge/models/${selectedModelId.value}/selling-points`)
  sellingPoints.value = res.data
}

async function fetchPromotions() {
  if (!selectedModelId.value) return
  const res = await api.get(`/knowledge/models/${selectedModelId.value}/promotions`)
  promotions.value = res.data
}

function showPointManagerDialog(model: any) {
  selectedModelId.value = model.id
  selectedModelName.value = model.series_name ? `${model.series_name} ${model.model_name}` : model.model_name
  pointManagerDialogVisible.value = true
  managerActiveTab.value = 'points'
  Promise.all([
    fetchSellingPoints(),
    fetchPromotions()
  ])
}

// 车型 CRUD
function showModelDialog(model?: any) {
  editingModel.value = model || null
  if (model) {
    Object.assign(modelForm, {
      brand_id: model.brand_id,
      series_name: model.series_name,
      model_name: model.model_name,
      price_min: Number(model.price_min),
      price_max: Number(model.price_max),
      category: model.category || ''
    })
  } else {
    Object.assign(modelForm, { brand_id: null, series_name: '', model_name: '', price_min: undefined, price_max: undefined, category: '' })
  }
  modelDialogVisible.value = true
}

async function saveModel() {
  try {
    if (editingModel.value) {
      await api.put(`/knowledge/models/${editingModel.value.id}`, modelForm)
      ElMessage.success('更新成功')
    } else {
      await api.post('/knowledge/models', modelForm)
      ElMessage.success('添加成功')
    }
    modelDialogVisible.value = false
    fetchModels()
  } catch (e) { /* error handled by interceptor */ }
}

async function deleteModel(model: any) {
  await api.delete(`/knowledge/models/${model.id}`)
  ElMessage.success('已删除')
  if (selectedModelId.value === model.id) {
    selectedModelId.value = null
  }
  fetchModels()
}

// 卖点CRUD
function showPointDialog() {
  Object.assign(pointForm, { category: '', title: '', content: '' })
  pointDialogVisible.value = true
}

async function savePoint() {
  if (!selectedModelId.value) return
  await api.post('/knowledge/selling-points', { ...pointForm, model_id: selectedModelId.value })
  pointDialogVisible.value = false
  ElMessage.success('已添加')
  fetchSellingPoints()
}

async function deletePoint(point: any) {
  await api.delete(`/knowledge/selling-points/${point.id}`)
  ElMessage.success('已删除')
  fetchSellingPoints()
}

// 优惠CRUD
function showPromoDialog() {
  Object.assign(promoForm, { promo_type: '', title: '', content: '', discount_amount: undefined })
  promoDialogVisible.value = true
}

async function savePromo() {
  if (!selectedModelId.value) return
  await api.post('/knowledge/promotions', { ...promoForm, model_id: selectedModelId.value })
  promoDialogVisible.value = false
  ElMessage.success('已添加')
  fetchPromotions()
}

async function deletePromo(promo: any) {
  await api.delete(`/knowledge/promotions/${promo.id}`)
  ElMessage.success('已删除')
  fetchPromotions()
}
</script>

<style scoped>
.knowledge-page {
  padding: 20px;
}

.knowledge-card {
  margin-bottom: 20px;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
  font-size: 15px;
}

.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 4px;
  align-items: center;
  flex-wrap: wrap;
}

.filter-bar .el-input__wrapper,
.filter-bar .el-select .el-input__wrapper,
.filter-bar .el-input-number__wrapper {
  box-shadow: 0 0 0 1px #dcdfe6 inset;
}

.filter-bar .el-input__inner,
.filter-bar .el-select .el-input__inner,
.filter-bar .el-input-number__inner {
  font-size: 13px;
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}
</style>
