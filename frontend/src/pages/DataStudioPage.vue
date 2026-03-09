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
    <section class="page-hero">
      <div>
        <p class="eyebrow">Data Studio</p>
        <h2 class="page-title">Excel 업로드, 검색 문서 관리, 운영 기록을 다루는 데이터 작업 공간</h2>
      </div>
    </section>

    <section class="visual-grid">
      <article class="card studio-card studio-card-upload">
        <div class="card-head">
          <h3>Excel 업로드</h3>
          <button class="ghost-button" @click="toggleUploadPanel">
            {{ state.showUploadPanel ? '업로드 닫기' : '업로드 열기' }}
          </button>
        </div>
        <div class="studio-subhead">
          <strong>반복 입력 대신 파일로 한 번에 반영합니다.</strong>
          <p>캠페인 정보와 검색 문서를 Excel 파일로 올리면 즉시 운영 화면에 반영됩니다.</p>
        </div>
        <div v-if="state.showUploadPanel" class="upload-panel">
          <label class="upload-field upload-tile warm">
            <span class="upload-icon">C</span>
            캠페인 Excel 업로드
            <input type="file" accept=".xlsx,.csv" @change="uploadExcel('campaigns', $event)" />
          </label>
          <label class="upload-field upload-tile cool">
            <span class="upload-icon">S</span>
            검색 문서 Excel 업로드
            <input type="file" accept=".xlsx,.csv" @change="uploadExcel('search', $event)" />
          </label>
          <div v-if="state.uploadResults.length" class="upload-results">
            <div v-for="result in state.uploadResults" :key="`${result.entity}-${result.inserted}-${result.skipped}`" class="upload-item">
              <strong>{{ result.entity }}</strong>
              <p>반영 {{ result.inserted }}건 / 건너뜀 {{ result.skipped }}건</p>
            </div>
          </div>
        </div>
      </article>

      <article class="card studio-card studio-card-editor">
        <div class="card-head">
          <h3>검색 문서 등록</h3>
          <span class="chip">직접 입력</span>
        </div>
        <div class="document-intro">
          <strong>검색 결과에 반영할 문서를 직접 등록합니다.</strong>
          <p>제목과 설명, 키워드를 묶어서 입력하면 검색 인사이트 영역에 바로 반영됩니다.</p>
        </div>
        <div class="document-form polished">
          <label class="field-card field-wide title-field">
            <span class="field-icon">T</span>
            <span>문서 제목</span>
            <input v-model="searchDocumentForm.title" type="text" placeholder="예: 통합 운영 가이드" />
          </label>
          <label class="field-card field-wide desc-field">
            <span class="field-icon">D</span>
            <span>설명</span>
            <input v-model="searchDocumentForm.description" type="text" placeholder="검색 결과에 노출될 설명을 입력하세요" />
          </label>
          <label class="field-card keyword-field">
            <span class="field-icon">K</span>
            <span>키워드</span>
            <input v-model="searchDocumentForm.keywords" type="text" placeholder="광고,추천,검색" />
          </label>
          <label class="field-card score-card score-field">
            <span class="field-icon">S</span>
            <span>점수</span>
            <input v-model.number="searchDocumentForm.score" type="number" step="0.1" min="0" />
          </label>
          <button class="primary-tall" @click="createSearchDocument">문서 추가</button>
        </div>
      </article>
    </section>

    <section class="visual-grid">
      <article class="card" v-if="state.searchDocuments.length">
        <div class="card-head">
          <h3>검색 문서 목록</h3>
          <span class="chip">저장됨</span>
        </div>
        <div class="search-results">
          <div v-for="item in state.searchDocuments" :key="item.id" class="search-item">
            <div class="score">{{ item.score }}</div>
            <div>
              <strong>{{ item.title }}</strong>
              <p>{{ item.description }}</p>
            </div>
            <button class="ghost-button" @click="deleteSearchDocument(item.id)">삭제</button>
          </div>
        </div>
      </article>

      <article class="card" v-if="state.logs.length">
        <div class="card-head">
          <h3>운영 로그</h3>
          <span class="chip">최근 기록</span>
        </div>
        <div class="log-list">
          <div v-for="log in state.logs" :key="log.id" class="log-item">
            <strong>{{ log.summary }}</strong>
            <p>{{ log.entity }} / {{ log.action }}</p>
            <span>{{ log.created_at }}</span>
          </div>
        </div>
      </article>
    </section>
  </div>
</template>
