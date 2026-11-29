<script setup lang="ts">
import { computed } from 'vue'
import { useData } from 'vitepress'
import '../landing/home.css'

const { isDark } = useData()
const themeLabel = computed(() => isDark.value ? 'تغییر به تم روشن' : 'تغییر به تم تیره')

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
    title: "گروه رو بسازید و لینک دعوت رو بفرستید",
    paragraphs: [
      "برای قرار تازه از یک گروه قبلی استفاده کنید یا گروه جدید بسازید و لینک دعوتش رو بفرستید. برگزارکننده می‌بینه چه کسانی به گروه پیوستن و پاسخ چه کسانی هنوز ثبت نشده.",
      "هر عضو ساعت آزاد، محدودهٔ رفت‌وآمد، بودجه و فعالیت‌های دلخواهش رو برای همون قرار مشخص می‌کنه. علایق ذخیره‌شده در پروفایل هم می‌تونن نقطهٔ شروع باشن و برای هر قرار قابل تغییرن.",
    ],
  },
  {
    id: 'preferences',
    icon: '◇',
    title: "شرایط قطعی و سلیقهٔ اعضا جدا در نظر گرفته می‌شن",
    paragraphs: [
      "ساعت آزاد و سقف بودجهٔ قطعی مشخص می‌کنن چه گزینه‌هایی در عمل شدنی‌ان. علایق اعضا هم مشخص می‌کنن ایجنت کدوم پیشنهادهای شدنی رو بالاتر نشون بده.",
      "اگر گزینه‌ای با شرایط همه جور درنیاد، ایجنت مشخص می‌کنه اختلاف مربوط به زمان، هزینه یا محدودهٔ رفت‌وآمده تا گروه قبل از انتخاب ازش خبر داشته باشه.",
    ],
  },
  {
    id: 'suggestions',
    icon: '✦',
    title: "مکان و زمان‌بندی رو بسپارید به ایجنت",
    paragraphs: [
      "لازم نیست از قبل مقصد یا نوع فعالیتی انتخاب کرده باشید. ایجنت گزینه‌های مناسب رو پیدا می‌کنه و ساعت کاری، قیمت و رفت‌وآمد رو تا جایی که اطلاعات در دسترس باشه در نظر می‌گیره.",
      "هر پیشنهاد فعالیت‌ها، نام مکان‌ها، ساعت شروع و مدت تقریبی رو مشخص می‌کنه. اگر پیشنهاد چند توقف داشته باشه، ترتیب، ساعت هر بخش و زمان تقریبی بین مکان‌ها هم معلومه. ایجنت دلیل مناسب بودن هر گزینه رو برای جمع توضیح می‌ده.",
    ],
  },
  {
    id: 'estimate',
    icon: '≈',
    title: "قبل از رأی دادن، برآورد هزینهٔ هر نفر رو ببینید",
    paragraphs: [
      "کنار هر پیشنهاد، هزینهٔ تقریبی هر نفر نمایش داده می‌شه. اگر اطلاعات کافی باشه، می‌تونید ببینید چه بخشی از این عدد مربوط به ورودی، خوراکی یا رفت‌وآمده.",
      "گروه می‌تونه گزینه‌ها رو با سقف بودجهٔ اعضا مقایسه کنه. قیمت‌های نامطمئن با عنوان برآورد مشخص می‌شن و هر ناسازگاری با بودجه یا ساعت آزاد اعضا پیش از انتخاب دیده می‌شه.",
    ],
  },
  {
    id: 'voting',
    icon: '✓',
    title: "اعضا رأی می‌دن و برگزارکننده انتخاب می‌کنه",
    paragraphs: [
      "اعضا پیشنهادها رو در وب‌اپ می‌بینن و به گزینهٔ دلخواهشون رأی می‌دن. زمان‌بندی، دلیل پیشنهاد و برآورد هزینه به گروه کمک می‌کنه انتخابش رو با شرایط اعضا بسنجه.",
      "برگزارکننده نتیجهٔ رأی‌گیری رو می‌بینه و برنامهٔ منتخب رو برای رزرو تأیید می‌کنه.",
    ],
  },
  {
    id: 'booking',
    icon: '◷',
    title: "ایجنت خودش ظرفیت رو بررسی و رزرو رو ثبت می‌کنه",
    paragraphs: [
      "در مکان‌های پشتیبانی‌شده، ایجنت ظرفیت رو برای تعداد اعضا بررسی می‌کنه و در بازهٔ زمانی و سقف هزینهٔ تأییدشده رزرو رو ثبت می‌کنه. اگر برنامه چند بخش قابل رزرو داشته باشه، وضعیت هر بخش جدا توی صفحهٔ برنامه دیده می‌شه.",
      "اگر ساعت انتخابی پر باشه، ایجنت ساعت‌های نزدیک رو در بازهٔ مجاز بررسی می‌کنه. برای تغییر مکان، خروج از بازه یا عبور از سقف هزینه، اول از برگزارکننده تأیید می‌گیره.",
    ],
  },
  {
    id: 'telegram',
    icon: '↗',
    title: "تأییدیه توی وب‌اپ، جزئیات قرار توی تلگرام",
    paragraphs: [
      "بعد از دریافت تأییدیه، جزئیات رزرو در صفحهٔ برنامه ثبت می‌شن. اگر سرویس رزرو کد پیگیری ارائه بده، همون‌جا نمایش داده می‌شه.",
      "بعد از قطعی شدن برنامه، ایجنت زمان، مکان، لینک نقشه و جزئیات لازم رو در گروه تلگرامِ متصل می‌فرسته تا همه به اطلاعات یکسان دسترسی داشته باشن.",
    ],
  },
  {
    id: 'assistant',
    icon: '↔',
    title: "روز قرار، جواب سؤال‌ها توی دسترسه",
    paragraphs: [
      "هر عضو می‌تونه دربارهٔ ساعت شروع، محل قرار، توقف بعدی، لینک نقشه یا وضعیت رزرو از دستیار متنی بپرسه.",
      "دستیار از اطلاعات و آخرین تغییرات همون برنامه استفاده می‌کنه تا جوابش با قرار فعلی گروه هماهنگ باشه.",
    ],
  },
  {
    id: 'changes',
    icon: '↻',
    title: "اگر زمان‌بندی عوض شد، وضعیت رزرو معلوم می‌مونه",
    paragraphs: [
      "اگر کسی دیر برسه یا زمان‌بندی تغییر کنه، دستیار اثرش رو روی توقف‌های بعدی و رزرو توضیح می‌ده و زمان‌بندی تازه پیشنهاد می‌کنه.",
      "بعد از تأیید برگزارکننده، ایجنت جزئیات رو به‌روز می‌کنه و تغییر رو در تلگرام خبر می‌ده. اگر هماهنگی دوباره با محل رزرو لازم باشه، وضعیت در صفحهٔ برنامه مشخصه.",
    ],
  },
  {
    id: 'settlement',
    icon: '÷',
    title: "دنگ هر نفر از روی خرج واقعی حساب می‌شه",
    paragraphs: [
      "اعضا مبلغ واقعی هر خرج، اسم پرداخت‌کننده و کسانی رو که در اون هزینه شریک بودن ثبت می‌کنن. وب‌اپ خرج رو بین همون افراد تقسیم می‌کنه، پرداخت‌های قبلی رو در نظر می‌گیره و نشون می‌ده هر نفر چقدر و بابت چه هزینه‌ای به چه کسی بدهکاره.",
      "برآورد پیش از قرار برای مقایسهٔ پیشنهادهاست. دنگ بعد از قرار بر اساس مبلغ‌هایی حساب می‌شه که اعضا واقعاً پرداخت و ثبت کرده‌اند.",
    ],
  },
]

const widgetLabels: Record<string, string[]> = {
  group: ['لینک دعوت', 'عضویت در گروه', 'ثبت نظر'],
  preferences: ['ساعت آزاد', 'سقف بودجه', 'علایق اعضا'],
  estimate: ['ورودی', 'خوراکی', 'رفت‌وآمد'],
  voting: ['پیشنهادها', 'رأی اعضا', 'انتخاب برگزارکننده'],
  telegram: ['زمان و مکان', 'لینک نقشه', 'جزئیات رزرو'],
  assistant: ['ساعت شروع', 'محل قرار', 'وضعیت رزرو'],
  changes: ['زمان پیشنهادی', 'تأیید برگزارکننده', 'وضعیت رزرو'],
  settlement: ['خرج ثبت‌شده', 'سهم افراد', 'مبلغ تسویه'],
}

const sectionPhotos: Record<string, string> = {
  group: '/iran/naderi.jpg',
  booking: '/iran/book-fair.jpg',
  assistant: '/iran/iranshahr.jpg',
  settlement: '/iran/cafe-team.jpg',
}

const featurePhotos = [
  { src: '/iran/naderi.jpg', label: 'کافه نادری' },
  { src: '/iran/iranshahr.jpg', label: 'خیابان ایرانشهر' },
  { src: '/iran/book-fair.jpg', label: 'نمایشگاه کتاب تهران' },
]
</script>

<template>
  <div class="trailsnap-home gathering-home" lang="fa" dir="rtl">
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
          <button class="theme-toggle" type="button" :aria-pressed="isDark" :aria-label="themeLabel" :title="themeLabel" @click="isDark = !isDark">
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
            <p class="eyebrow"><span class="pulse"></span>امروز با این جمع چه کار کنیم؟</p>
            <h1 id="gathering-title" class="hero-title">امروز کجا بریم؟ پیشنهادش با ایجنت، <span class="title-accent">انتخابش با شما</span></h1>
            <p class="hero-lead">این وب‌اپ یک ایجنت هوش مصنوعی برای برنامه‌ریزی بیرون رفتن گروهیه. می‌تونید فقط مشخص کنید چه روزی می‌خواید بیرون برید و چه کسانی همراهتون هستن. ایجنت از روی علایق، ساعت‌های آزاد و بودجهٔ اعضا تصمیم می‌گیره چه فعالیت‌هایی ارزش پیشنهاد دادن دارن، براشون مکان پیدا می‌کنه و چند برنامهٔ کامل با ساعت و هزینهٔ تقریبی می‌سازه. هر برنامه می‌تونه یک فعالیت داشته باشه یا چند توقف رو با ترتیب و زمان‌بندی مشخص کنار هم بذاره.</p>
            <p class="gather-hero-detail">اعضا پیشنهادها رو می‌بینن، رأی می‌دن و برگزارکننده گزینهٔ نهایی رو انتخاب می‌کنه. ایجنت برای مکان‌های پشتیبانی‌شده خودش رزرو می‌کنه و جزئیات قطعی رو در تلگرام به گروه خبر می‌ده. روز قرار هم پاسخ‌گوی سؤال‌های اعضاست و در پایان، وب‌اپ دنگ‌ها رو از روی پرداخت‌های واقعی حساب می‌کنه.</p>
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
                  <h2>دورهمی جمعه</h2>
                  <span>۵ نفر</span>
                </div>
                <p class="gather-preview-note">برآورد هزینه برای هر نفر</p>
                <div class="gather-option is-selected">
                  <div><strong>کافه</strong><p>جمعه، ساعت ۸ شب</p></div>
                  <div><strong>۳۵۰٬۰۰۰ تومان</strong><p>گزینهٔ منتخب</p></div>
                </div>
                <div class="gather-option">
                  <div><strong>شام</strong><p>جمعه، ساعت ۸:۳۰ شب</p></div>
                  <div><strong>۴۵۰٬۰۰۰ تومان</strong><p>گزینهٔ دوم</p></div>
                </div>
                <p class="gather-preview-confirm"><span aria-hidden="true">✓</span> تأییدیهٔ نمونه برای میز پنج‌نفرهٔ کافه</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <div id="features" class="gather-section wrap">
        <div class="gather-feature-grid">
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

            <div class="gather-feature-visual" aria-hidden="true">
              <div v-if="feature.id === 'suggestions'" class="album-wall">
                <figure v-for="(photo, i) in featurePhotos" :key="photo.src" class="album-tile" :class="`tile-${i}`">
                  <img :src="photo.src" alt="" loading="lazy"><figcaption><strong>{{ photo.label }}</strong></figcaption>
                </figure>
              </div>

              <div v-else-if="feature.id === 'booking' || feature.id === 'changes'" class="route-demo">
                <svg viewBox="0 0 320 92" preserveAspectRatio="none">
                  <path class="route-line" d="M18 70 C70 70 82 26 150 26 S238 70 302 70" />
                  <circle cx="18" cy="70" r="4" /><circle cx="150" cy="26" r="4" /><circle cx="302" cy="70" r="4" />
                </svg>
                <span class="route-pin pin-a">{{ feature.id === 'booking' ? 'اعلام نتیجه' : 'وضعیت رزرو' }}</span>
                <span class="route-pin pin-b">{{ feature.id === 'booking' ? 'رزرو' : 'تأیید' }}</span>
                <span class="route-pin pin-c">{{ feature.id === 'booking' ? 'ظرفیت' : 'زمان تازه' }}</span>
              </div>

              <div v-else-if="feature.id === 'estimate' || feature.id === 'settlement'" class="nt-ticket gather-ticket">
                <div class="nt-ticket-head">{{ feature.id === 'estimate' ? 'ریز برآورد هزینه' : 'صورت‌حساب گروه' }}</div>
                <div class="nt-route"><div v-for="label in widgetLabels[feature.id]" :key="label"><b>{{ label }}</b></div></div>
                <div class="nt-ticket-foot">{{ feature.id === 'estimate' ? 'قبل از انتخاب' : 'بعد از دورهمی' }}</div>
              </div>

              <div v-else-if="feature.id === 'telegram' || feature.id === 'voting'" class="panel diary-panel">
                <div class="panel-bar"><span class="diary-label"><i></i>{{ feature.id === 'telegram' ? 'گروه تلگرام' : 'رأی‌گیری گروه' }}</span></div>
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
    <footer class="gather-footer">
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
          <figure class="gather-footer-photo" aria-hidden="true">
            <img src="/iran/cafe-team.jpg" alt="" loading="lazy" width="360" height="180">
            <span>✦</span>
          </figure>
        </div>
        <div class="gather-footer-bottom">
          <a href="/iran/credits.txt">منابع عکس‌ها</a><small>© {{ new Date().getFullYear().toLocaleString('fa-IR', { useGrouping: false }) }} دورهمی‌یار</small>
          <a href="#gathering-top">بازگشت به بالا <span aria-hidden="true">↑</span></a>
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
.trailsnap-home .gathering-hero .hero-title,
.gather-widget-title,
.gather-preview-head h2 {
  font-family: var(--serif);
  line-height: 1.45;
  font-weight: 750;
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
.gather-preview-head h2 { font-size: clamp(1.25rem, 3vw, 2rem); font-weight: 750; }
.gather-preview-head > span, .gather-preview-note, .gather-option p { color: var(--muted); font-size: .85rem; }
.gather-preview-note { margin: 1rem 0 .45rem; }
.gather-option { padding: .85rem; border: 1px solid var(--line); border-radius: 12px; margin-bottom: .6rem; background: var(--surface); }
.gather-option.is-selected { border-color: var(--teal); }
.gather-option > div:last-child { text-align: end; }
.gather-preview-confirm { margin-top: 1rem; color: var(--teal); font-weight: 750; }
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
  max-inline-size: 64ch;
  font-size: clamp(.96rem, 1.2vw, 1.1rem);
  line-height: 1.95;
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
.gather-feature-prose { max-inline-size: 65ch; color: var(--muted); font-size: clamp(.95rem, 1.25vw, 1.08rem); line-height: 1.95; text-wrap: pretty; }
.gather-feature-prose p + p { margin-block-start: .65rem; }
.gather-widget-title { font-size: clamp(1.55rem, 2.8vw, 2.65rem); line-height: 1.48; font-weight: 750; text-wrap: balance; }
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
  grid-template-columns: minmax(0, 1.4fr) minmax(8rem, .55fr) minmax(0, 1fr);
  align-items: center;
  gap: clamp(1.4rem, 5vw, 4.5rem);
  padding-block: clamp(2.75rem, 7vw, 5.5rem);
}
.gather-footer-identity .brand { display: inline-flex; }
.gather-footer-identity .brand strong { font-size: clamp(1.5rem, 3vw, 2.3rem); }
.gather-footer-identity .gather-mark {
  background: var(--surface);
  width: 3.2rem;
  height: 3.2rem;
}
.gather-footer-links { display: grid; gap: .65rem; }
.gather-footer-links a {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding-block: .5rem;
  border-block-end: 1px solid var(--line);
  color: var(--ink-soft);
}
.gather-footer-links a::after { content: "←"; color: var(--accent); }
.gather-footer-photo {
  position: relative;
  margin: 0;
  padding: .5rem;
  border: 1px solid var(--line-strong);
  border-radius: 7.5rem 7.5rem 1rem 1rem;
  transform: rotate(-3deg);
  background: var(--surface);
  box-shadow: var(--shadow-soft);
}
.gather-footer-photo img {
  display: block;
  width: 100%;
  height: auto;
  aspect-ratio: 2 / 1;
  object-fit: cover;
  border-radius: inherit;
}
.gather-footer-photo span {
  position: absolute;
  inset-inline-start: -.8rem;
  inset-block-end: .75rem;
  width: 2.4rem;
  aspect-ratio: 1;
  display: grid;
  place-items: center;
  background: var(--surface);
  color: var(--accent);
  border: 1px solid var(--line-strong);
  border-radius: 50%;
}
.gather-footer-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: .75rem;
  border-block-start: 1px solid var(--line);
  padding-block: 1.1rem;
  color: var(--muted);
}
.gather-footer-bottom a { display: inline-flex; align-items: center; gap: .5rem; }
.gather-footer-bottom span {
  display: grid;
  place-items: center;
  width: 2rem;
  aspect-ratio: 1;
  border: 1px solid var(--line-strong);
  border-radius: 50%;
  color: var(--accent);
}
.gather-footer a:hover { color: var(--accent); }
@media (max-width: 760px) {
  .gather-footer-main { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
  .gather-footer-identity { grid-column: 1 / -1; }
  .gather-footer-photo { align-self: end; }
}
</style>
