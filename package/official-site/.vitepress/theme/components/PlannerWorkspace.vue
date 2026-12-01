<script setup lang="ts">
import { computed, nextTick, ref } from 'vue'
import { useData } from 'vitepress'
import {
  CalendarDays, ChevronLeft, Compass, Inbox, LayoutDashboard, Menu, Moon,
  PanelRight, Sun, UserRound, UsersRound,
} from 'lucide-vue-next'
import '../landing/home.css'
import '../landing/planner-workspace.css'
import '../landing/planner-console.css'

const props = defineProps<{ page?: 'dashboard' | 'profile' }>()
const { isDark } = useData()
const compact = ref(false)
const mobileOpen = ref(false)
const mobileToggle = ref<HTMLButtonElement>()
const sidebar = ref<HTMLElement>()
const title = computed(() => props.page === 'profile' ? 'پروفایل' : 'داشبورد')
const navigation = [
  { title: 'داشبورد', href: '/dashboard', icon: LayoutDashboard },
  { title: 'برنامه‌های من', href: '/dashboard#my-plans', icon: CalendarDays },
  { title: 'گروه‌های من', href: '/dashboard#my-groups', icon: UsersRound },
  { title: 'دعوت‌های دریافتی', href: '/dashboard#incoming-invitations', icon: Inbox },
]

function closeMobileMenu() {
  if (!mobileOpen.value) return
  mobileOpen.value = false
  mobileToggle.value?.focus()
}

async function toggleMobileMenu() {
  if (mobileOpen.value) {
    closeMobileMenu()
    return
  }
  mobileOpen.value = true
  await nextTick()
  sidebar.value?.querySelector('nav a')?.focus()
}
</script>

<template>
  <div v-if="page" class="trailsnap-home planner-workspace planner-console" :class="{ 'is-compact': compact, 'is-mobile-open': mobileOpen }" dir="rtl" lang="fa" @keydown.esc="closeMobileMenu">
    <aside id="planner-navigation" ref="sidebar" class="console-sidebar">
      <a class="console-brand" href="/" title="دورهمی‌یار">
        <span class="console-brand-mark"><Compass :size="19" aria-hidden="true" /></span>
        <span class="console-nav-text">دورهمی‌یار</span>
      </a>
      <nav class="console-navigation" aria-label="ناوبری حساب">
        <div class="console-nav-group">
          <p>برنامه‌ریزی</p>
          <a v-for="item in navigation" :key="item.href" :href="item.href" :title="item.title" :aria-label="item.title" :aria-current="page === 'dashboard' && item.href === '/dashboard' ? 'page' : undefined" @click="mobileOpen = false">
            <component :is="item.icon" :size="18" aria-hidden="true" />
            <span class="console-nav-text">{{ item.title }}</span>
          </a>
        </div>
        <div class="console-nav-group console-nav-account">
          <p>حساب کاربری</p>
          <a href="/profile" title="پروفایل" aria-label="پروفایل" :aria-current="page === 'profile' ? 'page' : undefined" @click="mobileOpen = false">
            <UserRound :size="18" aria-hidden="true" />
            <span class="console-nav-text">پروفایل</span>
          </a>
        </div>
      </nav>
    </aside>
    <div class="console-main">
      <header class="console-topbar">
        <button class="console-icon-button console-desktop-toggle" type="button" :aria-label="compact ? 'باز کردن نوار کناری' : 'جمع کردن نوار کناری'" :aria-expanded="!compact" aria-controls="planner-navigation" @click="compact = !compact">
          <PanelRight :size="19" aria-hidden="true" />
        </button>
        <button ref="mobileToggle" class="console-icon-button console-mobile-toggle" type="button" aria-label="منوی حساب" :aria-expanded="mobileOpen" aria-controls="planner-navigation" @click="toggleMobileMenu">
          <Menu :size="21" aria-hidden="true" />
        </button>
        <nav class="console-breadcrumb" aria-label="مسیر صفحه">
          <a v-if="page === 'profile'" href="/dashboard">داشبورد</a>
          <span v-else>حساب کاربری</span>
          <ChevronLeft :size="15" aria-hidden="true" />
          <span aria-current="page">{{ title }}</span>
        </nav>
        <button class="console-icon-button console-theme" type="button" :aria-label="isDark ? 'تغییر به تم روشن' : 'تغییر به تم تیره'" @click="isDark = !isDark">
          <Sun v-if="isDark" :size="18" aria-hidden="true" />
          <Moon v-else :size="18" aria-hidden="true" />
        </button>
      </header>
      <main class="console-content">
        <slot />
      </main>
    </div>
  </div>
  <main v-else class="trailsnap-home planner-workspace" dir="rtl" lang="fa">
    <header class="planner-topbar">
      <div class="planner-width planner-topbar-inner">
        <a class="planner-brand" href="/"><span aria-hidden="true">✦</span> دورهمی‌یار</a>
        <nav aria-label="حساب کاربری">
          <a href="/dashboard">داشبورد</a>
        </nav>
      </div>
    </header>
    <div class="planner-width planner-content">
      <slot />
    </div>
  </main>
</template>
