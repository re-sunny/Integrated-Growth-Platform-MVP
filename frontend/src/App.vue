<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand-block">
        <p class="nav-kicker">Integrated Growth Platform</p>
        <h1 class="brand-title">Hybrid Growth Engine</h1>
        <p class="brand-caption">광고, 추천, 검색 운영을 하나의 흐름으로 연결하는 전략형 콘솔</p>
      </div>
      <nav class="nav-links">
        <RouterLink to="/dashboard">대시보드</RouterLink>
        <RouterLink to="/operations">운영 관리</RouterLink>
        <RouterLink to="/data-studio">데이터 스튜디오</RouterLink>
      </nav>
    </header>

    <main class="page-frame">
      <RouterView />
    </main>
  </div>
</template>
