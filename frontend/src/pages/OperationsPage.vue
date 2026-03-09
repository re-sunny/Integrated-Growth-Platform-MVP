<script setup>
import { computed, onMounted, reactive } from 'vue'

import { fetchJson } from '../api'

const state = reactive({
  campaigns: [],
  recommendations: [],
  policy: null,
  decision: null,
  simulation: null,
  loading: true,
})

const campaignForm = reactive({
  name: '',
  channel: 'commerce',
  status: 'draft',
  goal: 'growth',
  budget: 50000,
  roas: 4.2,
  ctr: 0.06,
  margin: 0.35,
  audience_fit: 0.8,
})

const policyForm = reactive({
  prioritize_margin: true,
  prioritize_relevance: true,
  prioritize_inventory: true,
  inventory_boost: 0.2,
  margin_weight: 0.3,
  relevance_weight: 0.7,
})

const decisionRequest = reactive({
  campaign_id: '',
  user_intent: 'buy',
  inventory_pressure: 0.72,
  profitability_weight: 0.84,
})

const simulationForm = reactive({
  campaign_id: '',
  budget_delta_pct: 15,
  margin_delta_pct: 5,
  audience_fit_delta_pct: 10,
  strategy: 'balanced',
})

const visibleCampaigns = computed(() =>
  state.campaigns.filter((campaign) => typeof campaign.name === 'string' && campaign.name.trim().length > 0),
)

async function loadPage() {
  state.loading = true
  try {
    const [campaigns, recommendations, policy] = await Promise.all([
      fetchJson('/campaigns'),
      fetchJson('/recommendations?limit=6'),
      fetchJson('/recommendation-policy'),
    ])
    state.campaigns = campaigns
    state.recommendations = recommendations
    state.policy = policy
    Object.assign(policyForm, policy)
    const defaultCampaign = visibleCampaigns.value[0]?.id
    if (defaultCampaign) {
      decisionRequest.campaign_id = defaultCampaign
      simulationForm.campaign_id = defaultCampaign
      await Promise.all([runDecision(), runSimulation()])
    }
  } finally {
    state.loading = false
  }
}

async function createCampaign() {
  if (!campaignForm.name.trim()) return
  await fetchJson('/campaigns', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(campaignForm),
  })
  campaignForm.name = ''
  await loadPage()
}

async function updateCampaignStatus(campaignId, status) {
  await fetchJson(`/campaigns/${campaignId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ status }),
  })
  await loadPage()
}

async function savePolicySettings() {
  await fetchJson('/recommendation-policy', {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(policyForm),
  })
  await loadPage()
}

async function runDecision() {
  if (!decisionRequest.campaign_id) return
  state.decision = await fetchJson('/decisions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(decisionRequest),
  })
}

async function runSimulation() {
  if (!simulationForm.campaign_id) return
  state.simulation = await fetchJson('/simulations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(simulationForm),
  })
}

onMounted(loadPage)
</script>

<template>
  <div class="page-stack">
    <section class="page-hero">
      <div>
        <p class="eyebrow">Operations</p>
        <h2 class="page-title">캠페인과 추천 운영을 실제로 조정하는 관리 화면</h2>
      </div>
    </section>

    <section class="visual-grid">
      <article class="card">
        <div class="card-head">
          <h3>캠페인 운영</h3>
          <span class="chip">생성 및 상태 변경</span>
        </div>
        <div class="campaign-form">
          <input v-model="campaignForm.name" type="text" placeholder="새 캠페인 이름" />
          <select v-model="campaignForm.channel">
            <option value="search">search</option>
            <option value="display">display</option>
            <option value="commerce">commerce</option>
            <option value="crm">crm</option>
          </select>
          <select v-model="campaignForm.goal">
            <option value="growth">성장</option>
            <option value="profit">수익성</option>
            <option value="retention">유지</option>
            <option value="awareness">인지</option>
          </select>
          <button @click="createCampaign">캠페인 추가</button>
        </div>
        <div class="campaign-list" v-if="visibleCampaigns.length">
          <div v-for="campaign in visibleCampaigns" :key="campaign.id" class="campaign-row">
            <div>
              <strong>{{ campaign.name }}</strong>
              <p>{{ campaign.channel }} / {{ campaign.status }} / 목표 {{ campaign.goal }}</p>
            </div>
            <div class="campaign-metrics">
              <span>ROAS {{ campaign.roas }}x</span>
              <span>예산 {{ campaign.budget }}</span>
            </div>
            <div class="row-actions">
              <button class="ghost-button" @click="updateCampaignStatus(campaign.id, 'active')">재개</button>
              <button class="ghost-button" @click="updateCampaignStatus(campaign.id, 'paused')">중지</button>
            </div>
          </div>
        </div>
      </article>

      <article class="card">
        <div class="card-head">
          <h3>추천 정책</h3>
          <span class="chip chip-alt">저장됨</span>
        </div>
        <div class="policy-form">
          <label><input v-model="policyForm.prioritize_margin" type="checkbox" /> 마진 우선</label>
          <label><input v-model="policyForm.prioritize_relevance" type="checkbox" /> 관련도 우선</label>
          <label><input v-model="policyForm.prioritize_inventory" type="checkbox" /> 재고 우선</label>
          <label>
            재고 가중치
            <input v-model.number="policyForm.inventory_boost" type="number" step="0.1" min="0" max="2" />
          </label>
          <label>
            마진 비중
            <input v-model.number="policyForm.margin_weight" type="number" step="0.1" min="0" max="1" />
          </label>
          <label>
            관련도 비중
            <input v-model.number="policyForm.relevance_weight" type="number" step="0.1" min="0" max="1" />
          </label>
          <button @click="savePolicySettings">정책 저장</button>
        </div>
      </article>
    </section>

    <section class="visual-grid" v-if="visibleCampaigns.length">
      <article class="card">
        <div class="card-head">
          <h3>운영 판단 설정</h3>
          <span class="chip chip-warn">조정</span>
        </div>
        <div class="decision-form">
          <label>
            캠페인
            <select v-model="decisionRequest.campaign_id" @change="runDecision">
              <option v-for="campaign in visibleCampaigns" :key="campaign.id" :value="campaign.id">
                {{ campaign.name }}
              </option>
            </select>
          </label>
          <label>
            고객 상태
            <select v-model="decisionRequest.user_intent" @change="runDecision">
              <option value="discover">탐색</option>
              <option value="compare">비교</option>
              <option value="buy">구매</option>
              <option value="retain">유지</option>
            </select>
          </label>
          <button @click="runDecision">판단 다시 계산</button>
        </div>
        <div v-if="state.decision" class="decision-output">
          <strong>현재 운영 조건을 기준으로 결과를 다시 계산했습니다.</strong>
          <p>신뢰도 {{ Math.round(state.decision.confidence * 100) }}%</p>
          <p>예상 ROAS 상승 {{ state.decision.expected_roas_lift }}</p>
          <p>예상 수익 상승 {{ state.decision.expected_profit_lift }}</p>
        </div>
      </article>

      <article class="card">
        <div class="card-head">
          <h3>시나리오 시뮬레이션</h3>
          <span class="chip">비교 실행</span>
        </div>
        <div class="simulation-form">
          <label>
            캠페인
            <select v-model="simulationForm.campaign_id">
              <option v-for="campaign in visibleCampaigns" :key="campaign.id" :value="campaign.id">
                {{ campaign.name }}
              </option>
            </select>
          </label>
          <label>
            예산 변화(%)
            <input v-model.number="simulationForm.budget_delta_pct" type="number" />
          </label>
          <label>
            적합도 변화(%)
            <input v-model.number="simulationForm.audience_fit_delta_pct" type="number" />
          </label>
          <label>
            전략 방향
            <select v-model="simulationForm.strategy">
              <option value="balanced">균형</option>
              <option value="growth">성장</option>
              <option value="profit">수익성</option>
              <option value="retention">유지</option>
            </select>
          </label>
          <button @click="runSimulation">시뮬레이션 실행</button>
        </div>
        <div v-if="state.simulation" class="simulation-output">
          <strong>{{ state.simulation.summary }}</strong>
          <p>예상 예산 {{ state.simulation.projected_budget }}</p>
          <p>예상 ROAS {{ state.simulation.projected_roas }}</p>
          <p>예상 마진 {{ Math.round(state.simulation.projected_margin * 100) }}%</p>
        </div>
      </article>
    </section>

    <section class="card" v-if="state.recommendations.length">
      <div class="card-head">
        <h3>현재 추천 결과</h3>
        <span class="chip">적용 결과</span>
      </div>
      <div class="recommendations">
        <div v-for="item in state.recommendations" :key="item.id" class="recommendation-item">
          <strong>{{ item.title }}</strong>
          <p>{{ item.category }} / 관련도 {{ Math.round(item.relevance * 100) }}%</p>
          <span>마진 {{ Math.round(item.margin * 100) }}% / 재고 {{ item.inventory }}</span>
        </div>
      </div>
    </section>
  </div>
</template>
