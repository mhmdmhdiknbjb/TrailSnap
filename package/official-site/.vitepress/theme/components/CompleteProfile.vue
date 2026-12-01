<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from 'vue'
import { SlidersHorizontal, UserRound } from 'lucide-vue-next'
import PlannerWorkspace from './PlannerWorkspace.vue'
import {
  activities, moods as moodChoices, plannerDestination, plannerFlowUrl, requestPlannerProfile,
} from '../plannerProfile'
import type { Activity, Mood, PlannerProfile } from '../plannerProfile'
import '../landing/home.css'

const props = defineProps<{ editing?: boolean }>()
const step = ref(1)
const heading = ref<HTMLHeadingElement>()
const displayName = ref('')
const city = ref('')
const interests = ref<Activity[]>([])
const favorites = ref<Activity[]>([])
const moods = ref<Mood[]>([])
const avoided = ref<Activity[]>([])
const budget = ref('')
const loading = ref(true)
const ready = ref(false)
const saving = ref(false)
const error = ref('')
const success = ref('')
const favoriteChoices = computed(() => activities.filter(([id]) => interests.value.includes(id)))
let token = ''
let next = '/dashboard'
let savedProfile: PlannerProfile | undefined

async function loadProfile() {
  error.value = ''
  loading.value = true
  next = plannerDestination(new URLSearchParams(location.search).get('redirect'))
  const destination = props.editing ? '/profile' : next
  token = localStorage.getItem('user_token') || ''
  if (!token) {
    location.replace(plannerFlowUrl('/login', destination))
    return
  }

  try {
    const { status, profile } = await requestPlannerProfile(token)
    if (status === 401 || status === 403) {
      localStorage.removeItem('user_token')
      location.replace(plannerFlowUrl('/login', destination))
      return
    }
    if (!profile) throw new Error('Missing profile')
    if (props.editing && !profile.completed) {
      location.replace(plannerFlowUrl('/complete-profile', destination))
      return
    }
    if (!props.editing && profile.completed) {
      location.replace(next)
      return
    }
    reflectProfile(profile)
    ready.value = true
  } catch {
    error.value = 'دریافت اطلاعات پروفایل انجام نشد. دوباره تلاش کنید.'
  } finally {
    loading.value = false
  }
}

function reflectProfile(profile: PlannerProfile) {
  savedProfile = profile
  displayName.value = profile.display_name
  city.value = profile.city
  interests.value = [...profile.interests]
  favorites.value = [...profile.favorite_activities]
  moods.value = [...profile.moods]
  avoided.value = [...profile.avoided_activities]
  budget.value = profile.typical_budget_toman?.toLocaleString('fa-IR', { useGrouping: false }) ?? ''
}

function toggleActivity(id: Activity, selected: boolean, list: 'interests' | 'avoided') {
  if (list === 'interests') {
    interests.value = selected ? [...interests.value, id] : interests.value.filter(value => value !== id)
    if (selected) avoided.value = avoided.value.filter(value => value !== id)
  } else {
    avoided.value = selected ? [...avoided.value, id] : avoided.value.filter(value => value !== id)
    if (selected) interests.value = interests.value.filter(value => value !== id)
  }
  favorites.value = favorites.value.filter(value => interests.value.includes(value))
}

async function changeStep(target: 1 | 2) {
  error.value = ''
  success.value = ''
  if (target === 2 && !displayName.value.trim()) {
    error.value = 'اسم نمایشی رو وارد کنید.'
    return
  }
  step.value = target
  await nextTick()
  heading.value?.focus({ preventScroll: true })
  heading.value?.scrollIntoView({ block: props.editing ? 'nearest' : 'center' })
}

function readBudget(value: string) {
  const digits = value.trim()
    .replace(/[۰-۹]/g, digit => String(digit.charCodeAt(0) - 0x06f0))
    .replace(/[٠-٩]/g, digit => String(digit.charCodeAt(0) - 0x0660))
  if (!digits) return null
  return /^\d+$/.test(digits) && Number.isSafeInteger(Number(digits)) ? Number(digits) : NaN
}

async function saveProfile(skipPreferences = false) {
  if (saving.value || !ready.value || !savedProfile) return
  if (!displayName.value.trim()) {
    await changeStep(1)
    error.value = 'اسم نمایشی رو وارد کنید.'
    return
  }

  const preferences = skipPreferences ? savedProfile : {
    interests: interests.value,
    favorite_activities: favorites.value,
    moods: moods.value,
    avoided_activities: avoided.value,
    typical_budget_toman: readBudget(budget.value),
  }
  success.value = ''
  if (Number.isNaN(preferences.typical_budget_toman)) {
    error.value = 'بودجه رو به تومان و با عدد صحیح نامنفی وارد کنید.'
    return
  }

  saving.value = true
  error.value = ''
  try {
    const { profile } = await requestPlannerProfile(token, {
      display_name: displayName.value.trim(),
      city: city.value.trim(),
      interests: preferences.interests,
      favorite_activities: preferences.favorite_activities,
      moods: preferences.moods,
      avoided_activities: preferences.avoided_activities,
      typical_budget_toman: preferences.typical_budget_toman,
    })
    if (!profile?.completed) throw new Error('Profile not saved')
    if (props.editing) {
      reflectProfile(profile)
      success.value = 'ترجیحاتتون ذخیره شد.'
    } else {
      location.replace(next)
    }
  } catch {
    error.value = 'ذخیرهٔ پروفایل انجام نشد. اطلاعاتتون همین‌جاست. دوباره تلاش کنید.'
  } finally {
    saving.value = false
  }
}

onMounted(loadProfile)
</script>

<template>
  <component :is="editing ? PlannerWorkspace : 'main'" :class="editing ? undefined : 'trailsnap-home profile-page'" :page="editing ? 'profile' : undefined" dir="rtl" lang="fa">
    <header v-if="editing" class="console-page-heading">
      <div>
        <h1>پروفایل</h1>
        <p>اطلاعات حساب و سلیقهٔ بیرون رفتنت رو مدیریت کن.</p>
      </div>
    </header>
    <div :class="editing ? 'console-profile-layout' : undefined">
      <nav v-if="editing" class="console-profile-nav planner-panel" aria-label="بخش‌های پروفایل">
        <div v-if="ready" class="console-profile-person">
          <span class="console-profile-avatar" aria-hidden="true">{{ displayName.trim()[0] || '•' }}</span>
          <strong>{{ displayName }}</strong>
        </div>
        <button type="button" :aria-current="step === 1 ? 'true' : undefined" :disabled="saving || !ready" @click="changeStep(1)">
          <UserRound :size="17" aria-hidden="true" /> اسم و شهر
        </button>
        <button type="button" :aria-current="step === 2 ? 'true' : undefined" :disabled="saving || !ready" @click="changeStep(2)">
          <SlidersHorizontal :size="17" aria-hidden="true" /> سلیقهٔ بیرون رفتن
        </button>
      </nav>
    <section class="profile-card" :class="{ 'console-profile-card planner-panel': editing }" aria-labelledby="profile-title">
      <a v-if="!editing" class="profile-brand" href="/">✦ دورهمی‌یار</a>
      <ol v-if="!editing" class="profile-steps" aria-label="مراحل پروفایل">
        <li :aria-current="step === 1 ? 'step' : undefined"><span>۱</span> اسم و شهر</li>
        <li :aria-current="step === 2 ? 'step' : undefined"><span>۲</span> سلیقهٔ بیرون رفتن</li>
      </ol>
      <component :is="editing ? 'h2' : 'h1'" id="profile-title" ref="heading" tabindex="-1">{{ step === 1 ? 'اسم و شهر' : 'معمولاً چه جور برنامه‌ای دوست داری؟' }}</component>
      <p v-if="step === 2" class="profile-intro">با سلیقه‌ات آشنا می‌شیم تا پیشنهادهای بیرون رفتن بیشتر بهت بخوره. برای هر برنامه هم می‌تونی جداگانه نظرت رو بگی.</p>
      <p v-if="loading" role="status">در حال دریافت پروفایل…</p>
      <template v-else-if="!ready">
        <p v-if="error" role="alert">{{ error }}</p>
        <button class="btn btn-ghost" type="button" @click="loadProfile">تلاش دوباره</button>
      </template>
      <form v-else class="profile-form" novalidate @submit.prevent="step === 1 ? changeStep(2) : saveProfile()">
        <template v-if="step === 1">
          <label for="profile-name">دوستات با چه اسمی می‌شناسنت؟</label>
          <input id="profile-name" v-model="displayName" autocomplete="nickname" maxlength="80" required>
          <label for="profile-city">معمولاً توی کدوم شهر بیرون می‌ری؟ <small>اختیاری</small></label>
          <input id="profile-city" v-model="city" autocomplete="address-level2" maxlength="80">
        </template>
        <template v-else>
          <fieldset :disabled="saving">
            <legend>چه کارهایی رو برای بیرون رفتن دوست داری؟ <small>اختیاری</small></legend>
            <div class="profile-choices">
              <label v-for="[id, label] in activities" :key="id" class="profile-choice">
                <input type="checkbox" :checked="interests.includes(id)" @change="toggleActivity(id, ($event.target as HTMLInputElement).checked, 'interests')">
                <span>{{ label }}</span>
              </label>
            </div>
          </fieldset>
          <fieldset v-if="favoriteChoices.length" :disabled="saving">
            <legend>از بین انتخاب‌هات، کدوما رو بیشتر دوست داری؟ <small>اختیاری، تا ۳ مورد</small></legend>
            <div class="profile-choices">
              <label v-for="[id, label] in favoriteChoices" :key="id" class="profile-choice">
                <input v-model="favorites" type="checkbox" :value="id" :disabled="favorites.length >= 3 && !favorites.includes(id)">
                <span>{{ label }}</span>
              </label>
            </div>
          </fieldset>
          <fieldset :disabled="saving">
            <legend>چه جور فضایی بهت می‌چسبه؟ <small>اختیاری</small></legend>
            <div class="profile-choices">
              <label v-for="[id, label] in moodChoices" :key="id" class="profile-choice">
                <input v-model="moods" type="checkbox" :value="id">
                <span>{{ label }}</span>
              </label>
            </div>
          </fieldset>
          <fieldset :disabled="saving">
            <legend>چه فعالیت‌هایی رو دوست نداری توی پیشنهادها ببینی؟ <small>اختیاری</small></legend>
            <div class="profile-choices">
              <label v-for="[id, label] in activities" :key="id" class="profile-choice">
                <input type="checkbox" :checked="avoided.includes(id)" @change="toggleActivity(id, ($event.target as HTMLInputElement).checked, 'avoided')">
                <span>{{ label }}</span>
              </label>
            </div>
          </fieldset>
          <label for="profile-budget">برای یه برنامهٔ معمولی، حدوداً چقدر می‌خوای خرج کنی؟ <small>اختیاری</small></label>
          <input id="profile-budget" v-model="budget" type="text" inputmode="numeric" aria-describedby="profile-budget-hint" :disabled="saving">
          <p id="profile-budget-hint" class="profile-hint">به تومان برای هر نفر. ۰ یعنی برنامهٔ رایگان.</p>
        </template>
        <p v-if="error" class="profile-error" role="alert">{{ error }}</p>
        <p v-if="success" role="status">{{ success }}</p>
        <div class="profile-actions">
          <button class="btn btn-primary" type="submit" :disabled="saving">{{ saving ? 'در حال ذخیره…' : step === 1 ? 'ادامه' : editing ? 'ذخیرهٔ تغییرات' : 'ذخیره و ادامه' }}</button>
          <template v-if="step === 2">
            <button v-if="!editing" class="btn btn-ghost" type="button" :disabled="saving" @click="saveProfile(true)">بعداً تکمیل می‌کنم</button>
            <button class="btn btn-ghost" type="button" :disabled="saving" @click="changeStep(1)">مرحلهٔ قبل</button>
          </template>
        </div>
      </form>
    </section>
    </div>
  </component>
</template>

<style scoped>
.profile-page {
  --sans: Estedad, Vazirmatn, Tahoma, sans-serif;
  min-height: 100svh;
  display: grid;
  place-items: center;
  padding: clamp(1rem, 5vw, 3rem);
  background: radial-gradient(ellipse at 90% 15%, rgba(var(--accent-rgb), .14), transparent 55%), var(--bg);
}
@font-face {
  font-family: Estedad;
  src: url('/fonts/Estedad-variable.woff2') format('woff2');
  font-weight: 100 900;
  font-display: swap;
}
.profile-card {
  width: min(100%, 38rem);
  padding: clamp(1rem, 5vw, 2.5rem);
  border: 1px solid var(--line-strong);
  border-radius: 24px;
  background: var(--surface);
  box-shadow: var(--shadow-soft);
}
.profile-brand { color: var(--accent); font-weight: 700; }
.profile-actions { display: flex; flex-wrap: wrap; align-items: center; gap: .65rem; }
.profile-actions { margin-block-start: .65rem; }
.profile-steps { display: flex; flex-wrap: wrap; gap: .5rem 1rem; padding: 0; margin: 1.15rem 0 0; list-style: none; color: var(--muted); font-size: .85rem; }
.profile-steps li { display: inline-flex; align-items: center; gap: .35rem; }
.profile-steps li span { display: grid; place-items: center; width: 1.5rem; height: 1.5rem; border: 1px solid var(--line-strong); border-radius: 50%; }
.profile-steps [aria-current] { color: var(--accent); font-weight: 750; }
.profile-steps [aria-current] span { border-color: currentColor; }
.profile-card h1 { margin-block: 1rem .5rem; font-size: clamp(1.3rem, 4vw, 2rem); font-weight: 750; text-wrap: balance; }
.console-profile-card { width: 100%; border-color: var(--line); border-radius: .85rem; box-shadow: none; }
.console-profile-card #profile-title { margin: 0 0 .45rem; }
.console-profile-card .profile-form { margin-block-start: 1.15rem; }
.console-profile-card .profile-form > input { max-width: 32rem; }
.console-profile-card .profile-actions { margin-block-start: 1rem; padding-block-start: 1rem; border-block-start: 1px solid var(--line); }
.console-profile-card .profile-choice { border-radius: .55rem; background: var(--surface); }
.console-profile-card .profile-choice:has(:checked) { background: var(--console-tint); }
.profile-intro { margin-block-end: 1.5rem; color: var(--muted); line-height: 1.85; }
.profile-form { display: grid; gap: .65rem; }
.profile-form > label, .profile-form legend { font-weight: 650; }
.profile-form small { color: var(--muted); font-weight: 400; margin-inline-start: .25rem; }
.profile-form > input {
  width: 100%;
  min-height: 46px;
  margin-block-end: .45rem;
  padding-inline: .75rem;
  border: 1px solid var(--line-strong);
  border-radius: 10px;
  background: var(--bg);
  color: var(--ink);
  font: inherit;
}
.profile-form fieldset { min-width: 0; border: 0; padding: 0; }
.profile-choices { display: flex; flex-wrap: wrap; gap: .45rem; margin-block: .55rem .85rem; }
.profile-choice {
  display: inline-flex;
  align-items: center;
  gap: .4rem;
  min-height: 44px;
  padding-inline: .65rem;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  cursor: pointer;
}
.profile-choice:has(:checked) { border-color: var(--accent); background: rgba(var(--accent-rgb), .13); }
.profile-choice:has(:disabled) { opacity: .58; cursor: default; }
.profile-choice input { accent-color: var(--accent); }
.console-profile-card .profile-choice input { width: 1rem; height: 1rem; margin: 0; flex: none; }
.profile-form .btn { min-height: 46px; }
.profile-hint { color: var(--muted); font-size: .85rem; }
.profile-error { border-inline-start: 2px solid var(--accent); padding-inline-start: .65rem; }
.profile-card :is(a, button, input):focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
@media (max-width: 420px) {
  .profile-actions .btn { width: 100%; }
}
</style>
