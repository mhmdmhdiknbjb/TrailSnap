<script setup lang="ts">
import { onMounted, ref } from 'vue'
import PlannerWorkspace from './PlannerWorkspace.vue'
import PlannerGroupForm from './PlannerGroupForm.vue'
import { planDate, planDetailUrl, plannerRequest, PlannerRequestError, planStatus, requirePlannerProfile } from '../plannerDashboard'
import type { Dashboard, Group, Plan } from '../plannerDashboard'

const props = defineProps<{ detail?: boolean }>()
const groups = ref<Group[]>([])
const selected = ref('')
const title = ref('')
const plan = ref<Plan>()
const creatingGroup = ref(false)
const loading = ref(true)
const ready = ref(false)
const missing = ref(false)
const saving = ref(false)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  missing.value = false
  try {
    if (!(await requirePlannerProfile())) return
    const params = new URLSearchParams(location.search)
    if (props.detail) {
      const id = params.get('id')
      if (!id) {
        missing.value = true
        return
      }
      plan.value = await plannerRequest<Plan>('/plans/' + encodeURIComponent(id))
    } else {
      const dashboard = await plannerRequest<Dashboard>('/dashboard')
      groups.value = dashboard.groups
      selected.value = groups.value.find(group => group.id === params.get('group'))?.id ?? ''
    }
    ready.value = true
  } catch (reason) {
    if (props.detail && reason instanceof PlannerRequestError && [404, 422].includes(reason.status)) missing.value = true
    else error.value = 'اطلاعات برنامه دریافت نشد. دوباره تلاش کن.'
  } finally {
    loading.value = false
  }
}

function groupCreated(group: Group) {
  groups.value.unshift(group)
  selected.value = group.id
  creatingGroup.value = false
  error.value = ''
}

async function save() {
  if (saving.value) return
  if (!selected.value) {
    error.value = 'برای شروع یک گروه انتخاب کن یا گروه جدید بساز.'
    return
  }
  saving.value = true
  error.value = ''
  try {
    const created = await plannerRequest<Plan>('/plans', 'POST', { group_id: selected.value, title: title.value.trim() })
    location.assign(planDetailUrl(created))
  } catch {
    error.value = 'پیش‌نویس ذخیره نشد. دوباره تلاش کن.'
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>

<template>
  <PlannerWorkspace>
    <section class="planner-panel planner-single">
      <h1>{{ detail ? plan?.title || 'جزئیات برنامه' : 'ساخت برنامه' }}</h1>
      <p v-if="loading" role="status">در حال بارگذاری…</p>
      <p v-else-if="missing" class="planner-error" role="alert">این برنامه پیدا نشد یا به آن دسترسی نداری.</p>
      <template v-else-if="!ready && error">
        <p class="planner-error" role="alert">{{ error }}</p>
        <button class="btn btn-ghost" type="button" @click="load">تلاش دوباره</button>
      </template>
      <template v-else-if="detail && plan">
        <dl class="planner-plan-facts">
          <div><dt>گروه</dt><dd>{{ plan.group_name }}</dd></div>
          <div><dt>وضعیت</dt><dd>{{ planStatus(plan.status) }}</dd></div>
          <div v-if="plan.scheduled_at"><dt>تاریخ</dt><dd><time :datetime="plan.scheduled_at">{{ planDate(plan.scheduled_at) }}</time></dd></div>
        </dl>
        <p v-if="plan.status === 'draft'">این برنامه به‌صورت پیش‌نویس ذخیره شده. هنوز زمان و مکان قرار تعیین نشده.</p>
        <a class="btn btn-ghost" href="/dashboard">برگشت به داشبورد</a>
      </template>
      <template v-else-if="ready">
        <p>اول مشخص کن با کدوم گروه می‌خوای بیرون بری. برای شروع نیازی به تعیین فعالیت، مکان یا زمان نیست.</p>
        <PlannerGroupForm v-if="creatingGroup" @created="groupCreated" @cancel="creatingGroup = false" />
        <form v-else class="planner-form" novalidate @submit.prevent="save">
          <label for="draft-group">گروه</label>
          <select id="draft-group" v-model="selected" required :disabled="saving">
            <option value="" disabled>{{ groups.length ? 'انتخاب گروه' : 'هنوز گروهی نداری' }}</option>
            <option v-for="group in groups" :key="group.id" :value="group.id">{{ group.name }}</option>
          </select>
          <button type="button" class="btn btn-ghost" :disabled="saving" @click="creatingGroup = true">ساخت گروه جدید</button>
          <label for="draft-title">عنوان برنامه <small>اختیاری</small></label>
          <input id="draft-title" v-model="title" maxlength="80" :disabled="saving">
          <p v-if="error" class="planner-error" role="alert">{{ error }}</p>
          <button class="btn btn-primary" :disabled="saving">{{ saving ? 'در حال ذخیره…' : 'ساخت پیش‌نویس' }}</button>
        </form>
      </template>
    </section>
  </PlannerWorkspace>
</template>
