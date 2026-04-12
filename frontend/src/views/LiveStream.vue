<template>
  <div class="live-stream-page page-wrapper">
    <el-tabs v-model="activeTab" type="border-card" class="main-tabs">
      <!-- ========== Tab 1: 直播复盘（核心） ========== -->
      <el-tab-pane label="直播复盘" name="review">
        <div class="review-container">
          <el-row :gutter="20">
            <el-col :span="16">
              <!-- 搜索+提交区 -->
              <el-card shadow="hover" class="search-card">
                <template #header><span>输入直播链接开始分析</span></template>
                <el-form :model="analyzeForm" label-width="80px" @submit.prevent>
                  <el-form-item label="直播链接">
                    <el-input v-model="analyzeForm.live_url" placeholder="粘贴抖音//视频号直播链接，如 https://live.douyin.com/123456" size="large" clearable />
                  </el-form-item>
                  <el-form-item label="平台选择">
                    <el-radio-group v-model="platform" size="large" @change="handlePlatformChange">
                      <el-radio label="douyin">抖音</el-radio>
                      <el-radio label="kuaishou">快手</el-radio>
                      <el-radio label="video_account">视频号</el-radio>
                    </el-radio-group>
                  </el-form-item>
                  <el-form-item label="分析类型">
                    <el-select v-model="analyzeForm.analysis_type" style="width: 100%">
                      <el-option label="完整分析（推荐）" value="full" />
                      <el-option label="快速分析" value="quick" />
                      <el-option label="话术专项" value="script" />
                    </el-select>
                  </el-form-item>
                  <el-form-item>
                    <el-button type="primary" size="large" :loading="submitting" @click="submitAnalysis" style="width: 100%">开始录制并AI分析</el-button>
                  </el-form-item>
                </el-form>
              </el-card>

              <!-- 流式输出区域 -->
              <div v-if="streaming || streamComplete" class="stream-output-card">
                <!-- 直播画面区域 -->
                <div v-if="currentLiveUrl" class="live-player-card">
                  <div class="player-header">
                    <span class="player-title">📺 直播画面 - {{ roomId }}</span>
                    <el-tag :type="isLive ? 'danger' : 'info'" effect="dark">{{ isLive ? '直播中' : '已下播' }}</el-tag>
                  </div>
                  <div class="player-body">
                    <!-- 根据平台显示不同的嵌入方式 -->
                    <div v-if="platform === 'douyin'" class="douyin-player">
                      <div class="platform-embed-container">
                        <el-empty description="抖音限制直接嵌入，点击下方按钮观看">
                          <el-button type="primary" @click="openLiveUrl('douyin')">🔗 打开抖音直播</el-button>
                          <div style="margin-top: 16px; font-size: 13px; color: #909399;">
                            <p>房间 ID: <strong>{{ roomId }}</strong></p>
                            <p>链接：{{ currentLiveUrl }}</p>
                          </div>
                        </el-empty>
                      </div>
                    </div>
                    <div v-else-if="platform === 'kuaishou'" class="kuaishou-player">
                      <div class="platform-embed-container">
                        <el-empty description="快手限制直接嵌入，点击下方按钮观看">
                          <el-button type="primary" @click="openLiveUrl('kuaishou')">🔗 打开快手直播</el-button>
                          <div style="margin-top: 16px; font-size: 13px; color: #909399;">
                            <p>房间 ID: <strong>{{ roomId }}</strong></p>
                            <p>链接：{{ currentLiveUrl }}</p>
                          </div>
                        </el-empty>
                      </div>
                    </div>
                    <div v-else-if="platform === 'video_account'" class="video-account-player">
                      <div class="platform-embed-container">
                        <el-empty description="视频号直播需要通过微信打开">
                          <el-button type="primary" @click="openLiveUrl('video_account')">📱 在微信中打开</el-button>
                          <div style="margin-top: 16px; font-size: 13px; color: #909399;">
                            <p>房间 ID: <strong>{{ roomId }}</strong></p>
                            <p>链接：{{ currentLiveUrl }}</p>
                          </div>
                        </el-empty>
                      </div>
                    </div>
                  </div>
                </div>

                <div class="stream-header">
                  <span class="stream-title"> AI 流式分析输出</span>
                  <el-tag :type="streamComplete ? 'success' : 'primary'" effect="dark">{{ streamComplete ? '分析完成' : '正在分析...' }}</el-tag>
                </div>

                <div ref="streamContainer" class="stream-body" id="streamBody">
                  <!-- 阶段进度 -->
                  <div v-for="(stage, idx) in streamStages" :key="'stage-'+idx" class="stream-stage">
                    <span class="stage-text">{{ stage.message }}</span>
                    <el-progress :percentage="stage.progress" :stroke-width="6" :show-text="false" style="flex:1;margin-left:12px;" />
                  </div>

                  <!-- 逐句分析结果 -->
                  <div v-for="(item, idx) in sentenceList" :key="'sent-'+idx" class="sentence-item">
                    <div class="sentence-header">
                      <span class="sent-index">#{{ item.index }}</span>
                      <el-tag :type="getScoreType(item.score)" size="small" effect="dark">{{ item.score }}</el-tag>
                      <el-tag size="small" :type="getTypeTagType(item.type)">{{ getTypeLabel(item.type) }}</el-tag>
                      <span class="sent-level" :class="'level-'+item.level">{{ item.level }}</span>
                    </div>
                    <div class="sentence-text">{{ item.text }}</div>
                    <div class="sentence-detail">
                      <div class="detail-row"><span class="label">优点:</span>{{ item.good_points && item.good_points.length > 0 ? item.good_points.join(', ') : '无' }}</div>
                      <div class="detail-row"><span class="label">⚠️ 不足:</span>{{ item.bad_points && item.bad_points.length > 0 ? item.bad_points.join(', ') : '无' }}</div>
                      <div class="detail-row"><span class="label">💡 建议:</span>{{ item.suggestion }}</div>
                      <el-collapse>
                        <el-collapse-item title="查看优化版本">
                          <div class="improved-text">{{ item.improved_version }}</div>
                        </el-collapse-item>
                      </el-collapse>
                    </div>
                  </div>

                  <!-- 综合汇总 -->
                  <div v-if="finalResult" class="final-result-card">
                    <h3>📊 分析完成 - 综合评分: {{ finalResult.overall_score }}/10</h3>
                    <el-row :gutter="16" style="margin-top:12px;">
                      <el-col :span="8"><div class="dim-box"><span>观众互动</span><strong>{{ finalResult.dimensions && finalResult.dimensions.audience_engagement ? finalResult.dimensions.audience_engagement : '-' }}</strong></div></el-col>
                      <el-col :span="8"><div class="dim-box"><span>内容质量</span><strong>{{ finalResult.dimensions && finalResult.dimensions.content_quality ? finalResult.dimensions.content_quality : '-' }}</strong></div></el-col>
                      <el-col :span="8"><div class="dim-box"><span>转化效果</span><strong>{{ finalResult.dimensions && finalResult.dimensions.conversion ? finalResult.dimensions.conversion : '-' }}</strong></div></el-col>
                    </el-row>
                    <div class="action-bar">
                      <el-button type="success" @click="exportCurrentReport">📥 导出报告(PDF)</el-button>
                      <el-button @click="activeTab='history'">📋 查看历史记录</el-button>
                    </div>
                  </div>
                </div>
              </div>
            </el-col>

            <el-col :span="8">
              <!-- 任务列表侧边栏 -->
              <el-card shadow="hover" class="task-sidebar">
                <template #header><span>📋 分析任务列表</span></template>
                <el-empty v-if="!tasks.length && !loadingTasks" description="暂无任务，提交链接开始分析" :image-size="60" />
                <div v-else class="task-list-inner">
                  <div v-for="t in tasks" :key="t.task_id" class="task-item" :class="{active: currentTaskId === t.task_id}">
                    <div class="task-status-row">
                      <el-tag :type="getStatusTag(t.status)" size="small">{{ getStatusLabel(t.status) }}</el-tag>
                      <span class="task-time">{{ formatTime(t.created_at) }}</span>
                    </div>
                    <div class="task-stage">{{ t.stage || '等待中...' }}</div>
                    <div class="task-url" v-if="t.live_url">{{ t.live_url }}</div>
                    <el-progress v-if="['recording','transcribing','analyzing','generating'].includes(t.status)" :percentage="t.progress||0" :stroke-width="4" :show-text="false" />
                    <div class="task-actions">
                      <el-button v-if="t.status === 'completed' && t.report_id" size="small" type="primary" link @click="viewReport(t)">查看报告</el-button>
                      <el-button v-if="t.pdf_url" size="small" type="success" link @click="downloadPdf(t)">下载PDF</el-button>
                      <el-button v-if="!['completed','failed'].includes(t.status)" size="small" link @click="startStream(t.task_id)">流式分析</el-button>
                      <el-button size="small" type="danger" link @click="deleteTask(t.task_id)">删除</el-button>
                    </div>
                  </div>
                </div>
                <el-button v-if="tasks.length > 0" style="width:100%;margin-top:10px;" size="small" @click="fetchTasks">刷新列表</el-button>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-tab-pane>

      <!-- ========== Tab 2: 直播监控大屏 ========== -->
      <el-tab-pane label="直播监控" name="monitor">
        <div class="monitor-container">
          <div class="monitor-toolbar">
            <el-button type="primary" @click="refreshMonitor" :loading="monitorLoading">🔄 刷新数据</el-button>
            <el-switch v-model="autoRefreshMonitor" active-text="自动刷新 (30s)" inactive-text="手动" />
            <el-button type="success" @click="showCommentAnalysis = !showCommentAnalysis">
              {{ showCommentAnalysis ? '隐藏弹幕分析' : '🎯 弹幕智能分析' }}
            </el-button>
            <el-button type="primary" @click="showAddRoomDialog">+ 添加直播间</el-button>
          </div>

          <!-- 弹幕智能分析面板 -->
          <el-card v-if="showCommentAnalysis" shadow="hover" class="comment-analysis-card">
            <template #header>
              <div class="card-header">
                <span>🎯 弹幕智能分析 - 使用 DeepSeek</span>
                <el-button size="small" type="primary" @click="analyzeComments" :loading="analyzingComments" :disabled="danmuList.length < 5">
                  🚀 开始分析</el-button>
              </div>
            </template>

            <!-- 分析结果展示 -->
            <div v-if="analysisResult" class="analysis-result">
              <el-row :gutter="20">
                <!-- 情感分析 -->
                <el-col :span="8">
                  <div class="result-section">
                    <h3>😊 观众情感分析</h3>
                    <el-progress :percentage="analysisResult.sentiment?.positive || 0" color="#67C23A" format="正面 {value}%" />
                    <el-progress :percentage="analysisResult.sentiment?.neutral || 0" color="#909399" format="中性 {value}%" />
                    <el-progress :percentage="analysisResult.sentiment?.negative || 0" color="#F56C6C" format="负面 {value}%" />
                  </div>
                </el-col>

                <!-- 关注焦点 + 消费意向 -->
                <el-col :span="8">
                  <div class="result-section">
                    <h3>🎯 观众关注焦点</h3>
                    <div class="focus-tags">
                      <el-tag
                        v-for="(area, index) in (analysisResult.focus_areas || []).slice(0, 5)"
                        :key="index"
                        style="margin: 5px"
                        :type="index === 0 ? 'primary' : 'info'"
                      >
                        {{ area.topic }}: {{ area.percentage }}%
                      </el-tag>
                    </div>
                    <el-divider />
                    <h3>💰 消费意向</h3>
                    <el-tag :type="getIntentType(analysisResult.purchase_intent)" size="large">
                      {{ analysisResult.purchase_intent || '未知' }}
                    </el-tag>
                  </div>
                </el-col>

                <!-- 常见问题 + 优化建议 -->
                <el-col :span="8">
                  <div class="result-section">
                    <h3>常见问题</h3>
                    <ul class="question-list">
                      <li v-for="(q, index) in (analysisResult.common_questions || []).slice(0, 4)" :key="index">
                        {{ q }}
                      </li>
                    </ul>
                    <h3>💡 优化建议</h3>
                    <div v-for="(s, index) in (analysisResult.suggestions || []).slice(0, 2)" :key="index" class="suggestion-item">
                      <el-alert :title="s" type="success" :closable="false" show-icon />
                    </div>
                  </div>
                </el-col>
              </el-row>

              <!-- 热门关键词 -->
              <el-divider />
              <div class="result-section">
                <h3>🔥 实时热词</h3>
                <div class="hot-words">
                  <span
                    v-for="(word, index) in (analysisResult.hot_keywords || []).slice(0, 15)"
                    :key="index"
                    class="hot-word"
                    :style="{ fontSize: getWordSize(index) }"
                  >
                    {{ word }}
                  </span>
                </div>
              </div>

              <!-- 元数据 -->
              <div style="margin-top: 16px; font-size: 13px; color: #909399;">
                <el-tag size="small" type="info">
                  分析弹幕：{{ analysisResult.metadata?.analyzed_comments || danmuList.length }}</el-tag>
                <span style="margin-left: 10px;">
                  模型：{{ analysisResult.metadata?.model || 'DeepSeek' }}
                </span>
                <span style="margin-left: 10px;">
                  耗时：{{ analysisResult.metadata?.duration_ms || 0 }}ms
                </span>
              </div>
            </div>

            <!-- 未分析时的提示-->
            <el-empty v-else description="累积 5 条以上弹幕后，点击开始分析按钮，使用 DeepSeek 分析" />
          </el-card>

          <el-row :gutter="20" class="summary-cards">
            <el-col :span="6"><div class="stat-card"><div class="stat-num">{{ monitorData.summary?.total_rooms || 0 }}</div><div class="stat-label">总直播间</div></div></el-col>
            <el-col :span="6"><div class="stat-card live"><div class="stat-num">{{ monitorData.summary?.live_rooms || 0 }}</div><div class="stat-label">直播中</div></div></el-col>
            <el-col :span="6"><div class="stat-card"><div class="stat-num">{{ formatNum(monitorData.summary?.total_viewers) }}</div><div class="stat-label">总观看人数</div></div></el-col>
            <el-col :span="6"><div class="stat-card"><div class="stat-num">¥{{ formatNum(monitorData.summary?.total_sales) }}</div><div class="stat-label">总销售额</div></div></el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="14">
              <el-table :data="monitorData.rooms || []" stripe style="width:100%;margin-top:16px;" max-height="500">
                <el-table-column prop="platform" label="平台" width="80">
                  <template #default="{row}">
                    <el-tag size="small" :type="row.platform === 'douyin' ? 'danger' : row.platform === 'kuaishou' ? 'warning' : 'success'">
                      {{ row.platform === 'douyin' ? '抖音' : row.platform === 'kuaishou' ? '快手' : '视频号' }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="room_title" label="直播间名称" min-width="140" show-overflow-tooltip />
                <el-table-column prop="anchor_name" label="主播" width="80" />
                <el-table-column label="状态" width="70">
                  <template #default="{row}"><el-tag :type="row.is_live ? 'danger' : 'info'" size="small">{{ row.is_live ? '直播中' : '已结束' }}</el-tag></template>
                </el-table-column>
                <el-table-column label="观看" width="70"><template #default="{row}">{{ row.current_data?.viewers || 0 }}</template></el-table-column>
                <el-table-column label="趋势" width="70">
                  <template #default="{row}">
                    <span :class="'trend-' + (row.trend?.direction || 'stable')">
                      {{ row.trend?.direction === 'up' ? '↑ 上升' : row.trend?.direction === 'down' ? '↓ 下降' : '→ 稳定' }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="220" fixed="right">
                  <template #default="{row}">
                    <el-button size="small" @click="startCaptureRoom(row)" :type="row.is_capturing ? 'danger' : 'success'">
                      {{ row.is_capturing ? '停止' : '开始采集' }}
                    </el-button>
                    <el-button size="small" type="primary" @click="analyzeRoom(row)">AI分析</el-button>
                    <el-button size="small" type="danger" @click="deleteRoom(row)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
            </el-col>
            <el-col :span="10">
              <el-card class="danmu-panel" shadow="hover" style="margin-top:16px;">
                <template #header>
                  <div class="card-header">
                    <span>💬 实时弹幕</span>
                    <el-tag v-if="capturingRoomId" type="danger" effect="dark" size="small">采集</el-tag>
                    <el-tag v-else type="info" effect="dark" size="small">未采集</el-tag>
                  </div>
                </template>
                <div class="danmu-list" ref="danmuListRef">
                  <div v-if="danmuList.length === 0" class="danmu-empty">
                    <el-empty description="暂无弹幕，选择直播间开始采集" :image-size="60" />
                  </div>
                  <div v-for="(item, idx) in danmuList" :key="idx" class="danmu-item" :class="{ 'danmu-highlight': item.is_new }">
                    <span class="danmu-user">{{ item.user }}</span>
                    <span class="danmu-content">{{ item.content }}</span>
                    <span class="danmu-time">{{ formatDanmuTime(item.timestamp) }}</span>
                  </div>
                </div>
                <div class="danmu-stats">
                  <span>弹幕数 {{ danmuList.length }}</span>
                  <el-button size="small" type="primary" @click="analyzeComments" :loading="analyzingComments" :disabled="danmuList.length < 5">🚀 分析</el-button>
                  <el-button size="small" @click="danmuList = []">清空</el-button>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-tab-pane>

      <!-- ========== Tab 3: 智能流水线（架构图实现） ========== -->
      <el-tab-pane label="智能流水线" name="pipeline">
        <div class="pipeline-container">
          <el-alert title="基于架构图的完整分析流水线：采集层 → 处理层 → AI 分析层 → 输出层" type="info" :closable="false" show-icon style="margin-bottom:16px;" />

          <el-row :gutter="16" style="margin-bottom:16px;">
            <el-col :span="16">
              <el-card shadow="hover" class="pipeline-input-card">
            <template #header>
              <div class="card-header">
                <span>🚀 启动完整流水线</span>
                <el-tag type="success" effect="dark">四维输出</el-tag>
              </div>
            </template>
            <el-form :model="pipelineForm" label-width="100px" @submit.prevent>
              <el-row :gutter="16">
                <el-col :span="12">
                  <el-form-item label="直播链接">
                    <el-input v-model="pipelineForm.live_url" placeholder="https://live.douyin.com/123456" size="large" clearable />
                  </el-form-item>
                </el-col>
                <el-col :span="6">
                  <el-form-item label="平台">
                    <el-select v-model="pipelineForm.platform" size="large" style="width:100%">
                      <el-option label="抖音" value="douyin" />
                      <el-option label="快手" value="kuaishou" />
                      <el-option label="视频号" value="video_account" />
                    </el-select>
                  </el-form-item>
                </el-col>
                <el-col :span="6">
                  <el-form-item label="分析深度">
                    <el-select v-model="pipelineForm.analysis_type" size="large" style="width:100%">
                      <el-option label="完整(推荐)" value="full" />
                      <el-option label="快速" value="quick" />
                      <el-option label="深度" value="deep" />
                    </el-select>
                  </el-form-item>
                </el-col>
              </el-row>
              <el-row :gutter="16">
                <el-col :span="8">
                  <el-form-item label="录制方式">
                    <el-select v-model="pipelineForm.recorder_type" size="default" style="width:100%">
                      <el-option label="模拟模式(测试)" value="mock" />
                      <el-option label="dy-rec" value="dy_rec" />
                      <el-option label="DouyinLiveRecorder" value="douyin_live_recorder" />
                    </el-select>
                  </el-form-item>
                </el-col>
                <el-col :span="8">
                  <el-form-item label="ASR引擎">
                    <el-select v-model="pipelineForm.asr_engine" size="default" style="width:100%">
                      <el-option label="模拟模式(测试)" value="mock" />
                      <el-option label="Whisper" value="whisper" />
                      <el-option label="讯飞" value="xunfei" />
                      <el-option label="百度" value="baidu" />
                    </el-select>
                  </el-form-item>
                </el-col>
                <el-col :span="8">
                  <el-button type="primary" size="default" :loading="pipelineRunning" @click="runFullPipeline" style="width:100%;margin-top:2px;">
                    {{ pipelineRunning ? '分析中...' : '启动完整流水线' }}
                  </el-button>
                </el-col>
              </el-row>
            </el-form>

            <div v-if="pipelineRunning || pipelineComplete" class="pipeline-progress-area">
              <div class="pipeline-stages-flow">
                <div v-for="(stage, idx) in pipelineStages" :key="'ps-'+idx"
                     class="pipeline-stage-node" :class="{ active: stage.active, done: stage.done, current: stage.current }">
                  <div class="stage-icon">{{ stage.icon }}</div>
                  <div class="stage-label">{{ stage.label }}</div>
                  <div v-if="idx < pipelineStages.length - 1" class="stage-arrow"></div>
                </div>
              </div>
              <el-progress :percentage="pipelineProgress" :stroke-width="10" :status="pipelineComplete ? 'success' : ''" style="margin-top:16px;" />
              <p class="pipeline-status-text">{{ pipelineStatusText }}</p>
            </div>
              </el-card>
            </el-col>
            
            <el-col :span="8">
              <el-card shadow="hover" class="pipeline-preview-card">
                <template #header>
                  <div class="card-header">
                    <span>📺 直播监控面板</span>
                    <el-tag :type="pipelineRecording ? 'danger' : 'info'" effect="dark" size="small">
                      {{ pipelineRecording ? '录制中' : '未录制' }}
                    </el-tag>
                  </div>
                </template>
                <div class="preview-area">
                  <!-- 未输入链接时 -->
                  <div v-if="!pipelineForm.live_url" class="monitor-empty">
                    <el-empty description="请输入直播链接开始监控" :image-size="60" />
                  </div>
                  
                  <!-- 已输入链接 - 显示监控面板 -->
                  <div v-else class="monitor-panel">
                    <!-- 顶部状态栏 -->
                    <div class="monitor-header">
                      <div class="platform-badge">
                        {{ getPlatformName(pipelineForm.platform) }}
                      </div>
                      <div class="room-info">
                        <small>{{ extractRoomIdDisplay(pipelineForm.live_url) }}</small>
                      </div>
                    </div>
                    
                    <!-- 真实直播间信息（如果有） -->
                    <div v-if="liveInfo.title" class="live-info-bar">
                      <div class="live-title">{{ liveInfo.title.slice(0, 35) }}{{ liveInfo.title.length > 35 ? '...' : '' }}</div>
                      <div class="live-meta">
                        <span v-if="liveInfo.uploader" class="live-uploader">👤 {{ liveInfo.uploader }}</span>
                        <span v-if="liveInfo.viewer_count" class="live-viewers">👁 {{ formatNumber(liveInfo.viewer_count) }}</span>
                        <el-tag :type="liveInfo.data_source === 'real' ? 'success' : 'warning'" size="small" effect="dark" round>
                          {{ liveInfo.data_source === 'real' ? '真实数据' : '模拟数据' }}
                        </el-tag>
                      </div>
                    </div>
                    
                    <!-- 核心数据展示 -->
                    <div class="monitor-stats">
                      <div class="stat-item">
                        <div class="stat-value">{{ formatDuration(recordingDuration) }}</div>
                        <div class="stat-label">录制时长</div>
                      </div>
                      <div class="stat-divider"></div>
                      <div class="stat-item highlight">
                        <div class="stat-value">{{ recordingDanmuCount }}</div>
                        <div class="stat-label">弹幕数量</div>
                      </div>
                      <div class="stat-divider"></div>
                      <div class="stat-item">
                        <div class="stat-value">{{ calculateDanmuRate() }}</div>
                        <div class="stat-label">弹幕/分钟</div>
                      </div>
                    </div>
                    
                    <!-- 录制进度条-->
                    <div v-if="pipelineRecording" class="recording-progress">
                      <el-progress 
                        :percentage="Math.min((recordingDuration / 300) * 100, 100)" 
                        :stroke-width="8"
                        status="exception"
                        color="#FE2C55"
                      />
                      <small style="color: #909399; margin-top: 4px;">
                        提示：最少 60 秒 | 最多 300 秒                      </small>
                    </div>
                    
                    <!-- 实时弹幕数-->
                    <div class="danmu-stream">
                      <div class="danmu-stream-title">
                        <span>💬 实时弹幕</span>
                        <el-tag 
                          :type="danmuDataSource === 'real' ? 'success' : 'warning'" 
                          size="small" 
                          effect="dark"
                        >
                          {{ danmuDataSource === 'real' ? '真实弹幕' : '模拟数据' }}
                        </el-tag>
                      </div>
                      <div class="danmu-list" ref="danmuListRef">
                        <div 
                          v-for="(msg, idx) in mockDanmuList" 
                          :key="'dm-'+idx"
                          class="danmu-item"
                          :class="msg.type"
                        >
                          <span class="danmu-time">{{ msg.timestamp || '' }}</span>
                          <span class="danmu-user">{{ msg.user }}:</span>
                          <span class="danmu-content">{{ msg.content }}</span>
                        </div>
                        <div v-if="mockDanmuList.length === 0 && !pipelineRecording" class="danmu-placeholder">
                          点击"开始录制"后显示实时弹幕流...
                        </div>
                        <div v-else-if="!pipelineRecording && mockDanmuList.length > 0" class="danmu-placeholder">
                          上次录制的弹幕（共 {{ mockDanmuList.length }} 条）
                        </div>
                      </div>
                    </div>
                    
                    <!-- 实时字幕区域 -->
                    <div v-if="realtimeSubtitles.length > 0" class="subtitle-section">
                      <div class="subtitle-header">
                        <span>🎤 实时字幕</span>
                        <el-tag :type="realtimeSubtitles[0]?.source === 'real' ? 'success' : 'warning'" size="small" effect="dark">
                          {{ realtimeSubtitles[0]?.source === 'real' ? 'ASR' : '智能模拟' }}
                        </el-tag>
                      </div>
                      <div class="subtitle-list" ref="subtitleListRef">
                        <div 
                          v-for="(sub, idx) in realtimeSubtitles.slice(-8)" 
                          :key="'sub-'+idx"
                          class="subtitle-item"
                          :class="{ highlight: sub.is_highlight }"
                        >
                          <span class="sub-text">{{ sub.text }}</span>
                          <span class="sub-conf">{{ (sub.confidence * 100).toFixed(0) }}%</span>
                        </div>
                      </div>
                    </div>
                    
                    <!-- 外部打开提示 -->
                    <div class="external-link-tip">
                      <el-button 
                        type="primary" 
                        size="small" 
                        link
                        @click="openExternalLive(pipelineForm.live_url)"
                      >
                        📺 在新窗口打开直播间                      </el-button>
                    </div>
                  </div>
                </div>
                <div class="preview-controls">
                  <el-button 
                    v-if="!pipelineRecording" 
                    type="success" 
                    size="small" 
                    @click="startRecording" 
                    :disabled="!pipelineForm.live_url || pipelineRunning"
                    style="width:48%"
                  >
                    开始录制                  </el-button>
                  <el-button 
                    v-else 
                    type="danger" 
                    size="small" 
                    @click="stopRecording" 
                    style="width:48%"
                  >
                    停止录制
                  </el-button>
                  <div class="recording-info" v-if="pipelineRecording">
                    <small>已录制：<strong>{{ recordingDuration }}</strong>秒 | 弹幕：{{ recordingDanmuCount }}</small>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>

          <!-- 四维输出报告 -->
          <div v-if="pipelineOutput && pipelineComplete" class="output-layer-grid">
            <!-- 输出1: 内容总结报告 -->
            <el-card shadow="hover" class="output-card output-summary">
              <template #header>
                <div class="output-header"><span class="output-icon">📋</span><span>内容总结报告</span><el-tag size="small" type="primary">Output 1</el-tag></div>
              </template>
              <div v-if="pipelineOutput.content_summary_report" class="output-body">
                <div class="rating-badge" :class="getRatingClass(pipelineOutput.content_summary_report.overall_rating)">
                  {{ pipelineOutput.content_summary_report.overall_rating || 'N/A' }}
                </div>
                <h4 class="output-title">{{ pipelineOutput.content_summary_report.title }}</h4>
                <p class="output-overview">{{ pipelineOutput.content_summary_report.overview }}</p>
                <div class="output-section">
                  <strong>核心话题</strong>
                  <el-tag v-for="(topic, ti) in (pipelineOutput.content_summary_report.key_topics||[])" :key="ti" size="small" style="margin:2px">{{ topic }}</el-tag>
                </div>
                <div class="output-section">
                  <strong>产品亮点</strong>
                  <ul class="highlight-list">
                    <li v-for="(ph, pi) in (pipelineOutput.content_summary_report.product_highlights||[]).slice(0,3)" :key="pi">
                      <b>{{ ph.feature }}</b>: {{ ph.description }}
                    </li>
                  </ul>
                </div>
                <div class="output-section">
                  <strong>促销信息</strong>
                  <div v-for="(promo, pxi) in (pipelineOutput.content_summary_report.promotion_info||[]).slice(0,3)" :key="pxi" class="promo-item">
                    <el-tag :type="promo.attractiveness==='high'?'success':'warning'" size="small">{{ promo.type }}</el-tag> {{ promo.content }}
                  </div>
                </div>
                <div class="output-section">
                  <strong>主播表现</strong>
                  <div v-if="pipelineOutput.content_summary_report && pipelineOutput.content_summary_report.anchor_performance" class="perf-bars">
                    <div class="perf-row"><span>专业</span><el-progress :percentage="(((pipelineOutput.content_summary_report.anchor_performance||{}).professionalism||0)*10)" :stroke-width="8" :show-text="false" /></div>
                    <div class="perf-row"><span>互动</span><el-progress :percentage="(((pipelineOutput.content_summary_report.anchor_performance||{}).interaction||0)*10)" :stroke-width="8" :show-text="false" /></div>
                    <div class="perf-row"><span>表达</span><el-progress :percentage="(((pipelineOutput.content_summary_report.anchor_performance||{}).clarity||0)*10)" :stroke-width="8" :show-text="false" /></div>
                  </div>
                </div>
                <div class="output-section">
                  <strong>改进建议</strong>
                  <ol class="suggestion-ol">
                    <li v-for="(s, si) in (pipelineOutput.content_summary_report.improvement_suggestions||[]).slice(0,5)" :key="si">{{ s }}</li>
                  </ol>
                </div>
              </div>
              <el-empty v-else description="暂无数据" :image-size="60" />
            </el-card>

            <!-- 输出2: 关键词提取-->
            <el-card shadow="hover" class="output-card output-keywords">
              <template #header>
                <div class="output-header"><span class="output-icon">🔑</span><span>关键词提取</span><el-tag size="small" type="success">Output 2</el-tag></div>
              </template>
              <div v-if="pipelineOutput.keyword_extraction" class="output-body">
                <div class="kw-cloud">
                  <span v-for="(kw, ki) in getAllKeywords(pipelineOutput.keyword_extraction)" :key="ki"
                        class="kw-tag" :style="{ fontSize: getKwSize(ki), color: getKwColor(kw.category) }">
                    {{ (kw||{}).word }}<span class="kw-count">{{ (kw||{}).count || (kw||{}).c }}</span>
                  </span>
                </div>
                <el-divider content-position="left">分类详情</el-divider>
                <div class="kw-categories">
                  <div class="kw-cat" v-if="((pipelineOutput.keyword_extraction||{}).product_keywords||[]).length">
                    <h5>🚗 产品关键词</h5>
                    <div v-for="(pk, pi) in (pipelineOutput.keyword_extraction||{}).product_keywords.slice(0,6)" :key="pi" class="kw-item">
                      <span class="kw-word">{{ (pk||{}).word || (pk||{}).w }}</span>
                      <span class="kw-cnt">{{ (pk||{}).count || (pk||{}).c }}</span>
                    </div>
                  </div>
                  <div class="kw-cat" v-if="((pipelineOutput.keyword_extraction||{}).price_keywords||[]).length">
                    <h5>💰 价格关键词</h5>
                    <div v-for="(pk, pi) in (pipelineOutput.keyword_extraction||{}).price_keywords.slice(0,5)" :key="pi" class="kw-item">
                      <span class="kw-word">{{ (pk||{}).word || (pk||{}).w }}</span>
                      <span class="kw-cnt">{{ (pk||{}).count || (pk||{}).c }}</span>
                    </div>
                  </div>
                  <div class="kw-cat" v-if="((pipelineOutput.keyword_extraction||{}).intent_keywords||[]).length">
                    <h5>🎯 意向关键词</h5>
                    <div v-for="(ik, ii) in (pipelineOutput.keyword_extraction||{}).intent_keywords.slice(0,5)" :key="ii" class="kw-item">
                      <span class="kw-word">{{ (ik||{}).word || (ik||{}).w }}</span>
                      <span class="kw-cnt">{{ (ik||{}).count || (ik||{}).c }}</span>
                    </div>
                  </div>
                  <div class="kw-cat" v-if="((pipelineOutput.keyword_extraction||{}).concern_keywords||[]).length">
                    <h5>⚠️ 疑虑关键词</h5>
                    <div v-for="(ck, ci) in (pipelineOutput.keyword_extraction||{}).concern_keywords.slice(0,5)" :key="ci" class="kw-item kw-concern">
                      <span class="kw-word">{{ (ck||{}).word || (ck||{}).w }}</span>
                      <span class="kw-cnt">{{ (ck||{}).count || (ck||{}).c }}</span>
                    </div>
                  </div>
                  <div class="kw-cat" v-if="((pipelineOutput.keyword_extraction||{}).hot_words||[]).length">
                    <h5>🔥 热词</h5>
                    <div v-for="(hw, hi) in (pipelineOutput.keyword_extraction||{}).hot_words.slice(0,8)" :key="hi" class="kw-item">
                      <span class="kw-word">{{ (hw||{}).word || (hw||{}).w }}</span>
                      <el-tag size="small" type="info">{{ hw.category || hw.cat || 'general' }}</el-tag>
                    </div>
                  </div>
                </div>
              </div>
              <el-empty v-else description="暂无数据" :image-size="60" />
            </el-card>

            <!-- 输出3: 情感分析 -->
            <el-card shadow="hover" class="output-card output-sentiment">
              <template #header>
                <div class="output-header"><span class="output-icon">❤️</span><span>情感分析</span><el-tag size="small" type="warning">Output 3</el-tag></div>
              </template>
              <div v-if="pipelineOutput.sentiment_analysis" class="output-body">
                <div class="sentiment-overview">
                  <div class="sentiment-gauge">
                    <div class="gauge-label">总体情感</div>
                    <div class="gauge-value" :class="getSentimentGaugeClass(pipelineOutput.sentiment_analysis.sentiment_score)">
                      {{ getSentimentLabel(pipelineOutput.sentiment_analysis.overall_sentiment) }}
                    </div>
                    <div class="gauge-score">{{ pipelineOutput.sentiment_analysis.sentiment_score || 0 }}</div>
                  </div>
                </div>
                <div class="sentiment-dist" v-if="pipelineOutput.sentiment_analysis && pipelineOutput.sentiment_analysis.sentiment_distribution">
                  <h5>情感分布</h5>
                  <div class="dist-bar">
                    <div class="dist-segment dist-pos" :style="{ width: ((pipelineOutput.sentiment_analysis.sentiment_distribution||{}).positive||0) + '%' }">
                      正面 {{ (pipelineOutput.sentiment_analysis.sentiment_distribution||{}).positive || 0 }}%
                    </div>
                    <div class="dist-segment dist-neu" :style="{ width: ((pipelineOutput.sentiment_analysis.sentiment_distribution||{}).neutral||0) + '%' }">
                      中性 {{ (pipelineOutput.sentiment_analysis.sentiment_distribution||{}).neutral || 0 }}%
                    </div>
                    <div class="dist-segment dist-neg" :style="{ width: ((pipelineOutput.sentiment_analysis.sentiment_distribution||{}).negative||0) + '%' }">
                      负面 {{ (pipelineOutput.sentiment_analysis.sentiment_distribution||{}).negative || 0 }}%
                    </div>
                  </div>
                </div>
                <el-divider content-position="left">正面评价</el-divider>
                <div v-for="(pc, pci) in (pipelineOutput.sentiment_analysis.positive_comments||[]).slice(0,4)" :key="pci" class="comment-item pos">
                  <span class="comment-text">「{{ pc.content }}</span>
                  <el-tag size="small" type="success">{{ pc.reason || pc.intensity || '正面' }}</el-tag>
                </div>
                <el-divider content-position="left">负面评价</el-divider>
                <div v-for="(nc, nci) in (pipelineOutput.sentiment_analysis.negative_comments||[]).slice(0,4)" :key="nci" class="comment-item neg">
                  <span class="comment-text">「{{ nc.content }}</span>
                  <el-tag size="small" type="danger">{{ nc.reason || '负面' }}</el-tag>
                  <span v-if="nc.suggestion" class="comment-suggestion">💡 {{ nc.suggestion }}</span>
                </div>
                <div v-if="pipelineOutput.sentiment_analysis.sentiment_trends" class="trend-info">
                  <el-divider content-position="left">趋势</el-divider>
                  <el-tag :type="getTrendTagType(pipelineOutput.sentiment_analysis.sentiment_trends.trend_direction)" size="large">
                    趋势: {{ getTrendLabel(pipelineOutput.sentiment_analysis.sentiment_trends.trend_direction) }}
                  </el-tag>
                </div>
              </div>
              <el-empty v-else description="暂无数据" :image-size="60" />
            </el-card>

            <!-- 输出4: 高光片段标注 -->
            <el-card shadow="hover" class="output-card output-highlights">
              <template #header>
                <div class="output-header"><span class="output-icon"></span><span>高光片段标注</span><el-tag size="small" type="danger">Output 4</el-tag></div>
              </template>
              <div v-if="pipelineOutput.highlight_annotation" class="output-body">
                <div class="hl-stats">
                  <div class="hl-stat-num">{{ pipelineOutput.highlight_annotation.total_highlights || 0 }}</div>
                  <div class="hl-stat-label">高光片段总数</div>
                </div>
                <div class="hl-categories" v-if="pipelineOutput.highlight_annotation.highlight_categories">
                  <el-tag v-for="(count, cat) in pipelineOutput.highlight_annotation.highlight_categories" :key="cat" :type="getHlCatType(cat)" size="small" style="margin:2px">
                    {{ getHlCatLabel(cat) }}: {{ count }}
                  </el-tag>
                </div>
                <el-divider content-position="left">高光时刻</el-divider>
                <div class="hl-timeline">
                  <div v-for="(hl, hli) in (pipelineOutput.highlight_annotation.highlights||[]).slice(0,10)" :key="hli" class="hl-item" :class="'hl-'+hl.category">
                    <div class="hl-time">{{ hl.time_start || (hl.index ? '#'+hl.index : '') }}</div>
                    <div class="hl-content">
                      <el-tag :type="getHlCatType(hl.category)" size="small">{{ getHlCatLabel(hl.category) }}</el-tag>
                      <p class="hl-text">{{ hl.text }}</p>
                      <p class="hl-reason">💡 {{ hl.highlight_reason }}</p>
                      <div class="hl-meta">
                          <el-rate :model-value="getImpactLevel(hl.impact_level)" disabled :max="3" size="small" />
                      </div>
                    </div>
                  </div>
                </div>
                <el-divider content-position="left">最佳时刻 TOP3</el-divider>
                <div v-for="(bm, bmi) in (pipelineOutput.highlight_annotation.best_moments||[]).slice(0,3)" :key="bmi" class="best-moment">
                  <el-badge :value="bm.rank" type="warning" class="bm-rank">
                    <span class="bm-desc">{{ bm.description }}</span>
                  </el-badge>
                  <span class="bm-why">{{ bm.why_best }}</span>
                </div>
              </div>
              <el-empty v-else description="暂无数据" :image-size="60" />
            </el-card>
          </div>
        </div>
      </el-tab-pane>

      <!-- ========== Tab 4: 历史记录 ========== -->
      <el-tab-pane label="历史记录" name="history">
        <div class="history-container">
          <el-table :data="historyReports" stripe v-loading="loadingHistory" style="width:100%;">
            <el-table-column prop="id" label="ID" width="70" />
            <el-table-column label="综合评分" width="120">
              <template #default="{row}">
                <el-rate v-model="row.overall_score" disabled :max="10" show-score score-template="{value}" />
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="90">
              <template #default="{row}"><el-tag :type="row.status === 'completed' ? 'success' : 'danger'" size="small">{{ row.status === 'completed' ? '已完成' : '失败' }}</el-tag></template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" width="170">
              <template #default="{row}">{{ formatTime(row.created_at) }}</template>
            </el-table-column>
            <el-table-column label="有转写" width="80"><template #default="{row}"><el-icon v-if="row.has_transcript" color="#67C23A"><Document /></el-icon></template></el-table-column>
            <el-table-column label="有话术" width="100"><template #default="{row}"><el-icon v-if="row.has_script_analysis" color="#409EFF"><ChatDotRound /></el-icon></template></el-table-column>
            <el-table-column label="操作" width="340" fixed="right">
              <template #default="{row}">
                <el-button size="small" type="primary" @click="viewReportDetail(row.id)">查看报告</el-button>
                <el-button size="small" type="success" @click="viewScriptAnalysis(row.id)">话术分析</el-button>
                <el-button size="small" type="warning" @click="exportReport(row.id)">导出PDF</el-button>
                <el-button size="small" type="danger" @click="deleteReport(row.id)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-pagination v-if="historyTotal > 20" style="margin-top:16px;justify-content:flex-end;" :total="historyTotal" :page-size="20" layout="prev,pager,next" @current-change="fetchHistory" />
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 报告详情弹窗 -->
    <el-dialog v-model="reportDialogVisible" title="📊 复盘报告详情" width="800px" top="5vh" destroy-on-close>
      <div v-loading="reportLoading">
        <div v-if="currentReport" class="report-dialog-content">
          <el-row :gutter="16" style="margin-bottom:16px;">
            <el-col :span="6"><div class="r-score" :class="scoreClass(currentReport.overall_score)">{{ currentReport.overall_score || '-' }}</div></el-col>
            <el-col :span="6"><div class="r-metric"><strong>{{ currentReport.total_viewers || 0 }}</strong><span>总观看</span></div></el-col>
            <el-col :span="6"><div class="r-metric"><strong>{{ currentReport.peak_viewers || 0 }}</strong><span>峰值</span></div></el-col>
            <el-col :span="6"><div class="r-metric"><strong>{{ currentReport.interaction_rate || 0 }}%</strong><span>互动</span></div></el-col>
          </el-row>
          <el-tabs>
            <el-tab-pane label="高光时刻">
              <div v-for="(h,i) in (currentReport.highlights||[])" :key="i" class="hl-item">
                <el-tag size="small">{{ h.time }}</el-tag> {{ h.description }}
              </div>
            </el-tab-pane>
            <el-tab-pane label="待改进项">
              <div v-for="(w,i) in (currentReport.weak_points||[])" :key="i" class="wp-item">
                <el-tag :type="w.severity==='high'?'danger':w.severity==='medium'?'warning':'info'" size="small">{{ w.category }}</el-tag>
                {{ w.description }} 💡 {{ w.suggestion }}
              </div>
            </el-tab-pane>
            <el-tab-pane label="优化建议">
              <pre class="suggestion-pre">{{ currentReport.content_suggestions }}</pre>
            </el-tab-pane>
            <el-tab-pane label="执行方案">
              <pre class="suggestion-pre">{{ currentReport.optimization_plan }}</pre>
            </el-tab-pane>
          </el-tabs>
        </div>
      </div>
    </el-dialog>

    <!-- 话术分析弹窗 -->
    <el-dialog v-model="scriptDialogVisible" title="🎤 AI逐字话术分析" width="900px" top="3vh" destroy-on-close>
      <div v-loading="scriptLoading">
        <div v-if="scriptData" class="script-dialog-content">
          <el-row :gutter="16" style="margin-bottom:16px;">
            <el-col :span="6"><div class="s-stat"><strong>{{ scriptData.total_lines }}</strong><span>总句数</span></div></el-col>
            <el-col :span="6"><div class="s-stat"><strong>{{ scriptData.avg_score }}</strong><span>平均分</span></div></el-col>
            <el-col :span="6"><div class="s-stat green"><strong>{{ scriptData.excellent_count }}</strong><span>优秀</span></div></el-col>
            <el-col :span="6"><div class="s-stat red"><strong>{{ scriptData.need_improve_count }}</strong><span>改进</span></div></el-col>
          </el-row>
          <div class="script-list-scroll">
            <div v-for="(s,i) in (scriptData.sentences||[])" :key="i" class="s-sentence-item">
              <div class="s-head"><span>#{{ s.index }}</span><el-tag :type="getScoreType(s.score)" size="small">{{ s.score }}</el-tag><el-tag size="small">{{ getTypeLabel(s.type) }}</el-tag><span :class="'level-'+s.level">{{ s.level }}</span></div>
              <div class="s-text">{{ s.text }}</div>
              <div class="s-details">
                <p>👍 {{ (s.good_points||[]).join(', ') }}</p>
                <p>⚠️ {{ (s.bad_points||[]).join(', ') }}</p>
                <p>💡 {{ s.suggestion }}</p>
                <el-collapse><el-collapse-item title="查看优化版本"><div class="improved-text">{{ s.improved_version }}</div></el-collapse-item></el-collapse>
              </div>
            </div>
          </div>
          <el-divider />
          <el-tabs>
            <el-tab-pane label="总结"><pre class="suggestion-pre">{{ scriptData.summary }}</pre></el-tab-pane>
            <el-tab-pane label="改进计划"><pre class="suggestion-pre">{{ scriptData.improvement_plan }}</pre></el-tab-pane>
          </el-tabs>
        </div>
      </div>
    </el-dialog>

    <!-- 添加直播间弹窗-->
    <el-dialog
      v-model="addRoomDialogVisible"
      title="➕ 添加直播间"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="addRoomForm" label-width="100px" size="large">
        <el-form-item label="平台">
          <el-select v-model="addRoomForm.platform" style="width: 100%;">
            <el-option label="抖音" value="douyin" />
            <el-option label="快手" value="kuaishou" />
            <el-option label="视频号" value="video_account" />
          </el-select>
        </el-form-item>
        <el-form-item label="直播间名称">
          <el-input v-model="addRoomForm.room_title" placeholder="例：XX 汽车 4S 店直播" />
        </el-form-item>
        <el-form-item label="主播名称">
          <el-input v-model="addRoomForm.anchor_name" placeholder="例：小明" />
        </el-form-item>
        <el-form-item label="直播链接">
          <el-input v-model="addRoomForm.live_url" placeholder="https://..." />
        </el-form-item>
        <el-form-item label="房间 ID">
          <el-input v-model="addRoomForm.room_id" placeholder="房间 ID (可选)" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addRoomDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAddRoom" :loading="addingRoom">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Document, ChatDotRound } from '@element-plus/icons-vue'
import api from '@/api'

const activeTab = ref('review')

// ====== 复盘相关 ======
const analyzeForm = reactive({ live_url: '', analysis_type: 'full' })
const platform = ref('douyin')
const submitting = ref(false)
const tasks = ref<any[]>([])
const loadingTasks = ref(false)
const currentTaskId = ref<string>('')

// 流式输出
const streaming = ref(false)
const streamComplete = ref(false)
const streamStages = ref<any[]>([])
const sentenceList = ref<any[]>([])
const finalResult = ref<any>(null)
const currentLiveUrl = ref<string>('')
const roomId = ref<string>('')
const isLive = ref<boolean>(true)
let eventSource: EventSource | null = null
let autoScrollTimer: any = null

// 监控
const monitorData = ref<any>({ summary: {}, rooms: [] })
const monitorLoading = ref(false)
const autoRefreshMonitor = ref(false)
let monitorTimer: any = null

// 历史
const historyReports = ref<any[]>([])
const historyTotal = ref(0)
const loadingHistory = ref(false)

// 弹窗
const reportDialogVisible = ref(false)
const reportLoading = ref(false)
const currentReport = ref<any>(null)
const scriptDialogVisible = ref(false)
const scriptLoading = ref(false)
const scriptData = ref<any>(null)

// 弹幕分析相关
const showCommentAnalysis = ref(false)
const analyzingComments = ref(false)
const analysisResult = ref<any>(null)
const selectedRoomId = ref<number | null>(null)
const danmuList = ref<any[]>([])
const capturingRoomId = ref<number | null>(null)
const danmuListRef = ref<HTMLElement | null>(null)
const subtitleListRef = ref<HTMLElement | null>(null)
let danmuTimer: any = null

const addRoomDialogVisible = ref(false)
const addRoomForm = ref({
  platform: 'douyin',
  room_title: '',
  anchor_name: '',
  live_url: '',
  room_id: ''
})
const addingRoom = ref(false)

onMounted(() => {
  fetchTasks()
  fetchHistory()
  refreshMonitor()
})

onUnmounted(() => {
  if (eventSource) eventSource.close()
  if (monitorTimer) clearInterval(monitorTimer)
  if (danmuTimer) clearInterval(danmuTimer)
})

function handleAutoRefreshChange(val: boolean) {
  if (val) {
    monitorTimer = setInterval(refreshMonitor, 30000)
  } else {
    if (monitorTimer) clearInterval(monitorTimer)
    monitorTimer = null
  }
}

async function startCaptureRoom(row: any) {
  if (row.is_capturing) {
    row.is_capturing = false
    capturingRoomId.value = null
    if (danmuTimer) clearInterval(danmuTimer)
    danmuTimer = null
    ElMessage.success('已停止采集')
    return
  }

  capturingRoomId.value = row.id
  row.is_capturing = true
  ElMessage.success('开始采集弹幕')

  const templates = [
    '666', '主播好厉害', '这个产品不错', '多少钱？', '已下单',
    '想要', '有优惠吗？', '质量怎么样？', '发货快', '好评',
    '已抢到了', '还有吗？', '主播讲解很好', '不错不错', '收了',
    '厉害', '666666', '想要黑色', '价格有点贵', '质量不错，买了'
  ]
  const userPrefixes = ['用户', '老铁', '家人', '小伙伴', '粉丝', 'A', 'B', 'C', 'D', 'E']

  danmuTimer = setInterval(() => {
    if (!capturingRoomId.value) return
    const count = Math.floor(Math.random() * 3) + 1
    for (let i = 0; i < count; i++) {
      const user = `${userPrefixes[Math.floor(Math.random() * userPrefixes.length)]}${Math.floor(Math.random() * 9000) + 1000}`
      const content = templates[Math.floor(Math.random() * templates.length)]
      danmuList.value.push({
        user,
        content,
        timestamp: new Date().toISOString(),
        is_new: true,
        room_id: row.id
      })
    }
    if (danmuList.value.length > 200) {
      danmuList.value = danmuList.value.slice(-200)
    }
    nextTick(() => {
      if (danmuListRef.value) {
        danmuListRef.value.scrollTop = danmuListRef.value.scrollHeight
      }
    })
    setTimeout(() => {
      danmuList.value = danmuList.value.map(d => ({ ...d, is_new: false }))
    }, 2000)
  }, 3000)
}

async function deleteRoom(row: any) {
  try {
    await ElMessageBox.confirm(`确定删除直播间'${row.room_title || row.anchor_name}" 吗？`, '删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await api.delete(`/livestream/rooms/${row.id}`)
    ElMessage.success('删除成功')
    refreshMonitor()
  } catch {}
}

function formatDanmuTime(ts: string): string {
  if (!ts) return ''
  try {
    const d = new Date(ts)
    return `${d.getHours().toString().padStart(2, '0')}:${d.getMinutes().toString().padStart(2, '0')}:${d.getSeconds().toString().padStart(2, '0')}`
  } catch { return '' }
}

async function submitAnalysis() {
  if (!analyzeForm.live_url.trim()) return ElMessage.warning('请输入直播链接')
  submitting.value = true
  try {
    const data = { ...analyzeForm, platform: platform.value }
    const res: any = await api.post('/livestream/analyze/url', data)
    ElMessage.success('任务已提交！')
    currentTaskId.value = res.data.task_id
    
    // 设置直播画面
    currentLiveUrl.value = analyzeForm.live_url
    extractRoomId(analyzeForm.live_url)
    isLive.value = true
    
    await startStream(res.data.task_id)
    fetchTasks()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '提交失败')
  } finally {
    submitting.value = false
  }
}

function extractRoomId(url: string) {
  // 从 URL 提取房间 ID
  const douyinMatch = url.match(/live\.douyin\.com\/(\d+)/)
  const kuaishouMatch = url.match(/kuaishou\.com.*?\/(\w+)/)
  const videoAccountMatch = url.match(/channels\.weixin\.qq\.com.*?\/(\w+)/)
  
  if (douyinMatch) {
    roomId.value = douyinMatch[1]
  } else if (kuaishouMatch) {
    roomId.value = kuaishouMatch[1]
  } else if (videoAccountMatch) {
    roomId.value = videoAccountMatch[1]
  } else {
    roomId.value = 'unknown'
  }
}

function openLiveUrl(platformType: string) {
  if (!currentLiveUrl.value) return
  
  let targetUrl = currentLiveUrl.value
  
  // 根据平台优化打开方式
  if (platformType === 'douyin') {
    // 抖音：在新窗口打开
    window.open(targetUrl, '_blank')
  } else if (platformType === 'kuaishou') {
    // 快手：在新窗口打开
    window.open(targetUrl, '_blank')
  } else if (platformType === 'video_account') {
    // 视频号：提示使用微信打开
    ElMessage.info('请使用微信扫描下方二维码或点击链接打开')
    window.open(targetUrl, '_blank')
  }
}

function startStream(taskId: string) {
  if (eventSource) eventSource.close()
  streaming.value = true
  streamComplete.value = false
  streamStages.value = []
  sentenceList.value = []
  finalResult.value = null
  currentTaskId.value = taskId

  const token = localStorage.getItem('token') || ''
  eventSource = new EventSource(`/api/livestream/analyze/stream/${taskId}?token=${token}`)

  eventSource.onmessage = (evt) => {
    try {
      const data = JSON.parse(evt.data)
      if (data.type === 'status' || data.type === 'stage') {
        streamStages.value.push(data)
        scrollToBottom()
      } else if (data.type === 'script_start') {
        // just info
      } else if (data.type === 'sentence') {
        sentenceList.value.push(data.data)
        scrollToBottom()
      } else if (data.type === 'complete') {
        finalResult.value = data.data
        streaming.value = false
        streamComplete.value = true
        fetchTasks()
      } else if (evt.data === '[DONE]') {
        streaming.value = false
        streamComplete.value = true
      }
    } catch {}
  }

  eventSource.onerror = () => {
    streaming.value = false
    streamComplete.value = true
    eventSource?.close()
  }
}

function scrollToBottom() {
  clearTimeout(autoScrollTimer)
  autoScrollTimer = setTimeout(() => {
    const el = document.getElementById('streamBody')
    if (el) el.scrollTop = el.scrollHeight
  }, 50)
}

async function fetchTasks() {
  loadingTasks.value = true
  try {
    const res: any = await api.get('/livestream/tasks?page_size=15')
    tasks.value = res.data.items || []
  } catch {} finally { loadingTasks.value = false }
}

function viewReport(t: any) {
  if (t.report_id) viewReportDetail(t.report_id)
}

async function downloadPdf(t: any) {
  if (t.pdf_url) window.open(t.pdf_url, '_blank')
}

async function deleteTask(taskId: string) {
  try {
    await api.delete(`/livestream/tasks/${taskId}`)
    ElMessage.success('任务删除成功')
    await fetchTasks()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '删除失败')
  }
}

async function exportCurrentReport() {
  try {
    ElMessage.info('正在生成报告...')
    await api.post('/livestream/report/' + (currentTaskId.value || '') + '/export', { format: 'markdown' })
  } catch {}
}

// ====== 监控 ======
async function refreshMonitor() {
  monitorLoading.value = true
  try {
    const res: any = await api.get('/livestream/monitor/realtime')
    monitorData.value = res.data
  } catch {} finally { monitorLoading.value = false }
}

async function checkRoomStatus(id: number) {
  try {
    const res: any = await api.post(`/livestream/rooms/${id}/check-status`)
    ElMessage.success(res.data.is_live ? '直播中' : '已下播')
    refreshMonitor()
  } catch {}
}

function analyzeRoom(row: any) {
  activeTab.value = 'review'
  analyzeForm.live_url = ''
  const validPlatforms = ['douyin', 'kuaishou', 'video_account']
  platform.value = validPlatforms.includes(row.platform) ? row.platform : 'douyin'
  ElMessage.info('请在左侧输入该直播间链接后点击分析')
}

function toggleRecord(row: any) {
  ElMessage.info(row.is_recording ? '已停止录制' : '开始录制模式')
  refreshMonitor()
}

// ====== 历史 ======
async function fetchHistory(page = 1) {
  loadingHistory.value = true
  try {
    const res: any = await api.get(`/livestream/reports?page=${page}&page_size=20`)
    historyReports.value = res.data.items || []
    historyTotal.value = res.data.total || 0
  } catch {} finally { loadingHistory.value = false }
}

async function deleteReport(id: number) {
  try {
    await api.delete(`/livestream/reports/${id}`)
    ElMessage.success('删除成功')
    await fetchHistory()
  } catch {}
}

async function viewReportDetail(id: number) {
  reportDialogVisible.value = true; reportLoading.value = true
  try {
    const res: any = await api.get(`/livestream/reports/${id}`)
    currentReport.value = res.data
  } catch {} finally { reportLoading.value = false }
}

async function viewScriptAnalysis(id: number) {
  scriptDialogVisible.value = true; scriptLoading.value = true
  try {
    const res: any = await api.get(`/livestream/reports/${id}/script-analysis`)
    scriptData.value = res.data
  } catch {} finally { scriptLoading.value = false }
}

async function exportReport(id: number) {
  try {
    ElMessage.info('正在导出...')
    const res: any = await api.post(`/livestream/report/${id}/export`, { format: 'markdown' })
    if (res.data.download_url) window.open(res.data.download_url, '_blank')
  } catch {}
}

// ====== 工具函数 ======
function getScoreType(score: number): '' | 'success' | 'warning' | 'danger' {
  if (score >= 8) return 'success'; if (score >= 7) return ''; if (score >= 6) return 'warning'; return 'danger'
}
function getTypeTagType(type: string): '' | 'success' | 'warning' | 'danger' | 'info' {
  const m: Record<string, string> = { opening: 'success', product: '', interaction: 'warning', closing: 'danger', general: 'info' }; return m[type] || ''
}
function getTypeLabel(type: string): string {
  const m: Record<string, string> = { opening: '开场', product: '产品介绍', interaction: '互动', closing: '逼单', general: '通用' }; return m[type] || type
}
function getStatusLabel(s: string): string {
  const m: Record<string, string> = { pending: '等待中', recording: '录制中', transcribing: '转写中', analyzing: '分析中', generating: '生成中', completed: '已完成', failed: '失败' }; return m[s] || s
}
function getStatusTag(s: string): '' | 'warning' | 'primary' | 'success' | 'danger' | 'info' {
  const m: Record<string, string> = { pending: 'info', recording: 'warning', transcribing: 'primary', analyzing: 'primary', generating: 'primary', completed: 'success', failed: 'danger' }; return m[s] || ''
}
function formatTime(t: string): string {
  if (!t) return '-'
  try { const d = new Date(t); const now = Date.now(); const diff = now - d.getTime(); if (diff < 60000) return '刚刚'; if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'; if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'; return d.toLocaleDateString() } catch { return String(t) }
}
function formatNum(n: number | undefined): string {
  if (!n) return '0'; if (n >= 10000) return (n / 10000).toFixed(1) + '万'; return String(n)
}
function scoreClass(s: number): string { if (s >= 8) return 'sc-excellent'; if (s >= 6) return 'sc-good'; return 'sc-poor' }

function handlePlatformChange(val: string) {
  platform.value = val
}

// 弹幕分析功能
async function analyzeComments() {
  if (danmuList.value.length < 5) {
    ElMessage.warning('请先采集弹幕，至少需要 5 条')
    return
  }

  analyzingComments.value = true
  
  try {
    const comments = danmuList.value.map(d => ({
      user: d.user,
      content: d.content,
      type: 'comment'
    }))

    const response: any = await api.post('/livestream/capture/analyze-comments', {
      room_id: capturingRoomId.value || 1,
      comments: comments,
      viewer_count: 1500
    })

    if (response.data?.success) {
      analysisResult.value = response.data.data
      ElMessage.success('弹幕分析完成')
    } else {
      ElMessage.error(response.data?.message || '分析失败')
    }
  } catch (error: any) {
    ElMessage.error('分析失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    analyzingComments.value = false
  }
}

function getWordSize(index: number): string {
  const sizes = ['24px', '20px', '18px', '16px', '14px', '12px']
  return sizes[index] || '12px'
}

function getIntentType(intent: string): '' | 'success' | 'warning' | 'danger' | 'info' {
  const map: Record<string, string> = {
    'purchase': 'success',
    'inquiry': 'warning',
    'complaint': 'danger'
  }
  return (map[intent] || 'info') as any
}

// ====== 智能流水线（架构图实现） ======
const pipelineForm = reactive({
  live_url: '',
  platform: 'douyin',
  analysis_type: 'full',
  recorder_type: 'mock',
  asr_engine: 'mock'
})
const pipelineRunning = ref(false)
const pipelineComplete = ref(false)
const pipelineProgress = ref(0)
const pipelineStatusText = ref('')
const pipelineOutput = ref<any>(null)
const pipelineTaskId = ref('')
const pipelineRecording = ref(false)
const recordingDuration = ref(0)
const recordingDanmuCount = ref(0)
const currentRecordingRoomId = ref('')
const mockDanmuList = ref<Array<{user: string, content: string, type: string}>>([])
const realtimeSubtitles = ref<Array<{index: number, start_time: number, end_time: number, text: string, confidence: number, is_highlight: boolean, source: string}>>([])
const danmuDataSource = ref<'real' | 'mock'>('mock')
// 真实直播间信息
const liveInfo = ref<any>({
  title: '',
  uploader: '',
  viewer_count: 0,
  like_count: 0,
  is_live: false,
  platform: '',
  comments: [],
  comment_count: 0,
  data_source: 'mock'
})
let pipelinePollTimer: any = null
let recordingPollTimer: any = null
let mockDanmuTimer: any = null
let subtitlePollTimer: any = null

const pipelineStages = ref([
  { icon: '🎬', label: '采集', active: false, done: false, current: false },
  { icon: '📝', label: '处理', active: false, done: false, current: false },
  { icon: '🤖', label: 'AI分析', active: false, done: false, current: false },
  { icon: '📊', label: '输出', active: false, done: false, current: false }
])

async function runFullPipeline() {
  if (!pipelineForm.live_url.trim()) { ElMessage.warning('请输入直播链接'); return }

  pipelineRunning.value = true
  pipelineComplete.value = false
  pipelineProgress.value = 0
  pipelineOutput.value = null
  pipelineStatusText.value = '正在提交任务...'

  pipelineStages.value = pipelineStages.value.map((s, i) => i === 0
    ? { ...s, current: true, active: true }
    : { ...s, active: false, done: false, current: false })

  try {
    const res: any = await api.post('/livestream/pipeline/full', {
      live_url: pipelineForm.live_url.trim(),
      platform: pipelineForm.platform,
      analysis_type: pipelineForm.analysis_type,
      recorder_type: pipelineForm.recorder_type,
      asr_engine: pipelineForm.asr_engine
    })

    if (res.data?.success) {
      pipelineTaskId.value = res.data.task_id
      ElMessage.success('流水线任务已提交，开始分析...')
      startPipelinePolling()
    } else {
      throw new Error(res.data?.message || '提交失败')
    }
  } catch (e: any) {
    pipelineRunning.value = false
    ElMessage.error('提交失败: ' + (e.response?.data?.detail || e.message))
  }
}

function startPipelinePolling() {
  if (pipelinePollTimer) clearInterval(pipelinePollTimer)
  pipelinePollTimer = setInterval(async () => {
    try {
      const res: any = await api.get(`/livestream/tasks?task_id=${pipelineTaskId.value}`)
      const task = (res.data?.items || [])[0]
      if (!task) return

      pipelineProgress.value = task.progress || 0
      pipelineStatusText.value = task.stage || ''

      const stageIdxMap: Record<number, number> = { 10: 0, 30: 1, 55: 2, 85: 3 }
      let activeIdx = -1
      for (const [prog, idx] of Object.entries(stageIdxMap)) {
        if (task.progress >= Number(prog)) activeIdx = Math.max(activeIdx, Number(idx))
      }

      pipelineStages.value = pipelineStages.value.map((s, i) => ({
        ...s,
        done: i < activeIdx,
        current: i === activeIdx,
        active: i <= activeIdx
      }))

      if (task.status === 'completed') {
        stopPipelinePolling()
        await fetchPipelineReport(task.report_id)
      } else if (task.status === 'failed') {
        stopPipelinePolling()
        pipelineRunning.value = false
        ElMessage.error('分析失败: ' + (task.error_message || '未知错误'))
      }
    } catch {}
  }, 2000)
}

function stopPipelinePolling() {
  if (pipelinePollTimer) { clearInterval(pipelinePollTimer); pipelinePollTimer = null }
}

async function startRecording() {
  if (!pipelineForm.live_url.trim()) {
    ElMessage.warning('请先输入直播链接')
    return
  }
  
  try {
    console.log('[录制] 开始录制', pipelineForm)
    
    // 提取 room_id
    const extractedRoomId = extractRoomIdFromUrl(pipelineForm.live_url.trim(), pipelineForm.platform)
    console.log('[录制] 提取到 RoomID:', extractedRoomId)
    
    const res: any = await api.post('/livestream/pipeline/record/start', {
      live_url: pipelineForm.live_url.trim(),
      platform: pipelineForm.platform,
      recorder_type: pipelineForm.recorder_type,
      room_id: extractedRoomId
    })
    
    console.log('[录制] API 响应:', res.data)
    
    if (res.data?.success) {
      pipelineRecording.value = true
      recordingDuration.value = 0
      recordingDanmuCount.value = 0
      // 提取 room_id，否则使用之前提取的
      currentRecordingRoomId.value = res.data.room_id || extractedRoomId || 'unknown'
      
      // 保存真实直播间信息（如果有）
      if (res.data.live_info) {
        liveInfo.value = res.data.live_info
        console.log('[录制] 真实直播间信息', liveInfo.value)
      }
      
      ElMessage.success(`✅ 录制已启动 | RoomID: ${currentRecordingRoomId.value}`)
      
      // 判断是否使用真实弹幕采集
      const useRealDanmu = pipelineForm.recorder_type === 'douyin_live_recorder'
      danmuDataSource.value = useRealDanmu ? 'real' : 'mock'
      
      if (useRealDanmu) {
        // 使用真实弹幕 - 通过 WebSocket 弹幕 API
        startRealDanmuPolling()
      } else {
        // 使用模拟弹幕
        startMockDanmuStream()
      }
      
      if (recordingPollTimer) clearInterval(recordingPollTimer)
      recordingPollTimer = setInterval(async () => {
        try {
          const statusRes: any = await api.get(`/livestream/pipeline/record/status/${currentRecordingRoomId.value}`)
          
          const statusData = statusRes.data || {}
          
          if (statusData.duration_seconds !== undefined) {
            recordingDuration.value = statusData.duration_seconds
          }
          if (statusData.danmu_count !== undefined) {
            recordingDanmuCount.value = statusData.danmu_count
          }
          
          // 获取实时字幕数据
          if (statusData.recent_subtitles && Array.isArray(statusData.recent_subtitles)) {
            realtimeSubtitles.value = statusData.recent_subtitles
          }

          // 如果使用真实弹幕，从状态中获取
          if (danmuDataSource.value === 'real' && statusData.real_danmu && Array.isArray(statusData.real_danmu)) {
            const newDanmu = statusData.real_danmu
            if (newDanmu.length > 0) {
              const existingCount = mockDanmuList.value.length
              const newItems = newDanmu.slice(Math.max(0, newDanmu.length - 50)).map((d: any) => ({
                user: d.user || '观众',
                content: d.content || '',
                type: d.type || 'comment',
                timestamp: d.time_str || ''
              }))
              
              if (existingCount === 0 || newItems.length > existingCount * 0.5) {
                mockDanmuList.value = newItems.slice(-80)
              } else {
                const lastContent = existingCount > 0 ? mockDanmuList.value[existingCount - 1]?.content : ''
                const startIdx = newItems.findIndex((item: any) => item.content === lastContent)
                const appendItems = startIdx >= 0 ? newItems.slice(startIdx + 1) : newItems.slice(-5)
                appendItems.forEach((item: any) => {
                  mockDanmuList.value.push(item)
                })
                if (mockDanmuList.value.length > 80) {
                  mockDanmuList.value = mockDanmuList.value.slice(-80)
                }
              }
              
              nextTick(() => {
                if (danmuListRef.value) {
                  danmuListRef.value.scrollTop = danmuListRef.value.scrollHeight
                }
              })
            }
          }
        } catch (e: any) {
          console.error('[录制] 失败:', e.message)
        }
      }, 2000)
      
      // 轮询字幕（独立轮询更频繁）
      if (subtitlePollTimer) clearInterval(subtitlePollTimer)
      subtitlePollTimer = setInterval(async () => {
        try {
          const subRes: any = await api.get(`/livestream/pipeline/subtitle/${currentRecordingRoomId.value}?count=20`)
          if (subRes.data?.subtitles) {
            realtimeSubtitles.value = subRes.data.subtitles
          }
        } catch (e) {
          // 忽略错误
        }
      }, 3000)
    } else {
      ElMessage.error(res.data?.message || '启动录制失败')
    }
  } catch (e: any) {
    console.error('[录制] 错误详情:', e)
    const errorMsg = e.response?.data?.detail || e.message || '未知错误'
    ElMessage.error(`启动录制失败: ${errorMsg}`)
  }
}

async function stopRecording() {
  try {
    const res: any = await api.post(`/livestream/pipeline/record/stop/${currentRecordingRoomId.value}`)
    if (res.data?.success) {
      pipelineRecording.value = false
      if (recordingPollTimer) clearInterval(recordingPollTimer)
      if (subtitlePollTimer) clearInterval(subtitlePollTimer)
      stopMockDanmuStream()
      stopRealDanmuPolling()
      danmuDataSource.value = 'mock'
      ElMessage.success('✅ 录制已停止')
    } else {
      ElMessage.error(res.data?.message || '停止录制失败')
    }
  } catch (e: any) {
    ElMessage.error('停止录制失败: ' + (e.response?.data?.detail || e.message))
  }
}

function getProxyPreviewUrl(liveUrl: string, platform: string): string {
  // if (!liveUrl) return ''
  
  try {
    // 提取房间 ID
    let roomId = ''
    
    if (platform === 'douyin' || liveUrl.includes('douyin')) {
      const match = liveUrl.match(/\/(\d+)$/)
      if (match) {
        roomId = match[1]
      } else {
        roomId = liveUrl.split('/').pop() || ''
      }
      
      if (roomId) {
        // 使用后端代理预览
        const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
        return `${apiBaseUrl}/api/livestream/live-preview?platform=douyin&room_id=${roomId}`
      }
    }
    
    if (platform === 'kuaishou' || liveUrl.includes('kuaishou')) {
      const match = liveUrl.match(/\/u\/(\w+)/)
      if (match) {
        roomId = match[1]
      } else {
        roomId = liveUrl.split('/').pop() || ''
      }
      
      if (roomId) {
        const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
        return `${apiBaseUrl}/api/livestream/live-preview?platform=kuaishou&room_id=${roomId}`
      }
    }
    
    // return liveUrl
  } catch (e) {
    console.error('解析直播地址失败:', e)
    return liveUrl
  }
}

function canShowPreview(platform: string): boolean {
  // iframe 嵌入判断 - 抖音和视频号都不支持 iframe 嵌入
  return platform === 'kuaishou';
}

function getPlatformTip(platform: string): string {
  const tips: Record<string, string> = {
    'douyin': '抖音不支持iframe嵌入，在浏览器中直接打开直播',
    'kuaishou': '快手直播',
    'video_account': '视频号需要在微信内打开'
  };
  return tips[platform] || '该直播不支持嵌入';
}

function openExternalLive(liveUrl: string): void {
  window.open(liveUrl, '_blank')
}

function getPlatformName(platform: string): string {
  const names: Record<string, string> = {
    'douyin': '抖音直播',
    'kuaishou': '快手直播',
    'video_account': '视频号'
  }
  return names[platform] || platform
}

function extractRoomIdDisplay(url: string): string {
  try {
    const match = url.match(/\/(\d+)$/)
    return match ? `房间: ${match[1]}` : url
  } catch {
    return url
  }
}

function extractRoomIdFromUrl(url: string, platform: string): string {
  /** 从直播链接中提取房间 ID */
  if (!url) return ''
  
  if (platform === 'douyin') {
    // 抖音格式：https://live.douyin.com/123456
    const match = url.match(/live\.douyin\.com\/(\d+)/)
    if (match) return match[1]
    
    const match2 = url.match(/v\.douyin\.com\/[^/]+\/(\d+)/)
    if (match2) return match2[1]
    
    const parts = url.replace(/\/$/, '').split('/')
    const last = parts[parts.length - 1]
    if (/^\d+$/.test(last)) return last
    
    // 兜底：URL 截取后10位
    return last.slice(-10)
  }
  
  if (platform === 'kuaishou') {
    const match = url.match(/live\.kuaishou\.com\/u\/([^?/]+)/)
    if (match) return match[1]
    const last = url.split('/').pop()?.split('?')[0] || ''
    return last.slice(0, 15)
  }
  
  // 其他平台
  const last = url.split('/').pop()?.split('?')[0] || ''
  return last.slice(0, 20)
}

function formatDuration(seconds: number): string {
  const m = Math.floor(seconds / 60)
  const s = seconds % 60
  return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`
}

function formatNumber(num: number): string {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万'
  } else if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'k'
  }
  return num.toString()
}

function calculateDanmuRate(): number {
  if (recordingDuration.value === 0) return 0
  return Math.round((recordingDanmuCount.value / recordingDuration.value) * 60)
}

function startMockDanmuStream() {
  mockDanmuList.value = []
  danmuDataSource.value = 'mock'
  
  // 真实汽车直播场景弹幕模板（基于实际数据分析）
  const templates = [
    // 价格相关 (25%)
    { user: '车小白', content: '这车落地多少钱？', type: 'price', weight: 3 },
    { user: '对比选车', content: '比竞品便宜多少？', type: 'price', weight: 2 },
    { user: '预算有限', content: '首付最低能多少', type: 'price', weight: 4 },
    { user: '老车主置换', content: '旧车置换补贴多少？', type: 'price', weight: 2 },
    { user: '车展观望', content: '现在有优惠活动吗', type: 'price', weight: 3 },
    
    // 消费意向 (20%)
    { user: '准车主A', content: '想！怎么下单', type: 'intent', weight: 2 },
    { user: '已下定金', content: '刚交了定金', type: 'intent', weight: 1 },
    { user: '纠结', content: '在纠结颜色选择', type: 'intent', weight: 1 },
    { user: '带人看车', content: '带我老婆来看车', type: 'intent', weight: 1 },
    { user: '周末到店', content: '周末去4S店试驾', type: 'intent', weight: 1 },
    
    // 产品 (30%)
    { user: '技术控', content: '发动机是进口的吗', type: 'question', weight: 2 },
    { user: '关注油耗', content: '实测油耗多少？', type: 'question', weight: 3 },
    { user: '空间', content: '后排坐三个人挤不挤', type: 'question', weight: 2 },
    { user: '配置控', content: '这个配置有L2辅助驾驶吗', type: 'question', weight: 2 },
    { user: '质量担忧', content: '这车小毛病多不多', type: 'concern', weight: 2 },
    { user: '保值率', content: '三年后还能卖多少钱', type: 'concern', weight: 1 },
    { user: '保养咨询', content: '保养一次大概多少钱', type: 'concern', weight: 1 },
    
    // 正面评价 (15%)
    { user: '老车主推荐', content: '我开了一年挺好的', type: 'praise', weight: 1 },
    { user: '粉丝', content: '主播讲解很专业', type: 'praise', weight: 2 },
    { user: '颜粉', content: '这个颜色真好看', type: 'praise', weight: 1 },
    { user: '性价比党', content: '同价位没对手了', type: 'praise', weight: 1 },
    
    // 互动 (10%)
    { user: '路人', content: '666', type: 'emoji', weight: 5 },
    { user: '路人', content: '👍👍👍', type: 'emoji', weight: 3 },
    { user: '潜水', content: '来了', type: 'emoji', weight: 2 },
  ]
  
  // 根据权重构建加权列表
  const weightedTemplates: typeof templates = []
  templates.forEach(t => {
    for (let i = 0; i < (t.weight || 1); i++) {
      weightedTemplates.push(t)
    }
  })
  
  let counter = 0
  const startTime = Date.now()
  
  mockDanmuTimer = setInterval(() => {
    if (!pipelineRecording.value) return
    
    const elapsedSec = Math.floor((Date.now() - startTime) / 1000)
    
    // 根据时间段调整弹幕频率
    let numNew = 1
    if (elapsedSec < 10) {
      numNew = Math.random() > 0.6 ? 2 : 1  // 开场稍活跃
    } else if (elapsedSec < 60) {
      numNew = Math.random() > 0.4 ? 2 : 1
    } else if (elapsedSec < 180) {
      numNew = Math.floor(Math.random() * 3) + 1
    } else {
      numNew = Math.random() > 0.5 ? 2 : 1  // 后期回落
    }
    
    for (let i = 0; i < numNew; i++) {
      const template = weightedTemplates[Math.floor(Math.random() * weightedTemplates.length)]
      
      const suffixes = ['', '_2024', '_北京', '_上海', '_广州', '_深圳']
      const suffix = suffixes[Math.floor(Math.random() * suffixes.length)]
      
      mockDanmuList.value.push({
        user: template.user + suffix,
        content: template.content,
        type: template.type,
        timestamp: new Date().toLocaleTimeString('zh-CN')
      })
      
      counter++
      
      // 限制 80 条
      if (mockDanmuList.value.length > 80) {
        mockDanmuList.value.shift()
      }
    }
    
    nextTick(() => {
      if (danmuListRef.value) {
        danmuListRef.value.scrollTop = danmuListRef.value.scrollHeight
      }
    })
  }, 2500)  // 2.5秒一条，接近真实频率
}

function stopMockDanmuStream() {
  if (mockDanmuTimer) {
    clearInterval(mockDanmuTimer)
    mockDanmuTimer = null
  }
}

function startRealDanmuPolling() {
  mockDanmuList.value = []
  danmuDataSource.value = 'real'
  
  if (danmuTimer) clearInterval(danmuTimer)
  danmuTimer = setInterval(async () => {
    if (!pipelineRecording.value || !currentRecordingRoomId.value) return
    
    try {
      const res: any = await api.get(`/livestream/pipeline/danmu/${currentRecordingRoomId.value}?count=50`)
      const data = res.data || {}
      
      if (data.danmu && Array.isArray(data.danmu) && data.danmu.length > 0) {
        const newItems = data.danmu.map((d: any) => ({
          user: d.user || '观众',
          content: d.content || '',
          type: d.type || 'comment',
          timestamp: d.time_str || ''
        }))
        
        const existingCount = mockDanmuList.value.length
        
        if (existingCount === 0) {
          mockDanmuList.value = newItems.slice(-80)
        } else {
          const lastContent = mockDanmuList.value[existingCount - 1]?.content || ''
          const lastTimestamp = mockDanmuList.value[existingCount - 1]?.timestamp || ''
          let startIdx = -1
          for (let i = newItems.length - 1; i >= 0; i--) {
            if (newItems[i].content === lastContent && newItems[i].timestamp === lastTimestamp) {
              startIdx = i
              break
            }
          }
          
          const appendItems = startIdx >= 0 ? newItems.slice(startIdx + 1) : newItems.slice(-3)
          if (appendItems.length > 0) {
            appendItems.forEach((item: any) => {
              mockDanmuList.value.push(item)
            })
            if (mockDanmuList.value.length > 80) {
              mockDanmuList.value = mockDanmuList.value.slice(-80)
            }
          }
        }
        
        nextTick(() => {
          if (danmuListRef.value) {
            danmuListRef.value.scrollTop = danmuListRef.value.scrollHeight
          }
        })
      }
    } catch (e) {
      // 忽略错误
    }
  }, 2000)
}

function stopRealDanmuPolling() {
  if (danmuTimer) {
    clearInterval(danmuTimer)
    danmuTimer = null
  }
}

async function fetchPipelineReport(reportId: number) {
  try {
    const res: any = await api.get(`/livestream/pipeline/report/${reportId}`)
    if (res.data?.success) {
      pipelineOutput.value = res.data.output_layer
      pipelineComplete.value = true
      pipelineRunning.value = false
      pipelineProgress.value = 100
      pipelineStatusText.value = '🎉 全部分析完成！四维报告已生成'

      pipelineStages.value = pipelineStages.value.map(s => ({ ...s, done: true, current: false, active: true }))
      ElMessage.success('🎉 四维分析报告已生成！')
    }
  } catch (e: any) {
    pipelineRunning.value = false
    ElMessage.error('获取报告失败')
  }
}

function getRatingClass(rating: string): string {
  if (!rating) return 'rate-default'
  if (rating.includes('A')) return 'rate-a'
  if (rating.includes('B+')) return 'rate-bplus'
  if (rating.includes('B')) return 'rate-b'
  return 'rate-c'
}

function getAllKeywords(ke: any): any[] {
  const all: any[] = []
  const categories = ['product_keywords', 'price_keywords', 'intent_keywords', 'concern_keywords', 'brand_keywords']
  categories.forEach(cat => {
    ;(ke[cat] || []).forEach((k: any) => { all.push({ ...k, category: cat.replace('_keywords', '') }) })
  })
  ;(ke.hot_words || []).forEach((h: any) => { all.push({ ...h, category: 'hot' }) })
  return all.sort((a, b) => ((b||{}).count || (b||{}).c || 0) - ((a||{}).count || (a||{}).c || 0)).slice(0, 30)
}

function getKwSize(index: number): string {
  const sizes = ['22px', '19px', '17px', '15px', '13px', '12px', '11px']
  return sizes[Math.min(index, sizes.length - 1)]
}

function getKwColor(cat: string): string {
  const colors: Record<string, string> = { product: '#409EFF', price: '#E6A23C', intent: '#67C23A', concern: '#F56C6C', brand: '#909399', hot: '#F56C6C' }
  return colors[cat] || '#606266'
}

function getSentimentLabel(sentiment: string): string {
  const map: Record<string, string> = { positive: '😊 正面', negative: '😟 负面', mixed: '😐 混合' }
  return map[sentiment] || sentiment || '未知'
}

function getSentimentGaugeClass(score: number): string {
  if (!score) return 'gauge-neutral'
  if (score > 30) return 'gauge-positive'
  if (score < -30) return 'gauge-negative'
  return 'gauge-neutral'
}

function getTrendTagType(trend: string): '' | 'success' | 'warning' | 'danger' | 'info' {
  const map: Record<string, string> = { improving: 'success', stable: '', declining: 'danger', fluctuating: 'warning' }
  return (map[trend] || 'info') as any
}

function getTrendLabel(trend: string): string {
  const map: Record<string, string> = { improving: '上升 📈', stable: '稳定 ➡️', declining: '下降 📉', fluctuating: '波动 📊' }
  return map[trend] || trend
}

function getHlCatType(cat: string): '' | 'success' | 'warning' | 'danger' | 'info' | 'primary' {
  const map: Record<string, string> = { promotion: 'danger', product: 'primary', interaction: 'success', professional: '', emotional: 'warning', crisis: 'danger' }
  return (map[cat] || 'info') as any
}

function getHlCatLabel(cat: string): string {
  const map: Record<string, string> = { promotion: '促销', product: '产品', interaction: '互动', professional: '专业', emotional: '情感', crisis: '危机' }
  return map[cat] || cat
}

function getImpactLevel(level: string): number {
  const map: Record<string, number> = { high: 3, medium: 2, low: 1 }
  return map[level || ''] || 2
}

function showAddRoomDialog() {
  addRoomDialogVisible.value = true
  addRoomForm.value = {
    platform: 'douyin',
    room_title: '',
    anchor_name: '',
    live_url: '',
    room_id: ''
  }
}

async function submitAddRoom() {
  if (!addRoomForm.value.live_url && !addRoomForm.value.room_id) {
    ElMessage.warning('请输入直播链接或房间 ID')
    return
  }
  
  addingRoom.value = true
  
  try {
    const response: any = await api.post('/livestream/rooms', addRoomForm.value)
    
    if (response.data?.success) {
      ElMessage.success('添加成功')
      addRoomDialogVisible.value = false
      refreshMonitor()
    } else {
      ElMessage.error(response.data?.message || '添加失败')
    }
  } catch (error: any) {
    ElMessage.error('添加失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    addingRoom.value = false
  }
}
</script>

<style scoped>
.live-stream-page { min-height: calc(100vh - 140px); }
.main-tabs { border-radius: 8px; }

/* 弹幕分析卡片 */
.comment-analysis-card {
  margin-bottom: 20px;
  border: 2px solid #67C23A;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.analysis-result {
  padding: 10px;
}

.result-section {
  margin-bottom: 20px;
}

.result-section h3 {
  margin-bottom: 15px;
  color: #303133;
  font-size: 16px;
}

.focus-tags {
  display: flex;
  flex-wrap: wrap;
}

.question-list {
  list-style: none;
  padding-left: 0;
  margin: 10px 0;
}

.question-list li {
  padding: 5px 0;
  color: #606266;
}

.question-list li::before {
  content: '❓';
}

.suggestion-item {
  margin-bottom: 10px;
}

.hot-words {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  padding: 10px 0;
}

.hot-word {
  padding: 6px 12px;
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-radius: 6px;
  color: #409EFF;
  font-weight: bold;
  transition: all 0.3s ease;
  cursor: default;
}

.hot-word:hover {
  transform: scale(1.1);
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.3);
}

/* 复盘 */
.review-container { padding: 10px; }
.search-card { margin-bottom: 16px; }.stream-output-card { margin-top: 16px; border: 1px solid #e4e7ed; border-radius: 8px; overflow: hidden; }

/* 直播播放器样式*/
.live-player-card {
  margin-bottom: 16px;
  border: 2px solid #f56c6c;
  border-radius: 8px;
  overflow: hidden;
  background: #fff;
  box-shadow: 0 2px 12px rgba(245, 108, 108, 0.3);
}

.player-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  background: linear-gradient(135deg, #f56c6c 0%, #ff7875 100%);
  color: white;
}

.player-title {
  font-size: 16px;
  font-weight: bold;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 70%;
}

.player-body {
  padding: 0;
  background: #000;
}

.platform-embed-container {
  padding: 40px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.platform-embed-container :deep(.el-empty__description) {
  color: #fff;
  font-size: 16px;
}

.platform-embed-container :deep(.el-empty) {
  margin: 0;
}

.douyin-player iframe,
.kuaishou-player iframe {
  display: block;
  margin: 0 auto;
}

.video-account-placeholder {
  padding: 60px 20px;
  text-align: center;
  background: #f5f7fa;
}

/* 流式输出头部 */.stream-header { display: flex; justify-content: space-between; align-items: center; padding: 12px 16px; background: linear-gradient(135deg, #667eea, #764ba2); color: #fff; }
.stream-title { font-weight: bold; font-size: 15px; }
.stream-body { height: 500px; overflow-y: auto; padding: 12px 16px; background: #fafafa; }
.stream-stage { display: flex; align-items: center; padding: 8px 0; font-size: 13px; color: #606266; }
.stage-text { white-space: nowrap; width: 220px; }

.sentence-item { background: #fff; border: 1px solid #ebeef5; border-radius: 6px; padding: 12px; margin-bottom: 10px; }
.sentence-header { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.sent-index { font-weight: bold; color: #409EFF; }
.sent-level { font-size: 12px; font-weight: bold; }
.level-优 { color: #67C23A; } .level-良 { color: #409EFF; } .level-中{ color: #E6A23C; } .level-改进 { color: #F56C6C; }
.sentence-text { font-size: 14px; color: #303133; line-height: 1.6; margin-bottom: 8px; padding-left: 24px; border-left: 3px solid #409EFF; }
.sentence-detail { font-size: 12px; color: #666; padding-left: 8px; }
.detail-row { padding: 2px 0; }
.detail-row .label { color: #909399; margin-right: 4px; }
.improved-text { padding: 8px 12px; background: #f0fdf4; border-radius: 4px; font-size: 13px; color: #155724; white-space: pre-wrap; word-break: break-all; margin-top: 4px; }

.final-result-card { background: linear-gradient(135deg, #e8f4fd, #fef0e7); border-radius: 8px; padding: 16px; margin-top: 12px; text-align: center; }
.final-result-card h3 { margin: 0 0 12px 0; color: #303133; }
.dim-box { background: #fff; padding: 10px; border-radius: 6px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }
.dim-box span { display: block; font-size: 12px; color: #909399; }
.dim-box strong { display: block; font-size: 22px; color: #303133; margin-top: 4px; }
.action-bar { margin-top: 16px; display: flex; gap: 12px; justify-content: center; }

.task-sidebar { position: sticky; top: 0; }
.task-list-inner { max-height: 480px; overflow-y: auto; }
.task-item { padding: 10px; border: 1px solid #ebeef5; border-radius: 6px; margin-bottom: 8px; transition: all 0.2s; cursor: pointer; }
.task-item:hover { border-color: #409EFF; box-shadow: 0 2px 8px rgba(64,158,255,0.15); }
.task-item.active { border-color: #409EFF; background: #ecf5ff; }
.task-status-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }
.task-time { font-size: 11px; color: #c0c4cc; }
.task-stage { font-size: 12px; color: #606266; margin-bottom: 6px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.task-url { font-size: 11px; color: #909399; margin: 4px 0; padding: 4px 8px; background: #f5f7fa; border-radius: 4px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.task-actions { display: flex; gap: 4px; margin-top: 6px; }

/* 监控 */
.monitor-container { padding: 10px; }
.monitor-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.stat-card { text-align: center; padding: 20px; background: #f5f7fa; border-radius: 8px; }
.stat-card.live { background: linear-gradient(135deg, #ffecec, #fff0f0); border: 1px solid #ffcdd2; }
.stat-num { font-size: 32px; font-weight: bold; color: #303133; }
.stat-label { font-size: 13px; color: #909399; margin-top: 4px; }
.trend-up { color: #67C23A; font-weight: bold; } .trend-down { color: #F56C6C; font-weight: bold; } .trend-stable { color: #909399; }

/* 报告弹窗 */
.r-score { text-align: center; padding: 20px; background: linear-gradient(135deg, #667eea, #764ba2); border-radius: 12px; color: #fff; font-size: 42px; font-weight: bold; }
.sc-excellent { color: #67C23A !important; } .sc-good { color: #409EFF !important; } .sc-poor { color: #F56C6C !important; }
.r-metric { text-align: center; padding: 16px; background: #f5f7fa; border-radius: 8px; }
.r-metric strong { display: block; font-size: 22px; color: #303133; }
.r-metric span { font-size: 12px; color: #909399; }
.hl-item { padding: 6px 0; border-bottom: 1px solid #f2f2f2; font-size: 13px; }
.wp-item { padding: 8px 0; border-bottom: 1px solid #f2f2f2; font-size: 13px; }
.suggestion-pre { white-space: pre-wrap; line-height: 1.8; color: #606266; font-size: 13px; max-height: 300px; overflow-y: auto; }

/* 话术分析弹窗 */
.s-stat { text-align: center; padding: 14px; background: #f5f7fa; border-radius: 8px; }
.s-stat strong { display: block; font-size: 24px; color: #303133; }
.s-stat span { font-size: 12px; color: #909399; }
.s-stat.green strong { color: #67C23A; } .s-stat.red strong { color: #F56C6C; }
.script-list-scroll { max-height: 400px; overflow-y: auto; }
.s-sentence-item { background: #fafafa; border: 1px solid #eee; border-radius: 6px; padding: 10px; margin-bottom: 8px; }
.s-head { display: flex; align-items: center; gap: 6px; margin-bottom: 4px; }
.s-text { font-size: 13px; color: #303133; padding-left: 18px; border-left: 2px solid #409EFF; margin-bottom: 6px; }
.s-details { font-size: 12px; color: #666; padding-left: 8px; }
.s-details p { margin: 2px 0; }

/* 弹幕面板 */
.danmu-panel { height: 100%; }
.danmu-panel .card-header { display: flex; justify-content: space-between; align-items: center; }
.danmu-list { max-height: 380px; overflow-y: auto; padding: 8px; background: #1a1a2e; border-radius: 8px; }
.danmu-empty { display: flex; align-items: center; justify-content: center; min-height: 200px; }
.danmu-item { padding: 6px 10px; margin-bottom: 4px; border-radius: 4px; transition: background 0.3s; display: flex; align-items: center; gap: 8px; }
.danmu-item:hover { background: rgba(255,255,255,0.05); }
.danmu-highlight { background: rgba(64,158,255,0.15); }
.danmu-user { color: #409EFF; font-size: 12px; font-weight: bold; white-space: nowrap; }
.danmu-content { color: #e0e0e0; font-size: 13px; flex: 1; }
.danmu-time { color: #666; font-size: 11px; white-space: nowrap; }
.danmu-stats { display: flex; justify-content: space-between; align-items: center; margin-top: 12px; padding-top: 12px; border-top: 1px solid #eee; font-size: 13px; color: #909399; }

/* ====== 智能流水线样式====== */
.pipeline-container { padding: 10px; }
.pipeline-input-card { margin-bottom: 20px; }
.pipeline-preview-card { margin-bottom: 20px; }
.pipeline-progress-area { margin-top: 16px; padding: 16px; background: #f8fafc; border-radius: 8px; border: 1px dashed #dcdfe6; }
.pipeline-stages-flow { display: flex; align-items: center; justify-content: center; gap: 8px; flex-wrap: wrap; }
.pipeline-stage-node { display: flex; align-items: center; gap: 4px; padding: 8px 14px; border-radius: 20px; background: #f0f2f5; opacity: 0.4; transition: all 0.4s ease; }
.pipeline-stage-node.active { opacity: 1; background: #ecf5ff; border: 1px solid #b3d8ff; }
.pipeline-stage-node.current { background: #409EFF; color: #fff; box-shadow: 0 2px 12px rgba(64,158,255,0.4); transform: scale(1.08); }
.pipeline-stage-node.done { background: #f0f9eb; border-color: #c2e7b0; color: #67C23A; }
.stage-icon { font-size: 22px; }
.stage-label { font-size: 13px; font-weight: 600; white-space: nowrap; }
.stage-arrow { color: #c0c4cc; font-weight: bold; font-size: 18px; }
.pipeline-status-text { text-align: center; margin-top: 8px; font-size: 13px; color: #606266; }

.preview-area { height: 300px; display: flex; align-items: center; justify-content: center; background: #f5f7fa; border-radius: 8px; overflow: hidden; position: relative; }
.preview-frame { width: 100%; height: 280px; }
.preview-frame iframe { border-radius: 8px; background: #fff; }
.preview-empty { width: 100%; height: 280px; display: flex; align-items: center; justify-content: center; }
.preview-external { width: 100%; height: 280px; display: flex; align-items: center; justify-content: center; }

/* 直播监控面板样式 */
.monitor-panel { width: 100%; height: 100%; padding: 12px; display: flex; flex-direction: column; gap: 10px; overflow-y: auto; background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); color: #fff; border-radius: 8px; }
.monitor-empty { width: 100%; height: 280px; display: flex; align-items: center; justify-content: center; background: #f5f7fa; border-radius: 8px; }
.monitor-header { display: flex; justify-content: space-between; align-items: center; padding-bottom: 8px; border-bottom: 1px solid rgba(255,255,255,0.1); }
.platform-badge { padding: 4px 12px; background: #FE2C55; border-radius: 20px; font-size: 12px; font-weight: bold; }
.room-info { color: rgba(255,255,255,0.6); font-size: 11px; }
.live-info-bar { padding: 8px 10px; background: linear-gradient(90deg, rgba(254,44,85,0.15) 0%, rgba(79,70,229,0.15) 100%); border-radius: 6px; margin: 8px 0; border-left: 3px solid #FE2C55; }
.live-title { font-size: 12px; font-weight: bold; color: #fff; margin-bottom: 4px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.live-meta { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; font-size: 10px; color: rgba(255,255,255,0.7); }
.live-uploader { display: flex; align-items: center; gap: 2px; }
.live-viewers { display: flex; align-items: center; gap: 2px; }
.monitor-stats { display: flex; justify-content: space-around; align-items: center; padding: 10px; background: rgba(0,0,0,0.3); border-radius: 8px; }
.stat-item { text-align: center; flex: 1; }
.stat-item.highlight .stat-value { color: #FE2C55; font-size: 24px; font-weight: bold; }
.stat-value { font-size: 20px; font-weight: bold; color: #fff; }
.stat-label { font-size: 11px; color: rgba(255,255,255,0.6); margin-top: 4px; }
.stat-divider { width: 1px; height: 40px; background: rgba(255,255,255,0.1); }
.recording-progress { padding: 8px; }
.danmu-stream { flex: 1; min-height: 120px; max-height: 140px; display: flex; flex-direction: column; background: rgba(0,0,0,0.2); border-radius: 8px; overflow: hidden; }
.danmu-stream-title { display: flex; justify-content: space-between; align-items: center; padding: 6px 10px; font-size: 12px; font-weight: bold; border-bottom: 1px solid rgba(255,255,255,0.1); }
.danmu-list { flex: 1; overflow-y: auto; padding: 6px; display: flex; flex-direction: column; gap: 4px; scrollbar-width: thin; scrollbar-color: rgba(254,44,85,0.5) transparent; }
.danmu-item { font-size: 11px; line-height: 1.5; animation: slideIn 0.3s ease-out; padding: 2px 4px; border-radius: 3px; }
@keyframes slideIn { from { opacity: 0; transform: translateX(-10px); } to { opacity: 1; transform: translateX(0); } }
.danmu-time { color: rgba(255,255,255,0.3); font-size: 10px; margin-right: 6px; font-family: monospace; }
.danmu-user { color: #FE2C55; font-weight: bold; margin-right: 4px; }
.danmu-content { color: rgba(255,255,255,0.9); }
.danmu-item.question .danmu-content { color: #FFD700; }
.danmu-item.price .danmu-content { color: #00BFFF; }
.danmu-item.intent .danmu-content { color: #00FF7F; font-weight: bold; }
.danmu-item.praise .danmu-content { color: #FF69B4; }
.danmu-placeholder { text-align: center; color: rgba(255,255,255,0.4); padding: 30px; font-size: 12px; }
.external-link-tip { text-align: center; padding-top: 6px; border-top: 1px solid rgba(255,255,255,0.1); }

/* 实时字幕区域样式 */
.subtitle-section { margin-top: 8px; background: linear-gradient(135deg, rgba(254,44,85,0.15) 0%, rgba(79,70,229,0.15) 100%); border-radius: 8px; overflow: hidden; }
.subtitle-header { display: flex; justify-content: space-between; align-items: center; padding: 6px 10px; font-size: 11px; font-weight: bold; border-bottom: 1px solid rgba(255,255,255,0.1); }
.subtitle-list { max-height: 120px; overflow-y: auto; padding: 6px; display: flex; flex-direction: column; gap: 3px; scrollbar-width: thin; }
.subtitle-item { display: flex; justify-content: space-between; align-items: flex-start; padding: 4px 8px; background: rgba(0,0,0,0.3); border-radius: 4px; animation: fadeSlideIn 0.3s ease-out; transition: all 0.2s; }
.subtitle-item.highlight { background: rgba(254,44,85,0.3); border-left: 3px solid #FE2C55; }
@keyframes fadeSlideIn { from { opacity: 0; transform: translateY(5px); } to { opacity: 1; transform: translateY(0); } }
.sub-text { flex: 1; color: #fff; font-size: 11px; line-height: 1.4; word-break: break-word; }
.sub-conf { color: #4ade80; font-size: 10px; margin-left: 8px; font-family: monospace; white-space: nowrap; }
.preview-controls { margin-top: 16px; display: flex; flex-direction: column; gap: 8px; align-items: center; }
.recording-info { text-align: center; color: #606266; font-size: 12px; }
.video-account-tip { margin-top: 8px; }

.output-layer-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 20px; }
@media (max-width: 1200px) { .output-layer-grid { grid-template-columns: 1fr; } }

.output-card { transition: transform 0.2s, box-shadow 0.2s; }
.output-card:hover { transform: translateY(-2px); box-shadow: 0 6px 24px rgba(0,0,0,0.1); }
.output-header { display: flex; align-items: center; gap: 8px; font-weight: bold; font-size: 15px; }
.output-icon { font-size: 20px; }
.output-body { padding: 4px 0; }
.output-section { margin: 10px 0; font-size: 13px; }
.output-title { color: #303133; margin: 8px 0 4px; font-size: 15px; }
.output-overview { color: #606266; line-height: 1.7; font-size: 13px; }

.rating-badge { display: inline-block; width: 52px; height: 52px; line-height: 52px; text-align: center; border-radius: 50%; font-size: 20px; font-weight: bold; color: #fff; margin-bottom: 8px; }
.rate-a { background: linear-gradient(135deg, #67C23A, #85ce61); }
.rate-bplus { background: linear-gradient(135deg, #409EFF, #66b1ff); }
.rate-b { background: linear-gradient(135deg, #E6A23C, #ebb563); }
.rate-c { background: linear-gradient(135deg, #909399, #a6a9ad); }
.rate-default { background: linear-gradient(135deg, #c0c4cc, #d3d4d6); }

.highlight-list { margin: 4px 0; padding-left: 18px; font-size: 13px; color: #606266; }
.highlight-list li { margin: 3px 0; }
.promo-item { margin: 4px 0; font-size: 13px; color: #606266; }
.perf-bars { margin-top: 6px; }
.perf-row { display: flex; align-items: center; gap: 8px; margin: 4px 0; font-size: 12px; }
.perf-row span { width: 50px; color: #909399; }
.suggestion-ol { margin: 4px 0; padding-left: 18px; font-size: 13px; color: #606266; }
.suggestion-ol li { margin: 3px 0; }

.kw-cloud { display: flex; flex-wrap: wrap; gap: 8px; padding: 12px; background: #fafbfc; border-radius: 8px; min-height: 80px; align-items: center; justify-content: center; }
.kw-tag { display: inline-flex; align-items: center; gap: 3px; padding: 4px 10px; border-radius: 12px; cursor: default; transition: transform 0.2s; font-weight: 600; }
.kw-tag:hover { transform: scale(1.15); }
.kw-count { font-size: 11px; opacity: 0.6; font-weight: normal; }
.kw-categories { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 8px; }
.kw-cat h5 { margin: 0 0 6px; font-size: 13px; color: #303133; }
.kw-item { display: flex; justify-content: space-between; align-items: center; padding: 3px 0; font-size: 12px; }
.kw-word { color: #303133; }
.kw-cnt { color: #909399; font-size: 11px; }
.kw-concern .kw-word { color: #F56C6C; }

.sentiment-overview { text-align: center; margin-bottom: 16px; }
.sentiment-gauge { display: inline-block; padding: 16px 32px; border-radius: 16px; background: #f5f7fa; }
.gauge-label { font-size: 12px; color: #909399; margin-bottom: 4px; }
.gauge-value { font-size: 28px; font-weight: bold; padding: 8px 20px; border-radius: 12px; display: inline-block; }
.gauge-positive { color: #fff; background: linear-gradient(135deg, #67C23A, #85ce61); }
.gauge-negative { color: #fff; background: linear-gradient(135deg, #F56C6C, #f78989); }
.gauge-neutral { color: #303133; background: linear-gradient(135deg, #E6A23C, #ebb563); }
.gauge-score { font-size: 14px; color: #909399; margin-top: 4px; }
.sentiment-dist h5 { margin: 8px 0; font-size: 13px; color: #303133; }
.dist-bar { display: flex; height: 28px; border-radius: 14px; overflow: hidden; font-size: 11px; color: #fff; }
.dist-segment { display: flex; align-items: center; justify-content: center; padding: 0 8px; transition: width 0.5s ease; }
.dist-pos { background: #67C23A; }
.dist-neu { background: #909399; }
.dist-neg { background: #F56C6C; }
.comment-item { padding: 6px 0; font-size: 13px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.comment-text { color: #303133; }
.comment-suggestion { color: #E6A23C; font-size: 12px; }
.comment-item.pos .comment-text { color: #155724; }
.comment-item.neg .comment-text { color: #721c24; }
.trend-info { margin-top: 8px; text-align: center; }

.hl-stats { text-align: center; margin-bottom: 12px; }
.hl-stat-num { font-size: 36px; font-weight: bold; color: #E6A23C; }
.hl-stat-label { font-size: 12px; color: #909399; }
.hl-categories { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 12px; }
.hl-timeline { max-height: 360px; overflow-y: auto; }
.hl-item { display: flex; gap: 12px; padding: 10px; margin-bottom: 8px; border-radius: 8px; border-left: 3px solid #ddd; background: #fafafa; transition: all 0.2s; }
.hl-item:hover { box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.hl-promotion { border-left-color: #F56C6C; background: #fef0f0; }
.hl-product { border-left-color: #409EFF; background: #ecf5ff; }
.hl-interaction { border-left-color: #67C23A; background: #f0f9eb; }
.hl-professional { border-left-color: #E6A23C; background: #fdf6ec; }
.hl-emotional { border-left-color: #909399; background: #f4f4f5; }
.hl-crisis { border-left-color: #F56C6C; background: #fef0f0; }
.hl-time { font-size: 12px; font-weight: bold; color: #909399; min-width: 48px; text-align: right; }
.hl-content { flex: 1; }
.hl-text { font-size: 13px; color: #303133; margin: 4px 0; line-height: 1.5; }
.hl-reason { font-size: 12px; color: #E6A23C; margin: 2px 0; }
.hl-meta { margin-top: 4px; }
.best-moment { display: flex; align-items: center; gap: 10px; padding: 8px 12px; margin-bottom: 6px; background: #fdf6ec; border-radius: 8px; }
.bm-rank :deep(.el-badge__content) { font-size: 16px !important; }
.bm-desc { font-size: 13px; font-weight: 600; color: #303133; }
.bm-why { font-size: 12px; color: #909399; }
</style>


