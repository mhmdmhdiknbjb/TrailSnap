<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'
import { useData } from 'vitepress'
import '../landing/home.css'
import { plannerFlowUrl, requestPlannerProfile } from '../plannerProfile'

const { isDark } = useData()
const themeLabel = computed(() => isDark.value ? 'تغییر به تم روشن' : 'تغییر به تم تیره')

async function toggleTheme(event: MouseEvent) {
  const button = event.currentTarget as HTMLButtonElement
  const next = !isDark.value

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    isDark.value = next
    return
  }

  if (!document.startViewTransition) {
    isDark.value = next
    await nextTick()
    button.closest('.gathering-home')?.animate?.([{ opacity: .8 }, { opacity: 1 }], 260)
    return
  }

  const rect = button.getBoundingClientRect()
  const root = document.documentElement
  root.style.setProperty('--theme-x', `${rect.left + rect.width / 2}px`)
  root.style.setProperty('--theme-y', `${rect.top + rect.height / 2}px`)
  document.startViewTransition(async () => {
    isDark.value = next
    await nextTick()
  })
}

const featureGrid = ref<HTMLElement | null>(null)
let motionObserver: IntersectionObserver | undefined

onMounted(() => {
  if (!('IntersectionObserver' in window) || !featureGrid.value) return

  motionObserver = new IntersectionObserver((entries, observer) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue
      entry.target.classList.add('gather-in-view')
      observer.unobserve(entry.target)
    }
  }, { threshold: 0.08 })

  for (const feature of featureGrid.value.querySelectorAll('.gather-feature')) {
    motionObserver.observe(feature)
  }
})

onUnmounted(() => motionObserver?.disconnect())

const appOrigin = (import.meta.env.VITE_PLANNER_APP_ORIGIN || '').replace(/\/$/, '')
// The planner owns authentication and validates access to the protected route.
const createPlanPath = '/plans/new'
const createPlanUrl = appOrigin + createPlanPath
const loginUrl = appOrigin + '/login'
const loginToCreatePlanUrl = loginUrl + '?redirect=' + encodeURIComponent(createPlanPath)

async function startPlan(event: MouseEvent) {
  if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
  event.preventDefault()
  let destination = loginToCreatePlanUrl
  try {
    if (!appOrigin) {
      const token = localStorage.getItem('user_token')
      if (token) {
        const { profile } = await requestPlannerProfile(token)
        if (profile) {
          window.location.assign(profile.completed ? createPlanUrl : plannerFlowUrl('/complete-profile', createPlanPath))
          return
        }
      }
      window.location.assign(destination)
      return
    }

    const response = await fetch(appOrigin + '/api/auth/session', {
      credentials: 'include',
      headers: { Accept: 'application/json' },
      cache: 'no-store',
      signal: AbortSignal.timeout(3000),
    })
    if (response.ok && (await response.json())?.authenticated === true) {
      destination = createPlanUrl
    }
  } catch {
    // If session lookup is unavailable, the login page resolves the session.
  }
  window.location.assign(destination)
}


const features = [
  {
    id: 'group',
    icon: '◎',
    title: "با یه «بریم بیرون؟» شروع کنید",
    paragraphs: [
      "برنامه رو بسازید و لینکش رو برای دوستاتون بفرستید. هرکس اگه بخواد وقت آزاد، سلیقه یا بودجه‌اش رو می‌گه. هوش مصنوعی اطلاعات رو جمع می‌کنه و خودش سراغ پیدا کردن برنامه می‌ره.",
    ],
  },
  {
    id: 'preferences',
    icon: '◇',
    title: "جور کردن زمان و بودجه با هوش مصنوعیه",
    paragraphs: [
      "هوش مصنوعی خودش وقت آزاد، بودجه و محدودهٔ گروه رو بررسی می‌کنه. اگه شرایط با هم جور نباشه، مشخص می‌کنه چه چیزی جلوی انتخاب رو گرفته تا گروه راحت‌تر تصمیم بگیره.",
    ],
  },
  {
    id: 'suggestions',
    icon: '✦',
    title: "هوش مصنوعی خودش جا پیدا می‌کنه و برنامه می‌چینه",
    paragraphs: [
      "هوش مصنوعی فعالیت و مکان پیدا می‌کنه و ساعت و ترتیب توقف‌ها رو می‌چینه. هر پیشنهاد آماده می‌گه کجا برید، کی برسید و حدوداً چقدر خرج دارید.",
    ],
  },
  {
    id: 'estimate',
    icon: '≈',
    title: "هزینهٔ هر نفر از قبل حساب می‌شه",
    paragraphs: [
      "هوش مصنوعی هزینهٔ تقریبی هر نفر رو برای هر برنامه حساب می‌کنه. اگه قیمت‌ها معلوم باشن، ورودی، خوراکی و رفت‌وآمد رو هم جدا نشون می‌ده تا انتخاب راحت‌تر بشه.",
    ],
  },
  {
    id: 'voting',
    icon: '✓',
    title: "از بین برنامه‌های آماده یکی رو انتخاب کنید",
    paragraphs: [
      "هوش مصنوعی زمان، مکان و هزینهٔ هر برنامه رو کنار هم نشون می‌ده. شما و دوستاتون می‌تونید رأی بدید و برنامهٔ دلخواهتون رو برای رزرو تأیید کنید.",
    ],
  },
  {
    id: 'booking',
    icon: '◷',
    title: "رزرو رو بسپارید به هوش مصنوعی",
    paragraphs: [
      "بعد از انتخاب، هوش مصنوعی ظرفیت رو چک می‌کنه و برای مکان‌های پشتیبانی‌شده خودش رزرو رو ثبت می‌کنه. اگه فقط ساعت یا هزینهٔ متفاوتی در دسترس باشه، اول تأیید گروه رو می‌گیره.",
    ],
  },
  {
    id: 'telegram',
    icon: '↗',
    title: "جزئیات قرار خودکار به دوستاتون می‌رسه",
    paragraphs: [
      "هوش مصنوعی بعد از قطعی شدن قرار، ساعت، آدرس، لینک نقشه و جزئیات رزرو رو توی گروه تلگرامِ متصل می‌فرسته. تأییدیه هم توی صفحهٔ برنامه می‌مونه.",
    ],
  },
  {
    id: 'assistant',
    icon: '↔',
    title: "روز قرار، جواب سؤال‌ها با هوش مصنوعیه",
    paragraphs: [
      "شما و دوستاتون می‌تونید ساعت قرار، آدرس دقیق یا توقف بعدی رو بپرسید. هوش مصنوعی از روی آخرین نسخهٔ برنامه جواب می‌ده.",
    ],
  },
  {
    id: 'changes',
    icon: '↻',
    title: "اگه شرایط عوض شد، هوش مصنوعی برنامهٔ تازه می‌ده",
    paragraphs: [
      "اگه کسی دیر برسه یا شرایط عوض بشه، هوش مصنوعی زمان‌بندی تازه پیشنهاد می‌ده. شما تأیید می‌کنید و هوش مصنوعی برنامه رو به‌روز می‌کنه، وضعیت رزرو رو مشخص می‌کنه و به گروه خبر می‌ده.",
    ],
  },
  {
    id: 'settlement',
    icon: '÷',
    title: "خرج واقعی رو ثبت کنید، دنگ خودش حساب می‌شه",
    paragraphs: [
      "بعد از قرار، شما و دوستاتون فقط مبلغ واقعی هر خرج و افراد شریک رو ثبت می‌کنید. وب‌اپ خودش حساب می‌کنه هر نفر چقدر به کی بدهکاره. برآورد قبل از قرار برای مقایسه‌ست و دنگ از روی خرج واقعی حساب می‌شه.",
    ],
  },
]

const widgetLabels: Record<string, string[]> = {
  group: ['لینک دعوت', 'عضویت در گروه', 'ثبت نظر'],
  preferences: ['ساعت آزاد', 'سقف بودجه', 'علایق اعضا'],
  estimate: ['ورودی', 'خوراکی', 'رفت‌وآمد'],
  voting: ['پیشنهادها', 'رأی اعضا', 'انتخاب گروه'],
  telegram: ['زمان و مکان', 'لینک نقشه', 'جزئیات رزرو'],
  assistant: ['ساعت شروع', 'محل قرار', 'وضعیت رزرو'],
  changes: ['زمان پیشنهادی', 'تأیید گروه', 'وضعیت رزرو'],
  settlement: ['خرج ثبت‌شده', 'سهم افراد', 'مبلغ تسویه'],
}

const sectionPhotos: Record<string, string> = {
  group: '/iran/sanaei-cafe.jpg',
  booking: '/iran/enghelab-cinema.jpg',
  assistant: '/iran/tehran-museum.jpg',
  settlement: '/iran/tehran-cafe-friends.jpg',
}

const featurePhotos = [
  { src: '/iran/tehran-cafe-friends.jpg', label: 'کافه‌گردی توی تهران' },
  { src: '/iran/iranshahr.jpg', label: 'خیابان ایرانشهر' },
  { src: '/iran/tehran-museum.jpg', label: 'موزهٔ هنرهای معاصر تهران' },
]
</script>

<template>
  <div class="trailsnap-home gathering-home" lang="fa" dir="rtl">
    <div class="gather-scroll-progress" aria-hidden="true"></div>
    <header class="site-header">
      <div class="wrap header-inner">
        <a class="brand" href="/" aria-label="صفحهٔ اصلی دورهمی‌یار">
          <span class="gather-mark" aria-hidden="true">✦</span>
          <span class="brand-text"><strong>دورهمی‌یار</strong></span>
        </a>
        <nav class="nav-links" aria-label="منوی اصلی">
          <a href="#features">امکانات</a>
        </nav>
        <div class="nav-actions">
          <a class="gather-nav-login" :href="loginUrl">ورود</a>
          <button class="theme-toggle" type="button" :aria-pressed="isDark" :aria-label="themeLabel" :title="themeLabel" @click="toggleTheme">
            <svg class="icon-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.2A8.2 8.2 0 0 1 9.8 4 8.5 8.5 0 1 0 20 14.2Z" /></svg>
            <svg class="icon-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2" /><path d="M12 2v2.4M12 19.6V22M2 12h2.4M19.6 12H22M4.9 4.9l1.7 1.7M17.4 17.4l1.7 1.7M4.9 19.1l1.7-1.7M17.4 6.6l1.7-1.7" /></svg>
          </button>
        </div>
      </div>
    </header>

    <main>
      <section id="gathering-top" class="hero gathering-hero" aria-labelledby="gathering-title">
        <div class="hero-atmosphere" aria-hidden="true"><span class="hero-sun"></span><span class="hero-arch"></span></div>
        <div class="wrap hero-inner">
          <div class="hero-copy">
            <h1 id="gathering-title" class="hero-title"><span class="gather-phrase">شما بگید بریم بیرون،</span> <span class="title-accent">هوش&nbsp;مصنوعی کارها رو انجام می‌ده</span></h1>
            <p class="hero-lead">از یه «بریم بیرون؟» شروع کنید. هوش مصنوعی خودش تفریح و جا پیدا می‌کنه، ساعت و هزینه رو درمیاره و برنامهٔ آماده می‌ده. شما انتخابش می‌کنید، هوش مصنوعی رزرو رو انجام می‌ده و توی تلگرام به دوستاتون خبر می‌ده.</p>
            <div class="hero-actions">
              <a class="btn btn-primary" :href="loginToCreatePlanUrl" @click="startPlan">ساخت برنامه <span aria-hidden="true">←</span></a>
              <a class="btn btn-ghost" :href="loginUrl">ورود</a>
            </div>
          </div>

          <div class="hero-stage">
            <span class="stage-glow" aria-hidden="true"></span>
            <div class="hero-window">
              <div class="window-chrome">
                <span class="window-dots" aria-hidden="true"><i></i><i></i><i></i></span>
                <span class="window-url">دورهمی‌یار</span>
                <span class="window-live"><i></i>پیش‌نمایش</span>
              </div>
              <div class="gathering-preview">
                <div class="gather-preview-head">
                  <h2>قرار این هفته</h2>
                  <span>۵ نفر</span>
                </div>
                <p class="gather-preview-note">برآورد هزینه برای هر نفر</p>
                <div class="gather-option is-selected">
                  <div><strong><a href="https://davvvat.ir/event/1d49444610" target="_blank" rel="noopener noreferrer">کارگاه پرترهٔ رخ‌کشون</a></strong><p>پنجشنبه، ساعت ۱۰ · سنایی</p></div>
                  <div><strong>رایگان</strong><p>گزینهٔ منتخب</p></div>
                </div>
                <div class="gather-option">
                  <div><strong>تئاتر، خیابان‌گردی و کافه</strong><p>جمعه، ساعت ۱۸ · تئاتر شهر تا ایرانشهر</p></div>
                  <div><strong class="gather-option-price">۱٬۲۰۰٬۰۰۰&nbsp;تومان</strong><p>گزینهٔ دوم</p></div>
                </div>
                <p class="gather-preview-confirm"><span aria-hidden="true">✓</span> نمونهٔ ثبت‌نام کارگاه برای ۵ نفر</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <div id="features" class="gather-section wrap">
        <div ref="featureGrid" class="gather-feature-grid">
          <section v-for="feature in features" :id="feature.id" :key="feature.id"
            :aria-labelledby="feature.id + '-title'" class="gather-feature"
            :class="{ 'has-scene': sectionPhotos[feature.id] }">
            <figure v-if="sectionPhotos[feature.id]" class="gather-scene" aria-hidden="true">
              <img :src="sectionPhotos[feature.id]" alt="" loading="lazy" decoding="async">
            </figure>
            <div class="gather-feature-copy">
              <span class="cap-index" aria-hidden="true">{{ feature.icon }}</span>
              <h2 :id="feature.id + '-title'" class="gather-widget-title">{{ feature.title }}</h2>
              <div class="gather-feature-prose">
                <p v-for="paragraph in feature.paragraphs" :key="paragraph">{{ paragraph }}</p>
              </div>
              <div v-if="feature.id === 'settlement'" class="hero-actions">
                <a class="btn btn-primary" :href="loginToCreatePlanUrl" @click="startPlan">ساخت برنامه <span aria-hidden="true">←</span></a>
              </div>
            </div>

            <div class="gather-feature-visual" :aria-hidden="feature.id !== 'suggestions'">
              <div v-if="feature.id === 'suggestions'" class="album-wall" role="region" aria-label="عکس‌های پیشنهادها" tabindex="0">
                <figure v-for="(photo, i) in featurePhotos" :key="photo.src" class="album-tile" :class="`tile-${i}`">
                  <img :src="photo.src" alt="" loading="lazy"><figcaption><strong>{{ photo.label }}</strong></figcaption>
                </figure>
              </div>

              <div v-else-if="feature.id === 'booking' || feature.id === 'changes'" class="route-demo">
                <svg viewBox="0 0 320 92" preserveAspectRatio="none">
                  <path class="route-line" pathLength="1" d="M18 70 C70 70 82 26 150 26 S238 70 302 70" />
                  <circle cx="18" cy="70" r="4" /><circle cx="150" cy="26" r="4" /><circle cx="302" cy="70" r="4" />
                </svg>
                <span class="route-pin pin-a">{{ feature.id === 'booking' ? 'اعلام نتیجه' : 'وضعیت رزرو' }}</span>
                <span class="route-pin pin-b">{{ feature.id === 'booking' ? 'رزرو' : 'تأیید' }}</span>
                <span class="route-pin pin-c">{{ feature.id === 'booking' ? 'ظرفیت' : 'زمان تازه' }}</span>
              </div>

              <div v-else-if="feature.id === 'estimate' || feature.id === 'settlement'" class="nt-ticket gather-ticket">
                <div class="nt-ticket-head">{{ feature.id === 'estimate' ? 'ریز برآورد هزینه' : 'صورت‌حساب گروه' }}</div>
                <div class="nt-route"><div v-for="label in widgetLabels[feature.id]" :key="label"><b>{{ label }}</b></div></div>
                <div class="nt-ticket-foot">{{ feature.id === 'estimate' ? 'قبل از انتخاب' : 'بعد از قرار' }}</div>
              </div>

              <div v-else-if="feature.id === 'telegram' || feature.id === 'voting'" class="panel diary-panel">
                <div class="panel-bar"><span class="diary-label"><i></i>{{ feature.id === 'telegram' ? 'گروه تلگرام' : 'رأی‌گیری گروه' }}</span></div>
                <div class="gather-panel-body">
                  <div v-for="label in widgetLabels[feature.id]" :key="label" class="search-field"><span>✓</span> {{ label }}</div>
                </div>
              </div>

              <div v-else class="search-demo gather-search">
                <div class="search-field"><span>{{ feature.icon }}</span>{{ widgetLabels[feature.id][0] }}<i class="caret"></i></div>
                <div class="search-chips"><span v-for="label in widgetLabels[feature.id].slice(1)" :key="label">{{ label }}</span></div>
              </div>
            </div>
          </section>
        </div>
      </div>

    </main>
    <footer id="gathering-footer" class="gather-footer">
      <div class="wrap">
        <div class="gather-footer-main">
          <div class="gather-footer-identity">
            <a class="brand" href="/">
              <span class="gather-mark" aria-hidden="true">✦</span>
              <span class="brand-text"><strong>دورهمی‌یار</strong></span>
            </a>
          </div>
          <nav class="gather-footer-links" aria-label="پیوندهای فوتر">
            <a href="#features">امکانات</a>
            <a :href="loginUrl">ورود</a>
          </nav>
          <div class="gather-footer-start">
            <span class="gather-mark" aria-hidden="true">✦</span>
            <a class="btn btn-primary" :href="loginToCreatePlanUrl" @click="startPlan">
              ساخت برنامه <span aria-hidden="true">←</span>
            </a>
          </div>
        </div>
        <div class="gather-footer-bottom">
          <small>© {{ new Date().getFullYear().toLocaleString('fa-IR', { useGrouping: false }) }} دورهمی‌یار</small>
          <a class="gather-footer-back" href="#gathering-top">بازگشت به بالا <span aria-hidden="true">↑</span></a>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
@font-face {
  font-family: "Estedad";
  src: url("/fonts/Estedad-variable.woff2") format("woff2");
  font-style: normal;
  font-weight: 100 900;
  font-display: swap;
}
.trailsnap-home.gathering-home[dir="rtl"] {
  --sans: Estedad, Vazirmatn, Tahoma, sans-serif;
  --serif: var(--sans);
  --mono: var(--sans);
}
.gathering-home .site-header { position: absolute; }
.gathering-home .gather-scroll-progress { z-index: 111; }

.trailsnap-home .gathering-hero .hero-title,
.gather-widget-title,
.gather-preview-head h2 {
  font-family: var(--serif);
  line-height: 1.45;
  font-weight: 700;
}
.gather-mark {
  display: inline-grid;
  place-items: center;
  width: 2.5rem;
  height: 2.5rem;
  border: 1px solid var(--line-strong);
  border-radius: 50%;
  color: var(--accent);
}
.gathering-preview { padding: clamp(1rem, 4vw, 2.75rem); }
.gather-preview-head, .gather-option {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: .65rem;
}
.gather-preview-head h2 { font-size: clamp(1.25rem, 3vw, 2rem); font-weight: 700; }
.gather-preview-head > span, .gather-preview-note, .gather-option p { color: var(--muted); font-size: .85rem; }
.gather-preview-note { margin: 1rem 0 .45rem; }
.gather-option { padding: .85rem; border: 1px solid var(--line); border-radius: 12px; margin-bottom: .6rem; background: var(--surface); }
.gather-option.is-selected { border-color: var(--teal); }
.gather-option > div:first-child { min-width: 0; }
.gather-option > div:last-child { flex-shrink: 0; text-align: end; }
.gather-option-price { display: inline-block; white-space: nowrap; }
.gather-preview-confirm { margin-top: 1rem; color: var(--teal); font-weight: 700; }
.gathering-hero .hero-title {
  font-size: clamp(1.95rem, 4.3vw, 4.2rem);
  line-height: 1.44;
  text-wrap: balance;
}
.trailsnap-home .gathering-hero .title-accent {
  display: inline;
  color: var(--accent);
  background: none;
}
.trailsnap-home .gathering-hero .title-accent::after { content: none; }
.gathering-hero :is(.hero-lead, .gather-hero-detail) {
  max-inline-size: 58ch;
  font-size: clamp(.96rem, 1.2vw, 1.1rem);
  line-height: 1.85;
  color: var(--ink-soft);
  text-wrap: pretty;
}
.gather-section { padding-block: clamp(3rem, 7vw, 7rem); scroll-margin-top: 4rem; }
.gather-feature-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: clamp(1.5rem, 5vh, 3.5rem);
}
.gather-feature {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, .9fr);
  align-items: center;
  gap: clamp(1.5rem, 6vw, 6rem);
  min-height: 76vh;
  min-height: 76svh;
  padding-block: clamp(2rem, 6vw, 5rem);
  border-block-end: 1px solid var(--line);
}
.gather-feature-copy { display: grid; gap: .9rem; }
.gather-feature-prose {
  max-inline-size: 60ch;
  color: var(--ink-soft);
  font-size: clamp(.96rem, 1.15vw, 1.06rem);
  font-weight: 400;
  line-height: 1.9;
  text-wrap: pretty;
}
.gather-feature-prose p + p { margin-block-start: .8rem; }
.gather-widget-title { font-size: clamp(1.45rem, 2.45vw, 2.35rem); line-height: 1.45; font-weight: 700; text-wrap: balance; }
.gather-feature-visual { min-width: 0; }
.gather-feature-visual :is(.album-wall, .route-demo, .search-demo) { margin: 0; }
.gather-ticket { transform: rotate(-2deg); box-shadow: var(--shadow-soft); }
.gather-ticket .nt-route { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .5rem; }
.gather-ticket .nt-route b { font-size: clamp(.75rem, 2vw, 1.1rem); }
.gather-panel-body, .gather-search { display: grid; gap: .65rem; padding: 1.15rem; }
.gather-search { padding: clamp(1rem, 3vw, 2rem); background: var(--surface); border: 1px solid var(--line); border-radius: 18px; box-shadow: var(--shadow-soft); }
.gathering-home {
  background-image: radial-gradient(ellipse at 94% 12%, rgba(var(--accent-rgb), .16), transparent 34rem),
    radial-gradient(ellipse at 10% 53%, rgba(65, 117, 102, .14), transparent 36rem);
}
.gather-feature { position: relative; isolation: isolate; }
.gather-scene {
  position: absolute;
  z-index: -1;
  inset: .75rem 0;
  margin: 0;
  overflow: hidden;
  border-radius: clamp(1rem, 3vw, 2.5rem);
  background: var(--bg-soft);
}
.gather-scene img { display: block; width: 100%; height: 100%; object-fit: cover; }
.gather-scene::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(to left, var(--bg) 2%, color-mix(in srgb, var(--bg) 89%, transparent) 44%, transparent 86%);
}
.has-scene { padding-inline: clamp(1.1rem, 5vw, 4.5rem); }
.has-scene .gather-feature-prose { color: var(--ink-soft); }

#group { min-height: 83svh; align-items: end; }
#group .gather-feature-visual { align-self: center; max-width: 22rem; width: 100%; justify-self: center; }
#preferences { grid-template-columns: minmax(0, .75fr) minmax(0, 1.25fr); }
#preferences .gather-feature-visual { grid-area: 1 / 1; max-width: 25rem; width: 100%; }
#preferences .gather-feature-copy { grid-area: 1 / 2; }

#suggestions { grid-template-columns: minmax(0, 1fr); align-content: center; min-height: 88svh; }
#suggestions .gather-feature-copy { max-width: 53rem; }
#suggestions .gather-feature-visual { width: min(94%, 64rem); justify-self: end; }
#suggestions .album-wall { min-height: clamp(12rem, 28vw, 22rem); }

#estimate { grid-template-columns: minmax(0, .83fr) minmax(0, 1.17fr); }
#estimate .gather-feature-visual { grid-area: 1 / 1; }
#estimate .gather-feature-copy { grid-area: 1 / 2; }
#estimate .gather-ticket { transform: rotate(4deg); }

#voting .gather-feature-visual, #changes .gather-feature-visual { width: min(100%, 28rem); justify-self: end; }
#booking { min-height: 94svh; grid-template-columns: minmax(0, 1fr); align-content: end; }
#booking .gather-feature-copy { max-width: 48rem; }
#booking .gather-feature-visual { width: min(100%, 36rem); justify-self: end; }
#booking .gather-scene::after { background: linear-gradient(to top, var(--bg), color-mix(in srgb, var(--bg) 90%, transparent) 40%, transparent 96%); }

#telegram { grid-template-columns: minmax(0, 1.15fr) minmax(0, .85fr); }
#telegram .gather-feature-visual { grid-area: 1 / 1; width: min(100%, 31rem); }
#telegram .gather-feature-copy { grid-area: 1 / 2; }

#assistant { min-height: 83svh; }
#assistant .gather-feature-visual { width: min(100%, 24rem); justify-self: center; }

#settlement { grid-template-columns: minmax(0, 1fr); align-content: center; justify-items: center; min-height: 88svh; text-align: center; }
#settlement .gather-feature-copy { justify-items: center; }
#settlement .gather-feature-visual { width: min(100%, 28rem); }
#settlement .gather-scene::after { background: radial-gradient(ellipse at center, var(--bg) 24%, color-mix(in srgb, var(--bg) 85%, transparent) 59%, color-mix(in srgb, var(--bg) 30%, transparent)); }

@media (max-width: 760px) {
  .gather-feature-grid :is(#preferences, #estimate, #telegram, .gather-feature) { grid-template-columns: minmax(0, 1fr); align-content: center; }
  .gather-feature-grid :is(#preferences, #estimate, #telegram) :is(.gather-feature-visual, .gather-feature-copy) { grid-area: auto; }
  .gather-feature-grid :is(#preferences, #estimate, #telegram, #voting, #changes) .gather-feature-visual { justify-self: center; }
  .has-scene .gather-scene::after { background: linear-gradient(to bottom, var(--bg) 16%, color-mix(in srgb, var(--bg) 90%, transparent) 62%, transparent); }
  #booking .gather-scene::after { background: linear-gradient(to bottom, var(--bg) 16%, color-mix(in srgb, var(--bg) 90%, transparent) 62%, transparent); }
}
.gather-hero-detail { color: var(--ink-soft); margin-block-start: .85rem; }
@media (max-width: 760px) {
  .gathering-hero .hero-inner { gap: 2rem; }
  .gathering-hero .hero-stage { min-height: 0; }
}

.gather-footer {
  border-block-start: 1px solid var(--line);
  background: radial-gradient(ellipse at 92% 5%, rgba(var(--accent-rgb), .16), transparent 55%), var(--bg-soft);
}
.gather-footer-main {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto minmax(13rem, 19rem);
  grid-template-areas: "identity links start";
  align-items: center;
  gap: clamp(1rem, 4vw, 3.25rem);
  padding-block: clamp(1.65rem, 4vw, 3.25rem);
}
.gather-footer-identity { grid-area: identity; min-width: 0; }
.gather-footer-identity .brand { display: inline-flex; }
.gather-footer-identity .brand strong { font-size: clamp(1.5rem, 3vw, 2.3rem); }
.gather-footer-identity .gather-mark {
  background: var(--surface);
  width: 3.2rem;
  height: 3.2rem;
}
.gather-footer-links {
  grid-area: links;
  display: flex;
  align-items: center;
  justify-content: end;
  gap: clamp(.7rem, 2vw, 1.5rem);
}
.gather-footer-links a {
  display: flex;
  align-items: center;
  min-height: 44px;
  gap: .3rem;
  color: var(--ink-soft);
  white-space: nowrap;
}
.gather-footer-links a::after { content: "←"; color: var(--accent); }
.gather-footer-start {
  grid-area: start;
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  align-items: center;
  gap: .65rem;
  padding: clamp(.65rem, 1.5vw, 1rem);
  border: 1px solid var(--line-strong);
  border-radius: 18px;
  background: radial-gradient(ellipse at right, rgba(var(--accent-rgb), .14), transparent 70%), var(--surface);
}
.gather-footer-start .gather-mark { flex: 0 0 auto; background: var(--bg); }
.gather-footer-start .btn { width: 100%; min-height: 44px; padding-inline: .65rem; }
.gather-footer-bottom {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  grid-template-areas: "copyright back";
  align-items: center;
  gap: .75rem;
  border-block-start: 1px solid var(--line);
  padding-block: 1.1rem;
  color: var(--muted);
}
.gather-footer-bottom small { grid-area: copyright; }
.gather-footer-back { grid-area: back; justify-self: end; }
.gather-footer-bottom a { display: inline-flex; align-items: center; gap: .4rem; }
.gather-footer-bottom span {
  display: grid;
  place-items: center;
  width: 2rem;
  aspect-ratio: 1;
  border: 1px solid var(--line-strong);
  border-radius: 50%;
  color: var(--accent);
}
.gather-footer a:not(.btn):hover { color: var(--accent); }
@media (max-width: 760px) {
  .gather-footer-main {
    grid-template-columns: minmax(0, 1fr) auto;
    grid-template-areas: "identity links" "start start";
  }
  .gather-footer-identity .brand { gap: .4rem; }
  .gather-footer-identity .brand strong { font-size: clamp(1rem, 4vw, 1.4rem); white-space: nowrap; }
  .gather-footer-identity .gather-mark { width: 2.1rem; height: 2.1rem; }
  .gather-footer-bottom {
    grid-template-columns: minmax(0, 1fr) auto;
    grid-template-areas: "copyright back";
  }
  .gather-footer-bottom small { text-align: center; }
}
.trailsnap-home .gathering-hero {
  box-sizing: border-box;
  min-height: 100vh;
  min-height: 100svh;
  padding-block: clamp(4.75rem, 12svh, 7rem) clamp(1rem, 4svh, 3rem);
}
.gathering-hero .hero-title { margin-block: 0 .65rem; }
.gathering-hero .hero-actions { margin-block-start: 1rem; flex-direction: row; }
@media (min-width: 680px) {
  .trailsnap-home .gathering-hero .hero-inner {
    grid-template-columns: minmax(0, 1.12fr) minmax(0, 1fr);
    gap: clamp(1.5rem, 4vw, 4rem);
  }
  .gathering-hero .gathering-preview { padding: clamp(.85rem, 2vw, 1.65rem); }
}
@media (max-width: 679px) {
  .gathering-home .header-inner { gap: .5rem; }
  .gathering-home .nav-links {
    display: flex;
    margin-inline-start: auto;
  }
  .gathering-home .nav-links a {
    display: inline-flex;
    align-items: center;
    min-height: 44px;
    padding-inline: .5rem;
  }
  .gathering-home .theme-toggle { width: 44px; height: 44px; }
  .trailsnap-home .gathering-hero .hero-inner { grid-template-columns: minmax(0, 1fr); gap: .9rem; }
  .gathering-hero .hero-title { font-size: clamp(1.45rem, 6vw, 2rem); }
  .gathering-hero .hero-lead { font-size: .95rem; line-height: 1.75; }
  .gathering-hero .gathering-preview { padding: .65rem .85rem; }
  .gathering-hero .gather-option { padding: .35rem .6rem; margin-block-end: .3rem; }
  .gathering-hero .gather-preview-note, .gathering-hero .gather-preview-confirm { margin-block: .25rem; }
  .gathering-hero .hero-actions { gap: .6rem; }
  .gathering-hero .hero-actions .btn { width: auto; min-height: 44px; }
  .gathering-hero .hero-actions .btn-primary { flex: 1; }
  .gathering-hero .hero-actions .btn-ghost { min-width: 4.75rem; }

  .gather-section { padding-block: 1.5rem 2.5rem; }
  .gather-feature-grid { gap: 1rem; }
  .gather-feature-grid .gather-feature[id] {
    min-height: 0;
    min-width: 0;
    padding-block: 2rem;
    gap: 1.1rem;
    scroll-margin-top: 4.5rem;
  }
  .gather-feature-copy { gap: .65rem; min-width: 0; }
  .gather-widget-title { font-size: clamp(1.25rem, 5.2vw, 1.55rem); }
  .gather-feature-prose { font-size: .96rem; line-height: 1.9; }
  .gather-feature.has-scene { padding-inline: 0; }
  .gather-feature-grid .gather-scene {
    position: relative;
    inset: auto;
    z-index: auto;
    aspect-ratio: 16 / 10;
  }
  .gather-feature-grid .gather-scene img {
    object-fit: contain;
  }
  .gather-feature-grid .gather-scene::after { content: none; }
  .gather-feature-grid :is(#group, #booking) {
    padding-inline: clamp(1rem, 5vw, 1.5rem);
    padding-block-end: 3rem;
  }
  .gather-feature-grid :is(#group, #booking) .gather-scene {
    position: absolute;
    inset: .5rem 0;
    z-index: -1;
    aspect-ratio: auto;
  }
  .gather-feature-grid :is(#group, #booking) .gather-scene img {
    object-fit: cover;
    object-position: center bottom;
  }
  .gather-feature-grid :is(#group, #booking) .gather-scene::after {
    content: "";
    background: linear-gradient(to bottom, var(--bg) 4%, color-mix(in srgb, var(--bg) 91%, transparent) 56%, color-mix(in srgb, var(--bg) 28%, transparent) 100%);
  }
  #suggestions .gather-feature-visual { width: 100%; }
  #suggestions .album-wall {
    grid-template-columns: none;
    grid-auto-flow: column;
    grid-auto-columns: 82%;
    gap: .65rem;
    min-height: 0;
    padding: .2rem .2rem .5rem;
    overflow-x: auto;
    overscroll-behavior-inline: contain;
    scroll-snap-type: x mandatory;
    scrollbar-width: thin;
  }
  #suggestions .album-tile {
    height: auto;
    min-height: 0;
    background: var(--surface);
    margin: 0;
    transform: none;
    scroll-snap-align: start;
  }
  #suggestions .album-tile img {
    display: block;
    height: clamp(152px, 55vw, 230px);
    object-fit: contain;
    background: var(--bg-soft);
    transform: none;
    filter: none;
  }
  #suggestions .album-tile::after { content: none; }
  #suggestions .album-tile figcaption {
    position: static;
    padding: .45rem .6rem;
    color: var(--ink);
  }
  #settlement .hero-actions { width: 100%; }
  #settlement .hero-actions .btn { width: 100%; min-height: 44px; }

  .gather-footer-main { gap: 1rem; padding-block: 1.75rem; }
  .gather-footer-links a, .gather-footer-bottom a { min-height: 44px; }
  .gather-footer-bottom { gap: .4rem .85rem; padding-block: .55rem max(.55rem, env(safe-area-inset-bottom)); }
}
@media (max-width: 679px) and (max-height: 710px) {
  .trailsnap-home .gathering-hero { padding-block: 4rem .65rem; }
  .trailsnap-home .gathering-hero .hero-inner { gap: .55rem; }
  .gathering-hero .hero-title { font-size: clamp(1.32rem, 5.5vw, 1.65rem); line-height: 1.35; }
  .gathering-hero .hero-lead { font-size: .88rem; line-height: 1.6; }
  .gathering-hero .hero-actions { margin-block-start: .6rem; }
  .gathering-hero .window-chrome { min-height: 1.75rem; height: 1.75rem; }
  .gathering-hero .gathering-preview { padding: .5rem .65rem; }
  .gathering-hero .gather-option { font-size: .88rem; }
  .gathering-hero .gather-option p, .gathering-hero .gather-preview-confirm { font-size: .75rem; }
}
@media (max-width: 900px) {
  .gather-feature-grid #estimate {
    grid-template-columns: minmax(0, 1fr);
    align-content: center;
  }
  #estimate :is(.gather-feature-copy, .gather-feature-visual) { grid-area: auto; }
  #estimate .gather-feature-visual, #settlement .gather-feature-visual {
    width: min(100%, 33rem);
    justify-self: center;
  }
  :is(#estimate, #settlement) .gather-ticket {
    padding: .9rem clamp(.65rem, 3vw, 1.25rem);
    border-color: var(--line-strong);
    border-radius: 14px;
    background: var(--surface);
    transform: none;
  }
  :is(#estimate, #settlement) .gather-ticket::before,
  :is(#estimate, #settlement) .gather-ticket::after {
    background: var(--bg);
    border-color: var(--line-strong);
  }
  .gather-ticket .nt-ticket-head {
    padding-block-end: .65rem;
    border-color: var(--line-strong);
    color: var(--ink);
    font-size: .95rem;
    font-weight: 700;
  }
  .gather-ticket .nt-route {
    display: grid;
    align-items: stretch;
    gap: .35rem;
    margin-block: .7rem;
  }
  .gather-ticket .nt-route > div {
    display: grid;
    place-items: center;
    min-height: 2.5rem;
    padding: .25rem;
    border-radius: 8px;
    background: var(--bg-soft);
    color: var(--ink);
  }
  .gather-ticket .nt-route b { font-size: clamp(.73rem, 2.8vw, .95rem); line-height: 1.6; }
  .gather-ticket .nt-ticket-foot { color: var(--muted); font-size: .8rem; }
}

@media (prefers-reduced-motion: no-preference) {
  .gathering-hero .hero-copy {
    animation: gather-rise .62s var(--ease-out) backwards;
  }
  .gathering-hero .gather-option {
    animation: gather-rise .55s .32s var(--ease-out) backwards;
  }
  .gathering-hero .gather-option + .gather-option { animation-delay: .46s; }
  .gathering-hero .gather-preview-confirm {
    animation: gather-rise .55s .58s var(--ease-out) backwards;
  }
  .gather-in-view .gather-feature-copy {
    animation: gather-rise .6s var(--ease-out) backwards;
  }
  .gather-in-view .gather-search {
    animation: gather-search-open .58s .08s var(--ease-out) backwards;
  }
  .gather-in-view .gather-panel-body .search-field {
    animation: gather-message-in .5s .12s var(--ease-out) backwards;
  }
  .gather-in-view .gather-panel-body .search-field:nth-child(2) { animation-delay: .22s; }
  .gather-in-view .gather-panel-body .search-field:nth-child(3) { animation-delay: .32s; }
  .gather-in-view .gather-scene img {
    animation: gather-photo-in .95s var(--ease-out) backwards;
  }
  .gather-in-view .album-tile {
    --fan-offset: -12px;
    --fan-angle: -5deg;
    animation: gather-photo-fan .72s .1s var(--ease-out) backwards;
  }
  .gather-in-view .tile-1 { --fan-offset: 0px; --fan-angle: 0deg; animation-delay: .19s; }
  .gather-in-view .tile-2 { --fan-offset: 12px; --fan-angle: 5deg; animation-delay: .27s; }
  .gather-in-view .route-demo .route-line {
    animation: gather-draw-route .85s .1s var(--ease-out) backwards;
  }
  .gather-in-view .gather-ticket {
    animation: gather-ticket-stamp .68s .12s var(--ease-out) backwards;
  }
  .gather-in-view .route-demo circle {
    transform-box: fill-box;
    transform-origin: center;
    animation: gather-route-point .65s .24s var(--ease-out) backwards;
  }
  .gather-in-view .route-demo circle:nth-of-type(2) { animation-delay: .36s; }
  .gather-in-view .route-demo circle:nth-of-type(3) { animation-delay: .48s; }
  .gather-in-view .gather-ticket .nt-route > div {
    animation: gather-rise .45s .24s var(--ease-out) backwards;
  }
  .gather-in-view .gather-ticket .nt-route > div:nth-child(2) { animation-delay: .33s; }
  .gather-in-view .gather-ticket .nt-route > div:nth-child(3) { animation-delay: .42s; }
  .gathering-home .btn { transition: background-color .2s, box-shadow .2s, scale .18s; }
  .gathering-home .btn:active { scale: .96; }
  .gathering-home .theme-toggle:active { scale: .9; }
  .gathering-home .btn span { display: inline-block; transition: translate .26s var(--ease-out); }
  .gathering-home .btn:active span { translate: -5px 0; }
}

.gather-scroll-progress { display: none; }
@supports (animation-timeline: scroll(root block)) {
  @media (prefers-reduced-motion: no-preference) {
    .gather-scroll-progress {
      display: block;
      position: fixed;
      inset: 0 0 auto;
      height: 3px;
      z-index: 100;
      pointer-events: none;
      background: linear-gradient(to left, var(--accent), var(--teal));
      transform-origin: right;
      animation: gather-scroll-fill linear both;
      animation-timeline: scroll(root block);
    }
  }
}

@media (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference) {
  .gathering-home .album-tile {
    transition: translate .36s var(--ease-out), box-shadow .36s var(--ease-out);
  }
  .gathering-home .album-tile:hover {
    translate: 0 -7px;
    box-shadow: var(--shadow-soft);
  }
  .gathering-home .gather-ticket { transition: translate .3s var(--ease-out); }
  .gathering-home .gather-ticket:hover { translate: 0 -5px; }
  .gathering-home .btn:hover span { translate: -5px 0; }
  .gathering-home .gather-footer-links a::after { transition: translate .24s var(--ease-out); }
  .gathering-home .gather-footer-links a:hover::after { translate: -4px 0; }
}

@keyframes gather-rise {
  from { opacity: .45; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes gather-photo-in {
  from { opacity: .6; scale: 1.035; }
  to { opacity: 1; scale: 1; }
}
@keyframes gather-route-point {
  from { opacity: .4; scale: .6; }
  60% { opacity: 1; scale: 1.25; }
  to { opacity: 1; scale: 1; }
}
@keyframes gather-search-open {
  from { opacity: .6; clip-path: inset(0 0 0 19% round 18px); }
  to { opacity: 1; clip-path: inset(0 round 18px); }
}
@keyframes gather-message-in {
  from { opacity: .45; translate: 14px 0; }
  to { opacity: 1; translate: 0; }
}
@keyframes gather-photo-fan {
  from { opacity: .55; translate: var(--fan-offset) 10px; rotate: var(--fan-angle); scale: .94; }
  to { opacity: 1; translate: 0; rotate: 0deg; scale: 1; }
}
@keyframes gather-draw-route {
  from { stroke-dasharray: 1; stroke-dashoffset: 1; }
  to { stroke-dasharray: 1; stroke-dashoffset: 0; }
}
@keyframes gather-ticket-stamp {
  from { opacity: .6; scale: 1.045; rotate: 2deg; }
  55% { opacity: 1; scale: .985; rotate: -.6deg; }
  to { opacity: 1; scale: 1; rotate: 0deg; }
}
@keyframes gather-scroll-fill {
  from { scale: 0 1; }
  to { scale: 1 1; }
}
@media (prefers-reduced-motion: reduce) {
  .gathering-home .route-demo .route-line { animation: none; }
}
@media (max-width: 360px) and (max-height: 710px) {
  .trailsnap-home .gathering-hero { padding-block-start: 4.6rem; }
}
.gather-phrase { white-space: nowrap; }
.gathering-home .nav-actions { gap: .45rem; }
.gather-nav-login { display: inline-flex; align-items: center; min-height: 44px; padding-inline: .5rem; white-space: nowrap; }
.gather-nav-login:hover { color: var(--accent); }
</style>
