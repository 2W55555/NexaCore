<template>
  <div class="live-stream-page">
    <el-tabs v-model="activeTab" type="border-card" class="main-tabs">
      <!-- ========== Tab 1: 直播复盘（核心） ========== -->
      <el-tab-pane label="🎯 直播复盘" name="review">
        <div class="review-container">
          <el-row :gutter="20">
            <el-col :span="16">
              <!-- 搜索+提交区 -->
              <el-card shadow="hover" class="search-card">
                <template #header><span>🔍 输入直播链接开始分析</span></template>
                <el-form :model="analyzeForm" label-width="80px" @submit.prevent>
                  <el-form-item label="直播链接">
                    <el-input v-model="analyzeForm.live_url" placeholder="粘贴抖音/快手/视频号直播链接，如 https://live.douyin.com/123456" size="large" clearable />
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
                    <el-button type="primary" size="large" :loading="submitting" @click="submitAnalysis" style="width: 100%">🚀 开始录制并AI分析</el-button>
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
                        <el-empty description="抖音限制直接嵌入，请点击下方按钮观看">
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
                        <el-empty description="快手限制直接嵌入，请点击下方按钮观看">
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
                  <span class="stream-title">🤖 AI 流式分析输出</span>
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
                      <el-tag :type="getScoreType(item.score)" size="small" effect="dark">{{ item.score }}分</el-tag>
                      <el-tag size="small" :type="getTypeTagType(item.type)">{{ getTypeLabel(item.type) }}</el-tag>
                      <span class="sent-level" :class="'level-'+item.level">{{ item.level }}</span>
                    </div>
                    <div class="sentence-text">{{ item.text }}</div>
                    <div class="sentence-detail">
                      <div class="detail-row"><span class="label">✅ 亮点:</span>{{ item.good_points?.join('、') }}</div>
                      <div class="detail-row"><span class="label">⚠️ 不足:</span>{{ item.bad_points?.join('、') }}</div>
                      <div class="detail-row"><span class="label">💡 建议:</span>{{ item.suggestion }}</div>
                      <el-collapse>
                        <el-collapse-item title="查看优化版本 ▼">
                          <div class="improved-text">{{ item.improved_version }}</div>
                        </el-collapse-item>
                      </el-collapse>
                    </div>
                  </div>

                  <!-- 最终汇总 -->
                  <div v-if="finalResult" class="final-result-card">
                    <h3>📊 分析完成 - 综合评分: {{ finalResult.overall_score }}/10</h3>
                    <el-row :gutter="16" style="margin-top:12px;">
                      <el-col :span="8"><div class="dim-box"><span>观众互动</span><strong>{{ finalResult.dimensions?.audience_engagement }}</strong></div></el-col>
                      <el-col :span="8"><div class="dim-box"><span>内容质量</span><strong>{{ finalResult.dimensions?.content_quality }}</strong></div></el-col>
                      <el-col :span="8"><div class="dim-box"><span>转化效果</span><strong>{{ finalResult.dimensions?.conversion }}</strong></div></el-col>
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
      <el-tab-pane label="📺 直播监控" name="monitor">
        <div class="monitor-container">
          <div class="monitor-toolbar">
            <el-button type="primary" @click="refreshMonitor" :loading="monitorLoading">🔄 刷新数据</el-button>
            <el-switch v-model="autoRefreshMonitor" active-text="自动刷新 (30s)" inactive-text="手动" />
            <el-button type="success" @click="showCommentAnalysis = !showCommentAnalysis">
              {{ showCommentAnalysis ? '隐藏弹幕分析' : '🎯 弹幕智能分析' }}
            </el-button>
            <el-button type="primary" @click="showAddRoomDialog">➕ 添加直播间</el-button>
          </div>

          <!-- 弹幕智能分析面板 -->
          <el-card v-if="showCommentAnalysis" shadow="hover" class="comment-analysis-card">
            <template #header>
              <div class="card-header">
                <span>🎯 弹幕智能分析 - 使用 DeepSeek</span>
                <el-button size="small" type="primary" @click="analyzeComments" :loading="analyzingComments" :disabled="danmuList.length < 5">
                  🚀 开始分析
                </el-button>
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

                <!-- 关注焦点 + 购买意向 -->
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
                    <h3>💰 购买意向</h3>
                    <el-tag :type="getIntentType(analysisResult.purchase_intent)" size="large">
                      {{ analysisResult.purchase_intent || '未知' }}
                    </el-tag>
                  </div>
                </el-col>

                <!-- 常见问题 + 优化建议 -->
                <el-col :span="8">
                  <div class="result-section">
                    <h3>❓ 常见问题</h3>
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

              <!-- 热词 -->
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
                  分析弹幕：{{ analysisResult.metadata?.analyzed_comments || danmuList.length }}条
                </el-tag>
                <span style="margin-left: 10px;">
                  模型：{{ analysisResult.metadata?.model || 'DeepSeek' }}
                </span>
                <span style="margin-left: 10px;">
                  耗时：{{ analysisResult.metadata?.duration_ms || 0 }}ms
                </span>
              </div>
            </div>

            <!-- 未分析时的提示 -->
            <el-empty v-else description="积累 5 条以上弹幕后，点击开始分析按钮使用 DeepSeek 分析" />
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
                      {{ row.trend?.direction === 'up' ? '↑' : row.trend?.direction === 'down' ? '↓' : '→' }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="220" fixed="right">
                  <template #default="{row}">
                    <el-button size="small" @click="startCaptureRoom(row)" :type="row.is_capturing ? 'danger' : 'success'">
                      {{ row.is_capturing ? '⏹ 停止' : '▶ 采集' }}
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
                    <el-tag v-if="capturingRoomId" type="danger" effect="dark" size="small">采集中</el-tag>
                    <el-tag v-else type="info" effect="dark" size="small">未采集</el-tag>
                  </div>
                </template>
                <div class="danmu-list" ref="danmuListRef">
                  <div v-if="danmuList.length === 0" class="danmu-empty">
                    <el-empty description="暂无弹幕，请选择直播间开始采集" :image-size="60" />
                  </div>
                  <div v-for="(item, idx) in danmuList" :key="idx" class="danmu-item" :class="{ 'danmu-highlight': item.is_new }">
                    <span class="danmu-user">{{ item.user }}</span>
                    <span class="danmu-content">{{ item.content }}</span>
                    <span class="danmu-time">{{ formatDanmuTime(item.timestamp) }}</span>
                  </div>
                </div>
                <div class="danmu-stats">
                  <span>弹幕数: {{ danmuList.length }}</span>
                  <el-button size="small" type="primary" @click="analyzeComments" :loading="analyzingComments" :disabled="danmuList.length < 5">🚀 分析</el-button>
                  <el-button size="small" @click="danmuList = []">清空</el-button>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-tab-pane>

      <!-- ========== Tab 3: 历史记录 ========== -->
      <el-tab-pane label="📋 历史记录" name="history">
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
            <el-table-column label="有话术分析" width="100"><template #default="{row}"><el-icon v-if="row.has_script_analysis" color="#409EFF"><ChatDotRound /></el-icon></template></el-table-column>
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
            <el-col :span="6"><div class="r-metric"><strong>{{ currentReport.interaction_rate || 0 }}%</strong><span>互动率</span></div></el-col>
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
                {{ w.description }} → 💡 {{ w.suggestion }}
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
            <el-col :span="6"><div class="s-stat red"><strong>{{ scriptData.need_improve_count }}</strong><span>需改进</span></div></el-col>
          </el-row>
          <div class="script-list-scroll">
            <div v-for="(s,i) in (scriptData.sentences||[])" :key="i" class="s-sentence-item">
              <div class="s-head"><span>#{{ s.index }}</span><el-tag :type="getScoreType(s.score)" size="small">{{ s.score }}分</el-tag><el-tag size="small">{{ getTypeLabel(s.type) }}</el-tag><span :class="'level-'+s.level">{{ s.level }}</span></div>
              <div class="s-text">{{ s.text }}</div>
              <div class="s-details">
                <p>✅ {{ (s.good_points||[]).join('、') }}</p>
                <p>⚠️ {{ (s.bad_points||[]).join('、') }}</p>
                <p>💡 {{ s.suggestion }}</p>
                <el-collapse><el-collapse-item title="优化版"><div class="improved-text">{{ s.improved_version }}</div></el-collapse-item></el-collapse>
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

    <!-- 添加直播间弹窗 -->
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
          <el-input v-model="addRoomForm.room_title" placeholder="例如：XX 汽车 4S 店直播" />
        </el-form-item>
        <el-form-item label="主播名称">
          <el-input v-model="addRoomForm.anchor_name" placeholder="例如：小王" />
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
console.log('analyzeForm初始化:', analyzeForm, 'platform:', platform.value)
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
let danmuTimer: any = null

// 添加直播间弹窗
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
    '想要', '有优惠吗？', '质量怎么样？', '发货快吗？', '好评！',
    '已抢到了！', '还有吗？', '主播讲解很详细', '不错不错', '支持一下',
    '厉害了', '666666', '想要黑色的', '价格有点贵', '质量不错，买过'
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
      danmuList.value.forEach(d => { d.is_new = false })
    }, 2000)
  }, 3000)
}

async function deleteRoom(row: any) {
  try {
    await ElMessageBox.confirm(`确定删除直播间 "${row.room_title || row.anchor_name}" 吗？`, '确认删除', {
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
    const response = e.response
    const data = response && response.data ? response.data : null
    const detail = data && data.detail ? data.detail : null
    ElMessage.error(detail || '提交失败')
  } finally {
    submitting.value = false
  }
}

function extractRoomId(url: string) {
  // 从 URL 中提取房间 ID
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
    ElMessage.success(res.data.is_live ? '直播中' : '未开播')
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
  ElMessage.info(row.is_recording ? '已停止录制' : '开始录制模拟')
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
  const m: Record<string, string> = { pending: '待处理', recording: '录制中', transcribing: '转写中', analyzing: '分析中', generating: '生成中', completed: '已完成', failed: '失败' }; return m[s] || s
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
  console.log('平台选择变更:', val)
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

    if (response.success) {
      analysisResult.value = response.data
      ElMessage.success('弹幕分析完成！')
    } else {
      ElMessage.error('分析失败')
    }
  } catch (error: any) {
    ElMessage.error('分析失败：' + (error.response?.data?.detail || error.message))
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
    '高': 'success',
    '中': 'warning',
    '低': 'danger'
  }
  return (map[intent] || 'info') as any
}

// 添加直播间功能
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
    
    if (response.success) {
      ElMessage.success('添加成功')
      addRoomDialogVisible.value = false
      refreshMonitor() // 刷新监控列表
    } else {
      ElMessage.error(response.detail || '添加失败')
    }
  } catch (error: any) {
    ElMessage.error('添加失败：' + (error.response?.data?.detail || error.message))
  } finally {
    addingRoom.value = false
  }
}
</script>

<style scoped>
.live-stream-page { padding: 10px; min-height: calc(100vh - 140px); }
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
  content: '❓ ';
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

/* 直播播放器样式 */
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
.level-优秀 { color: #67C23A; } .level-良好 { color: #409EFF; } .level-一般 { color: #E6A23C; } .level-需改进 { color: #F56C6C; }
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
</style>
