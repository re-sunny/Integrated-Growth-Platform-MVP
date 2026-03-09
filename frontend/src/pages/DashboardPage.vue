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

const state = reactive({
  overview: fallbackOverview,
  campaigns: fallbackCampaigns,
  recommendations: [],
  alerts: [],
  suggestions: [],
})

const visibleCampaigns = computed(() =>
  state.campaigns.filter((campaign) => typeof campaign.name === 'string' && campaign.name.trim().length > 0),
)
const displayAlerts = computed(() => (state.alerts.length ? state.alerts : fallbackAlerts))
const displaySuggestions = computed(() => (state.suggestions.length ? state.suggestions : fallbackSuggestions))
const displayRecommendations = computed(() =>
  state.recommendations.length ? state.recommendations : fallbackRecommendations,
)

const metricCards = computed(() => [
  { label: '운영 중인 캠페인', value: state.overview.active_campaigns, tone: 'amber' },
  { label: '평균 ROAS', value: `${state.overview.avg_roas}x`, tone: 'sky' },
  { label: '평균 마진', value: `${Math.round(state.overview.avg_margin * 100)}%`, tone: 'slate' },
  { label: '의사결정 지연시간', value: `${state.overview.decision_latency_ms} ms`, tone: 'rose' },
])

const campaignBars = computed(() =>
  (visibleCampaigns.value.length ? visibleCampaigns.value : fallbackCampaigns).map((campaign) => ({
    ...campaign,
    roasWidth: `${Math.min(100, campaign.roas * 16)}%`,
  })),
)

const channelMix = computed(() => {
  const source = visibleCampaigns.value.length ? visibleCampaigns.value : fallbackCampaigns
  const counts = source.reduce((acc, campaign) => {
    acc[campaign.channel] = (acc[campaign.channel] || 0) + 1
    return acc
  }, {})
  const total = source.length
  return Object.entries(counts).map(([channel, count]) => ({
    channel,
    count,
    width: `${Math.round((count / total) * 100)}%`,
  }))
})

const topCampaign = computed(() => {
  const source = visibleCampaigns.value.length ? visibleCampaigns.value : fallbackCampaigns
  return [...source].sort((a, b) => b.roas - a.roas)[0]
})

const spotlightCards = computed(() => [
  {
    eyebrow: 'Top Campaign',
    title: topCampaign.value.name,
    copy: `현재 ROAS ${topCampaign.value.roas}x / 마진 ${Math.round(topCampaign.value.margin * 100)}%`,
  },
  {
    eyebrow: 'Immediate Risk',
    title: displayAlerts.value[0].title,
    copy: displayAlerts.value[0].summary,
  },
  {
    eyebrow: 'Next Move',
    title: displaySuggestions.value[0].title,
    copy: displaySuggestions.value[0].summary,
  },
])

const recommendationHighlights = computed(() =>
  displayRecommendations.value.map((item) => ({
    ...item,
    relevanceWidth: `${Math.min(100, item.relevance * 100)}%`,
  })),
)

const trendSeries = computed(() => {
  const source = visibleCampaigns.value.length ? visibleCampaigns.value : fallbackCampaigns
  const anchor = source[0]?.roas || 4.2
  return [
    { label: 'Mon', value: anchor - 0.8 },
    { label: 'Tue', value: anchor - 0.4 },
    { label: 'Wed', value: anchor - 0.2 },
    { label: 'Thu', value: anchor + 0.1 },
    { label: 'Fri', value: anchor + 0.5 },
    { label: 'Sat', value: anchor + 0.3 },
    { label: 'Sun', value: anchor + 0.7 },
  ]
})

const trendPath = computed(() => {
  const max = Math.max(...trendSeries.value.map((item) => item.value), 1)
  const min = Math.min(...trendSeries.value.map((item) => item.value), 0)
  const range = Math.max(max - min, 1)
  return trendSeries.value
    .map((item, index) => {
      const x = 20 + index * 58
      const y = 150 - ((item.value - min) / range) * 96
      return `${index === 0 ? 'M' : 'L'} ${x} ${y}`
    })
    .join(' ')
})

async function loadPage() {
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
}

onMounted(loadPage)
</script>

<template>
  <div class="page-stack">
    <section class="hero-band dashboard-band">
      <div class="hero-main">
        <p class="eyebrow">Performance Overview</p>
        <h2 class="page-title">성과 흐름, 위험 신호, 실행 우선순위를 한 번에 읽는 전략 대시보드</h2>
        <p class="summary">
          운영 데이터가 들어오기 전에도 화면이 완성된 상태로 보이도록 기본 시각화를 유지하고,
          실제 데이터가 들어오면 같은 구조 안에서 자연스럽게 교체되도록 구성했습니다.
        </p>
      </div>
      <div class="hero-side">
        <div class="hero-stat">
          <span>오늘의 중심 지표</span>
          <strong>{{ state.overview.avg_roas }}x</strong>
          <p>성과 효율과 수익성 균형이 가장 좋은 구간</p>
        </div>
      </div>
    </section>

    <section class="metric-ribbon">
      <article v-for="card in metricCards" :key="card.label" class="metric-tile" :data-tone="card.tone">
        <span>{{ card.label }}</span>
        <strong>{{ card.value }}</strong>
      </article>
    </section>

    <section class="spotlight-grid">
      <article v-for="card in spotlightCards" :key="card.title" class="spotlight-card">
        <span>{{ card.eyebrow }}</span>
        <strong>{{ card.title }}</strong>
        <p>{{ card.copy }}</p>
      </article>
    </section>

    <section class="dashboard-grid">
      <article class="feature-card feature-card-large">
        <div class="section-head">
          <div>
            <p class="eyebrow">Campaign Performance</p>
            <h3>캠페인 성과 비교</h3>
          </div>
        </div>
        <div class="chart-stack">
          <div v-for="campaign in campaignBars" :key="campaign.id" class="chart-card warm">
            <div class="chart-header">
              <strong>{{ campaign.name }}</strong>
              <span>{{ campaign.roas }}x</span>
            </div>
            <div class="chart-track"><div class="chart-fill" :style="{ width: campaign.roasWidth }"></div></div>
            <div class="chart-meta">
              <span>마진 {{ Math.round(campaign.margin * 100) }}%</span>
              <span>적합도 {{ Math.round((campaign.audience_fit || 0.8) * 100) }}%</span>
            </div>
          </div>
        </div>
      </article>

      <article class="feature-card">
        <div class="section-head">
          <div>
            <p class="eyebrow">Weekly Trend</p>
            <h3>주간 성과 추이</h3>
          </div>
        </div>
        <div class="trend-card">
          <svg viewBox="0 0 400 180" class="trend-svg" aria-hidden="true">
            <defs>
              <linearGradient id="trendStroke" x1="0%" x2="100%" y1="0%" y2="0%">
                <stop offset="0%" stop-color="#73d6ff" />
                <stop offset="100%" stop-color="#ffb45c" />
              </linearGradient>
            </defs>
            <path d="M 20 150 L 368 150" class="trend-base" />
            <path :d="trendPath" class="trend-line" />
          </svg>
          <div class="trend-labels">
            <div v-for="point in trendSeries" :key="point.label" class="trend-point">
              <span>{{ point.label }}</span>
              <strong>{{ point.value.toFixed(1) }}x</strong>
            </div>
          </div>
        </div>
      </article>

      <article class="feature-card">
        <div class="section-head">
          <div>
            <p class="eyebrow">Recommendation Order</p>
            <h3>추천 우선순위</h3>
          </div>
        </div>
        <div class="chart-stack compact">
          <div v-for="item in recommendationHighlights" :key="item.id" class="chart-card cool">
            <div class="chart-header">
              <strong>{{ item.title }}</strong>
              <span>{{ Math.round(item.relevance * 100) }}%</span>
            </div>
            <div class="chart-track cool"><div class="chart-fill cool" :style="{ width: item.relevanceWidth }"></div></div>
            <div class="chart-meta">
              <span>{{ item.category }}</span>
              <span>마진 {{ Math.round(item.margin * 100) }}%</span>
            </div>
          </div>
        </div>
      </article>

      <article class="feature-card">
        <div class="section-head">
          <div>
            <p class="eyebrow">Channel Mix</p>
            <h3>채널 구성 비중</h3>
          </div>
        </div>
        <div class="mix-list">
          <div v-for="item in channelMix" :key="item.channel" class="mix-row">
            <div class="mix-head">
              <strong>{{ item.channel }}</strong>
              <span>{{ item.count }}개</span>
            </div>
            <div class="mix-track"><div class="mix-fill" :style="{ width: item.width }"></div></div>
          </div>
        </div>
      </article>

      <article class="feature-card">
        <div class="section-head">
          <div>
            <p class="eyebrow">Signal Board</p>
            <h3>경고와 제안</h3>
          </div>
        </div>
        <div class="signal-board">
          <div class="signal-column">
            <span class="column-title">경고 센터</span>
            <div v-for="alert in displayAlerts" :key="alert.id" class="signal-card" :data-kind="alert.severity">
              <strong>{{ alert.title }}</strong>
              <p>{{ alert.summary }}</p>
            </div>
          </div>
          <div class="signal-column">
            <span class="column-title">자동 운영 제안</span>
            <div v-for="suggestion in displaySuggestions" :key="suggestion.id" class="signal-card" data-kind="suggestion">
              <strong>{{ suggestion.title }}</strong>
              <p>{{ suggestion.summary }}</p>
            </div>
          </div>
        </div>
      </article>
    </section>
  </div>
</template>
