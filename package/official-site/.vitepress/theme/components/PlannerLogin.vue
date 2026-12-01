<script setup lang="ts">
import { ref } from 'vue'
import LoginCharacters from './LoginCharacters.vue'
import '../landing/home.css'
import { plannerDestination, plannerFlowUrl, requestPlannerProfile } from '../plannerProfile'

const email = ref('')
const password = ref('')
const showPassword = ref(false)
const pending = ref(false)
const error = ref('')
const focusTarget = ref<'username' | 'password' | null>(null)
async function submitAccount() {
  if (pending.value) return
  pending.value = true
  error.value = ''

  try {
    const response = await fetch('/api/auth/planner-session', {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: email.value.trim(), password: password.value }),
    })
    if (response.status === 401) {
      error.value = 'ایمیل یا رمز عبور رو دوباره بررسی کنید.'
      return
    }
    if (response.status === 403) {
      error.value = 'ساخت حساب جدید در حال حاضر غیرفعاله.'
      return
    }
    if (response.status === 422) {
      error.value = 'ایمیل معتبر و برای حساب تازه، رمز حداقل شش‌حرفی وارد کنید.'
      return
    }

    const result = await response.json()
    const token = result.data?.access_token
    if (!response.ok || result.code !== 0 || typeof token !== 'string' || !token) {
      throw new Error('Account API did not return a session')
    }

    const { profile } = await requestPlannerProfile(token)
    if (!profile) throw new Error('Unable to load planner profile')
    localStorage.setItem('user_token', token)
    const next = plannerDestination(new URLSearchParams(window.location.search).get('redirect'))
    window.location.assign(profile.completed ? next : plannerFlowUrl('/complete-profile', next))
  } catch {
    error.value = 'ارتباط با سرویس حساب برقرار نشد. دوباره تلاش کنید.'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <main class="trailsnap-home planner-login" dir="rtl" lang="fa">
    <div class="login-layout">
      <section class="login-panel" dir="rtl" aria-labelledby="login-title">
        <a class="login-brand" href="/"><img src="/logo.svg" alt="" width="40" height="40"> دورهمی‌یار</a>
        <header class="login-heading">
          <h1 id="login-title">به دورهمی‌یار خوش اومدید</h1>
          <p>با ایمیل و رمز عبور ادامه بدید. اگه حساب ندارید، همون‌جا براتون ساخته می‌شه.</p>
        </header>
        <form class="login-form" @submit.prevent="submitAccount">
          <div class="login-field">
            <label for="login-email">ایمیل</label>
            <input id="login-email" v-model="email" name="email" type="email" autocomplete="username" @focus="focusTarget = 'username'" @blur="focusTarget = null" required>
          </div>
          <div class="login-field">
            <label for="login-password">رمز عبور</label>
            <div class="login-password">
              <input id="login-password" v-model="password" :type="showPassword ? 'text' : 'password'" name="password" autocomplete="current-password" @focus="focusTarget = 'password'" @blur="focusTarget = null" required>
              <button type="button" aria-controls="login-password" :aria-pressed="showPassword" @click="showPassword = !showPassword">
                {{ showPassword ? 'پنهان کردن' : 'نمایش' }}
              </button>
            </div>
          </div>
          <p v-if="error" class="login-error" role="alert">{{ error }}</p>
          <button class="btn btn-primary" type="submit" :disabled="pending">{{ pending ? 'در حال بررسی…' : 'ادامه' }}</button>
        </form>
        <a class="login-back" href="/">بازگشت به صفحهٔ اصلی <span aria-hidden="true">←</span></a>
      </section>
      <div class="login-desktop-characters" dir="ltr" aria-hidden="true">
        <LoginCharacters :focus-target="focusTarget" :is-celebrating="false" :is-mocking="Boolean(error)" />
      </div>
    </div>
  </main>
</template>

<style scoped>
.planner-login {
  --sans: Estedad, Vazirmatn, Tahoma, sans-serif;
  display: grid;
  place-items: center;
  min-height: 100svh;
  padding: clamp(1rem, 5vw, 4rem);
  background: radial-gradient(ellipse at 90% 15%, rgba(var(--accent-rgb), .14), transparent 55%), var(--bg);
}
@font-face {
  font-family: Estedad;
  src: url('/fonts/Estedad-variable.woff2') format('woff2');
  font-weight: 100 900;
  font-display: swap;
}
.login-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, .95fr);
  width: min(100%, 56rem);
  overflow: hidden;
  border: 1px solid var(--line-strong);
  border-radius: 24px;
  background: var(--surface);
  box-shadow: var(--shadow-soft);
}
.login-panel { padding: 36px 40px 40px; min-width: 0; }
.login-brand { display: inline-flex; min-height: 44px; align-items: center; color: var(--accent); font-weight: 700; }
.login-panel h1 { margin-block: .8rem 1.5rem; font-size: clamp(1.65rem, 4vw, 2.4rem); font-weight: 750; }
.login-form, .login-field { display: grid; gap: .55rem; }
.login-form { gap: 1rem; }
.login-field label { color: var(--ink-soft); font-weight: 600; }
.login-field input {
  width: 100%;
  min-height: 48px;
  padding: .6rem .8rem;
  border: 1px solid var(--line-strong);
  border-radius: 10px;
  background: var(--bg);
  color: var(--ink);
  font: inherit;
}
.login-password { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: .45rem; }
.login-password button { min-width: 4.5rem; color: var(--accent); }
.login-field input:focus-visible, .planner-login a:focus-visible, .planner-login button:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
.login-form .btn { min-height: 48px; }
.login-error { color: var(--ink); padding: .5rem .75rem; border-inline-start: 2px solid var(--accent); }
.login-back { display: inline-flex; gap: .45rem; align-items: center; min-height: 44px; margin-block-start: .65rem; color: var(--muted); }
.planner-login {
  background: radial-gradient(ellipse at 90% 15%, rgba(var(--accent-rgb), .14), transparent 55%), var(--bg);
}
.login-layout { direction: rtl; display: block; width: min(100%, 480px); }
.login-brand { gap: 10px; color: var(--ink); }
.login-brand img { flex: none; border-radius: 13px; }
.login-heading { margin: 30px 0 28px; }
.login-heading h1 { margin: 0; font-size: 24px; }
.login-heading p { margin-block-start: 8px; color: var(--muted); font-size: 14px; }
.login-form { gap: 18px; }
.login-field input { border-radius: 12px; background: var(--surface); }
.login-form .btn-primary { border-radius: 12px; }
.login-back { display: flex; justify-content: center; color: var(--accent); }
@media (min-width: 1024px) {
  .login-layout { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); width: min(100%, 1152px); min-height: 500px; }
  .login-panel { display: flex; flex-direction: column; justify-content: center; padding: 40px clamp(32px, 4vw, 64px); }
}
@media (max-width: 639px) {
  .planner-login { place-items: start center; padding: 28px 24px 36px; background: var(--surface); }
  .login-layout { border: 0; border-radius: 0; box-shadow: none; }
  .login-panel { padding: 0; }
}
.login-desktop-characters { display: none; }
@media (min-width: 1024px) {
  .login-desktop-characters { display: block; min-width: 0; overflow: hidden; }
  .login-desktop-characters :deep(.bg-gray-200) { background: var(--bg-soft); }
}
</style>
