<script setup lang="ts">
import { onMounted, ref } from 'vue'
import PlannerWorkspace from './PlannerWorkspace.vue'
import { PlannerRequestError, plannerRequest, requirePlannerProfile } from '../plannerDashboard'

const groupName = ref('')
const loading = ref(true)
const invalid = ref(false)
const joining = ref(false)
const error = ref('')
let path = ''

async function load() {
  const token = new URLSearchParams(location.search).get('token')
  loading.value = true
  invalid.value = false
  error.value = ''
  try {
    if (!token || !/^[A-Za-z0-9_-]{43}$/.test(token)) {
      invalid.value = true
      return
    }
    path = '/invite-link?token=' + encodeURIComponent(token)
    const preview = await plannerRequest<{group_name: string}>(path, 'GET', undefined, false)
    groupName.value = preview.group_name
  } catch (reason) {
    if (reason instanceof PlannerRequestError && reason.status === 404) invalid.value = true
    else error.value = 'اطلاعات دعوت دریافت نشد. دوباره تلاش کن.'
  } finally {
    loading.value = false
  }
}

async function join() {
  if (joining.value) return
  joining.value = true
  error.value = ''
  try {
    if (!(await requirePlannerProfile())) return
    await plannerRequest(path, 'POST')
    location.assign('/dashboard')
  } catch (reason) {
    if (reason instanceof PlannerRequestError && reason.status === 404) invalid.value = true
    else error.value = 'عضویت ثبت نشد. دوباره تلاش کن.'
  } finally {
    joining.value = false
  }
}

onMounted(load)
</script>

<template>
  <PlannerWorkspace>
    <section class="planner-panel planner-single">
      <h1>دعوت به گروه</h1>
      <p v-if="loading" role="status">در حال دریافت دعوت…</p>
      <p v-else-if="invalid" class="planner-error" role="alert">این لینک دعوت معتبر نیست.</p>
      <template v-else-if="groupName">
        <p>به گروه <strong>«{{ groupName }}»</strong> دعوت شدی.</p>
        <p>با عضویت در گروه می‌تونی برای برنامه‌های این جمع نظر بدی. حضور در هر برنامه جداگانه مشخص می‌شه.</p>
        <button class="btn btn-primary" type="button" :disabled="joining" @click="join">{{ joining ? 'در حال بررسی…' : 'عضویت در گروه' }}</button>
      </template>
      <p v-if="error" class="planner-error" role="alert">{{ error }}</p>
      <button v-if="error && !groupName" class="btn btn-ghost" type="button" @click="load">تلاش دوباره</button>
    </section>
  </PlannerWorkspace>
</template>
