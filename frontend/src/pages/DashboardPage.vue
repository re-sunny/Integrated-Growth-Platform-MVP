<script setup>
import { computed, onMounted, reactive } from 'vue'

import { fetchJson } from '../api'

const fallbackOverview = {
  active_campaigns: 3,
  avg_roas: 4.3,
  avg_margin: 0.35,
  decision_latency_ms: 42,
}

const fallbackCampaigns = [
  { id: 'sample-1', name: 'Retail Growth Sprint', channel: 'commerce', roas: 4.8, margin: 0.34, audience_fit: 0.88 },
  { id: 'sample-2', name: 'Search Conversion Drive', channel: 'search', roas: 4.2, margin: 0.29, audience_fit: 0.81 },
  { id: 'sample-3', name: 'Retention Recovery Flow', channel: 'crm', roas: 3.9, margin: 0.41, audience_fit: 0.77 },
]

const state = reactive({
  overview: fallbackOverview,
  campaigns: fallbackCampaigns,
  recommendations: [],
  alerts: [],
  suggestions: [],
  loading: false,
})

const visibleCampaigns = computed(() =>
  state.campaigns.filter((campaign) => typeof campaign.name === 'string' && campaign.name.trim().length > 0),
)

const fallbackAlerts = [
  { id: 'sample-alert-1', title: '성과 저하 구간 감지', summary: '일부 캠페인에서 전환 효율이 낮아져 점검이 필요합니다.', severity: 'warning' },
  { id: 'sample-alert-2', title: '수익성 방어 필요', summary: '마진이 낮은 구간이 있어 우선순위 조정이 필요합니다.', severity: 'critical' },
]

const fallbackSuggestions = [
  { id: 'sample-suggestion-1', title: '고성과 캠페인 확대', summary: '성과가 높은 구간에 예산을 더 배분할 여지가 있습니다.' },
  { id: 'sample-suggestion-2', title: '추천 우선순위 재정렬', summary: '수익성과 관련도를 함께 고려한 노출 순서 조정이 적합합니다.' },
]

const fallbackRecommendations = [
  { id: 'sample-rec-1', title: '프리미엄 패키지 제안', category: 'upsell', relevance: 0.91, margin: 0.42 },
  { id: 'sample-rec-2', title: '재구매 유도 큐레이션', category: 'retention', relevance: 0.87, margin: 0.33 },
  { id: 'sample-rec-3', title: '신규 고객 맞춤 제안', category: 'discovery', relevance: 0.84, margin: 0.29 },
  { id: 'sample-rec-4', title: '고마진 추천 묶음', category: 'profit', relevance: 0.79, margin: 0.46 },
]

const displayAlerts = computed(() => (state.alerts.length ? state.alerts : fallbackAlerts))
const displaySuggestions = computed(() => (state.suggestions.length ? state.suggestions : fallbackSuggestions))
const displayRecommendations = computed(() =>
  state.recommendations.length ? state.recommendations : fallbackRecommendations,
)

const metricCards = computed(() => {
  if (!state.overview) return []
  return [
    { label: '운영 중인 캠페인', value: state.overview.active_campaigns },
    { label: '평균 ROAS', value: `${state.overview.avg_roas}x` },
    { label: '평균 마진', value: `${Math.round(state.overview.avg_margin * 100)}%` },
    { label: '의사결정 지연시간', value: `${state.overview.decision_latency_ms} ms` },
  ]
})

const campaignBars = computed(() =>
  (visibleCampaigns.value.length
    ? visibleCampaigns.value
    : fallbackCampaigns
  ).map((campaign) => ({
    ...campaign,
    roasWidth: `${Math.min(100, campaign.roas * 16)}%`,
    marginWidth: `${Math.min(100, campaign.margin * 180)}%`,
  })),
)

const recommendationHighlights = computed(() =>
  displayRecommendations.value.map((item) => ({
    ...item,
    relevanceWidth: `${Math.min(100, item.relevance * 100)}%`,
  })),
)

const topCampaign = computed(() => {
  if (!visibleCampaigns.value.length) return null
  return [...visibleCampaigns.value].sort((a, b) => b.roas - a.roas)[0]
})

const healthRings = computed(() => {
  if (!topCampaign.value) return []
  return [
    {
      label: '성과 강도',
      value: `${Math.round(Math.min(99, topCampaign.value.roas * 14))}%`,
      fill: Math.min(99, topCampaign.value.roas * 14),
    },
    {
      label: '수익성 안정',
      value: `${Math.round(topCampaign.value.margin * 100)}%`,
      fill: Math.round(topCampaign.value.margin * 100),
    },
    {
      label: '타깃 적합도',
      value: `${Math.round(topCampaign.value.audience_fit * 100)}%`,
      fill: Math.round(topCampaign.value.audience_fit * 100),
    },
  ]
})

const channelMix = computed(() => {
  if (!visibleCampaigns.value.length) return []
  const counts = visibleCampaigns.value.reduce((acc, campaign) => {
    acc[campaign.channel] = (acc[campaign.channel] || 0) + 1
    return acc
  }, {})
  const total = visibleCampaigns.value.length
  return Object.entries(counts).map(([channel, count]) => ({
    channel,
    count,
    width: `${Math.round((count / total) * 100)}%`,
  }))
})

const summaryTiles = computed(() => {
  if (!topCampaign.value) return []
  return [
    {
      title: '가장 좋은 캠페인',
      value: topCampaign.value.name,
      detail: `현재 ROAS ${topCampaign.value.roas}x`,
    },
    {
      title: '즉시 확인 항목',
      value: displayAlerts.value[0]?.title || '안정적 흐름',
      detail: displayAlerts.value[0]?.summary || '현재 심각한 경고는 없습니다.',
    },
    {
      title: '우선 실행 제안',
      value: displaySuggestions.value[0]?.title || '추가 조치 없음',
      detail: displaySuggestions.value[0]?.summary || '현재 운영 기준이 유지되고 있습니다.',
    },
  ]
})

async function loadPage() {
  try {
    const [overview, campaigns, recommendations, alerts, suggestions] = await Promise.all([
      fetchJson('/overview'),
      fetchJson('/campaigns'),
      fetchJson('/recommendations?limit=4'),
      fetchJson('/alerts'),
      fetchJson('/suggestions'),
    ])
    state.overview = overview
    state.campaigns = campaigns
    state.recommendations = recommendations
    state.alerts = alerts
    state.suggestions = suggestions
  } finally {
    state.loading = false
  }
}

onMounted(loadPage)
</script>

<template>
  <div class="page-stack">
    <section class="hero hero-dashboard">
      <div class="hero-copy">
        <p class="eyebrow">Dashboard</p>
        <h2 class="page-title">성과 흐름과 운영 판단을 한눈에 보는 대시보드</h2>
        <p class="summary">지금 주목해야 할 성과, 위험 신호, 확장 기회를 빠르게 읽을 수 있도록 화면을 재구성했습니다.</p>
      </div>
      <div class="hero-panel">
        <div class="panel-label">Today Focus</div>
        <ul>
          <li>성과가 높은 캠페인 확대 기회 확인</li>
          <li>수익성 방어가 필요한 구간 선별</li>
          <li>추천과 검색의 우선 노출 흐름 파악</li>
        </ul>
      </div>
    </section>

    <section class="metrics">
      <article v-for="card in metricCards" :key="card.label" class="metric-card">
        <span>{{ card.label }}</span>
        <strong>{{ card.value }}</strong>
      </article>
    </section>

    <section class="visual-grid" v-if="summaryTiles.length">
      <article v-for="tile in summaryTiles" :key="tile.title" class="card summary-tile">
        <span>{{ tile.title }}</span>
        <strong>{{ tile.value }}</strong>
        <p>{{ tile.detail }}</p>
      </article>
    </section>

    <section class="ops-grid">
      <article class="card">
        <div class="card-head">
          <h3>경고 센터</h3>
          <span class="chip chip-warn">우선 확인</span>
        </div>
        <div class="alert-list">
          <div v-for="alert in displayAlerts" :key="alert.id" class="alert-item" :class="alert.severity">
            <strong>{{ alert.title }}</strong>
            <p>{{ alert.summary }}</p>
          </div>
        </div>
      </article>

      <article class="card">
        <div class="card-head">
          <h3>자동 운영 제안</h3>
          <span class="chip chip-alt">실행 후보</span>
        </div>
        <div class="suggestion-list">
          <div v-for="suggestion in displaySuggestions" :key="suggestion.id" class="suggestion-item">
            <strong>{{ suggestion.title }}</strong>
            <p>{{ suggestion.summary }}</p>
          </div>
        </div>
      </article>
    </section>

    <section class="visual-grid">
      <article class="card">
        <div class="card-head">
          <h3>캠페인 성과 비교</h3>
          <span class="chip">시각화</span>
        </div>
        <div class="bar-list">
          <div v-for="campaign in campaignBars" :key="campaign.id" class="bar-item">
            <div class="bar-headline">
              <strong>{{ campaign.name }}</strong>
              <span>{{ campaign.roas }}x</span>
            </div>
            <div class="bar-track"><div class="bar-fill" :style="{ width: campaign.roasWidth }"></div></div>
            <div class="bar-meta">마진 {{ Math.round(campaign.margin * 100) }}%</div>
          </div>
        </div>
      </article>

      <article class="card">
        <div class="card-head">
          <h3>추천 우선순위</h3>
          <span class="chip">노출 순서</span>
        </div>
        <div class="bar-list">
          <div v-for="item in recommendationHighlights" :key="item.id" class="bar-item">
            <div class="bar-headline">
              <strong>{{ item.title }}</strong>
              <span>{{ Math.round(item.relevance * 100) }}%</span>
            </div>
            <div class="bar-track cool"><div class="bar-fill cool" :style="{ width: item.relevanceWidth }"></div></div>
            <div class="bar-meta">{{ item.category }} / 마진 {{ Math.round(item.margin * 100) }}%</div>
          </div>
        </div>
      </article>
    </section>

    <section class="visual-grid" v-if="healthRings.length || channelMix.length">
      <article class="card" v-if="healthRings.length">
        <div class="card-head">
          <h3>핵심 상태 지표</h3>
          <span class="chip">요약</span>
        </div>
        <div class="ring-grid">
          <div v-for="ring in healthRings" :key="ring.label" class="ring-card">
            <div class="ring-visual" :style="{ '--fill': `${ring.fill}%` }">
              <strong>{{ ring.value }}</strong>
            </div>
            <span>{{ ring.label }}</span>
          </div>
        </div>
      </article>

      <article class="card" v-if="channelMix.length">
        <div class="card-head">
          <h3>채널 구성 비중</h3>
          <span class="chip">분포</span>
        </div>
        <div class="bar-list">
          <div v-for="item in channelMix" :key="item.channel" class="bar-item">
            <div class="bar-headline">
              <strong>{{ item.channel }}</strong>
              <span>{{ item.count }}개</span>
            </div>
            <div class="bar-track cool"><div class="bar-fill cool" :style="{ width: item.width }"></div></div>
          </div>
        </div>
      </article>
    </section>
  </div>
</template>
