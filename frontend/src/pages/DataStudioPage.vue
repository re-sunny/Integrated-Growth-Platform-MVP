<script setup>
import { onMounted, reactive } from 'vue'

import { fetchJson } from '../api'

const state = reactive({
  searchDocuments: [],
  logs: [],
  uploadResults: [],
  showUploadPanel: false,
})

const searchDocumentForm = reactive({
  title: '',
  description: '',
  keywords: '',
  score: 0.9,
})

async function loadPage() {
  const [searchDocuments, logs] = await Promise.all([
    fetchJson('/search-documents'),
    fetchJson('/logs'),
  ])
  state.searchDocuments = searchDocuments
  state.logs = logs
}

async function createSearchDocument() {
  if (!searchDocumentForm.title.trim()) return
  await fetchJson('/search-documents', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      title: searchDocumentForm.title,
      description: searchDocumentForm.description,
      keywords: searchDocumentForm.keywords.split(',').map((item) => item.trim()).filter(Boolean),
      score: Number(searchDocumentForm.score),
    }),
  })
  searchDocumentForm.title = ''
  searchDocumentForm.description = ''
  searchDocumentForm.keywords = ''
  searchDocumentForm.score = 0.9
  await loadPage()
}

async function deleteSearchDocument(documentId) {
  await fetchJson(`/search-documents/${documentId}`, { method: 'DELETE' })
  await loadPage()
}

async function uploadExcel(entity, event) {
  const [file] = event.target.files || []
  if (!file) return
  const formData = new FormData()
  formData.append('file', file)
  const path = entity === 'campaigns' ? '/uploads/campaigns' : '/uploads/search-documents'
  const result = await fetchJson(path, {
    method: 'POST',
    body: formData,
  })
  state.uploadResults.unshift(result)
  state.uploadResults = state.uploadResults.slice(0, 5)
  await loadPage()
  event.target.value = ''
}

function toggleUploadPanel() {
  state.showUploadPanel = !state.showUploadPanel
}

onMounted(loadPage)
</script>

<template>
  <div class="page-stack">
    <section class="hero-band studio-band">
      <div class="hero-main">
        <p class="eyebrow">Data Studio</p>
        <h2 class="page-title">업로드, 검색 문서 등록, 운영 로그를 다루는 데이터 작업 공간</h2>
      </div>
      <div class="hero-side">
        <div class="hero-stat">
          <span>작업 방식</span>
          <strong>파일 반영 + 직접 편집</strong>
          <p>반복 입력과 즉시 반영 작업을 한 공간에서 처리합니다.</p>
        </div>
      </div>
    </section>

    <section class="dashboard-grid">
      <article class="feature-card studio-panel warm-panel">
        <div class="section-head">
          <div>
            <p class="eyebrow">Bulk Import</p>
            <h3>Excel 업로드</h3>
          </div>
          <button class="ghost-button" @click="toggleUploadPanel">
            {{ state.showUploadPanel ? '업로드 닫기' : '업로드 열기' }}
          </button>
        </div>
        <div class="panel-note">
          <strong>반복 입력 대신 파일로 한 번에 반영합니다.</strong>
          <p>캠페인 정보와 검색 문서를 Excel 파일로 올리면 운영 화면과 대시보드에 바로 연결됩니다.</p>
        </div>
        <div v-if="state.showUploadPanel" class="upload-grid">
          <label class="upload-block warm">
            <span class="upload-badge">C</span>
            <strong>캠페인 Excel 업로드</strong>
            <p>대량 캠페인 반영</p>
            <input type="file" accept=".xlsx,.csv" @change="uploadExcel('campaigns', $event)" />
          </label>
          <label class="upload-block cool">
            <span class="upload-badge">S</span>
            <strong>검색 문서 Excel 업로드</strong>
            <p>문서 일괄 등록</p>
            <input type="file" accept=".xlsx,.csv" @change="uploadExcel('search', $event)" />
          </label>
        </div>
        <div v-if="state.uploadResults.length" class="upload-results">
          <div v-for="result in state.uploadResults" :key="`${result.entity}-${result.inserted}-${result.skipped}`" class="upload-item">
            <strong>{{ result.entity }}</strong>
            <p>반영 {{ result.inserted }}건 / 건너뜀 {{ result.skipped }}건</p>
          </div>
        </div>
      </article>

      <article class="feature-card studio-panel cool-panel">
        <div class="section-head">
          <div>
            <p class="eyebrow">Document Editor</p>
            <h3>검색 문서 등록</h3>
          </div>
          <span class="chip">직접 입력</span>
        </div>
        <div class="panel-note">
          <strong>검색 결과에 반영할 문서를 직접 등록합니다.</strong>
          <p>제목, 설명, 키워드, 점수를 입력하면 검색 인사이트 영역에서 바로 활용할 수 있습니다.</p>
        </div>
        <div class="document-grid">
          <label class="input-panel title-panel">
            <span class="input-kicker">Title</span>
            <input v-model="searchDocumentForm.title" type="text" placeholder="예: 통합 운영 가이드" />
          </label>
          <label class="input-panel desc-panel">
            <span class="input-kicker">Description</span>
            <input v-model="searchDocumentForm.description" type="text" placeholder="검색 결과에 노출될 설명을 입력하세요" />
          </label>
          <label class="input-panel keyword-panel">
            <span class="input-kicker">Keywords</span>
            <input v-model="searchDocumentForm.keywords" type="text" placeholder="광고,추천,검색" />
          </label>
          <label class="input-panel score-panel">
            <span class="input-kicker">Score</span>
            <input v-model.number="searchDocumentForm.score" type="number" step="0.1" min="0" />
          </label>
          <button class="editor-action" @click="createSearchDocument">문서 추가</button>
        </div>
      </article>

      <article class="feature-card">
        <div class="section-head">
          <div>
            <p class="eyebrow">Saved Documents</p>
            <h3>검색 문서 목록</h3>
          </div>
          <span class="chip">{{ state.searchDocuments.length }}개</span>
        </div>
        <div class="document-list" v-if="state.searchDocuments.length">
          <div v-for="item in state.searchDocuments" :key="item.id" class="document-row">
            <div class="document-score">{{ item.score }}</div>
            <div class="document-copy">
              <strong>{{ item.title }}</strong>
              <p>{{ item.description }}</p>
            </div>
            <button class="ghost-button" @click="deleteSearchDocument(item.id)">삭제</button>
          </div>
        </div>
      </article>

      <article class="feature-card">
        <div class="section-head">
          <div>
            <p class="eyebrow">Activity Feed</p>
            <h3>운영 로그</h3>
          </div>
          <span class="chip">최근 기록</span>
        </div>
        <div class="log-feed" v-if="state.logs.length">
          <div v-for="log in state.logs" :key="log.id" class="feed-row">
            <span class="feed-dot"></span>
            <div>
              <strong>{{ log.summary }}</strong>
              <p>{{ log.entity }} / {{ log.action }}</p>
              <span>{{ log.created_at }}</span>
            </div>
          </div>
        </div>
      </article>
    </section>
  </div>
</template>
