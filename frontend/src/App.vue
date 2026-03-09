<template>
  <div class="app-shell">
    <aside class="side-nav">
      <div>
        <p class="nav-kicker">Integrated Growth Platform</p>
        <h1 class="brand-title">Hybrid Growth Engine</h1>
      </div>
      <nav class="nav-links">
        <RouterLink to="/dashboard">대시보드</RouterLink>
        <RouterLink to="/operations">운영 관리</RouterLink>
        <RouterLink to="/data-studio">데이터 스튜디오</RouterLink>
      </nav>
      <p class="nav-caption">광고, 추천, 검색 운영을 한 흐름으로 관리하는 통합 콘솔</p>
    </aside>
    <main class="page-frame">
      <RouterView />
    </main>
  </div>
</template>
