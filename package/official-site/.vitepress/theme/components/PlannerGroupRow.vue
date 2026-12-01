<script setup lang="ts">
import { ref, useId, watch } from 'vue'
import { planStartUrl, plannerRequest, PlannerRequestError } from '../plannerDashboard'
import type { Group, PublicAccount } from '../plannerDashboard'

const props = defineProps<{ group: Group; expanded: 'members' | 'invite' | null }>()
const emit = defineEmits<{ expand: [panel: 'members' | 'invite' | null] }>()
const fieldId = useId()
const panelId = useId()
const members = ref<PublicAccount[]>([])
const membersLoading = ref(false)
const membersError = ref('')
const username = ref('')
const account = ref<PublicAccount>()
const searchPending = ref(false)
const sending = ref(false)
const accountError = ref('')
const accountNotice = ref('')
const link = ref('')
const linkPending = ref(false)
const linkError = ref('')
const linkNotice = ref('')

function expand(panel: 'members' | 'invite') {
  emit('expand', props.expanded === panel ? null : panel)
}

async function loadMembers() {
  membersLoading.value = true
  membersError.value = ''
  try {
    members.value = await plannerRequest<PublicAccount[]>('/groups/' + props.group.id + '/members')
  } catch {
    membersError.value = 'فهرست اعضا بارگذاری نشد.'
  } finally {
    membersLoading.value = false
  }
}

watch(() => props.expanded, panel => {
  if (panel === 'members') void loadMembers()
}, { immediate: true })

function resetSearch() {
  account.value = undefined
  accountError.value = ''
  accountNotice.value = ''
}

async function search() {
  if (searchPending.value || sending.value) return
  resetSearch()
  if (!username.value.trim()) {
    accountError.value = 'شناسهٔ دوستت رو وارد کن.'
    return
  }
  searchPending.value = true
  try {
    account.value = await plannerRequest<PublicAccount>('/accounts?username=' + encodeURIComponent(username.value.trim()))
  } catch (error) {
    accountError.value = error instanceof PlannerRequestError && error.status === 404
      ? 'حسابی با این شناسه پیدا نشد.'
      : 'جست‌وجو انجام نشد. دوباره تلاش کن.'
  } finally {
    searchPending.value = false
  }
}

async function sendInvitation() {
  if (!account.value || sending.value) return
  sending.value = true
  accountError.value = ''
  accountNotice.value = ''
  try {
    await plannerRequest('/groups/' + props.group.id + '/invitations', 'POST', { username: account.value.username })
    accountNotice.value = 'دعوت برای ' + account.value.display_name + ' فرستاده شد.'
    account.value = undefined
  } catch (error) {
    accountError.value = error instanceof PlannerRequestError && error.status === 409
      ? 'این دوست از قبل عضو گروهه.'
      : 'دعوت فرستاده نشد. دوباره تلاش کن.'
  } finally {
    sending.value = false
  }
}

async function createLink() {
  if (linkPending.value) return
  linkPending.value = true
  linkError.value = ''
  linkNotice.value = ''
  try {
    const result = await plannerRequest<{path: string}>('/groups/' + props.group.id + '/invite-link', 'POST')
    link.value = new URL(result.path, location.origin).href
  } catch {
    linkError.value = 'لینک ساخته نشد. دوباره تلاش کن.'
  } finally {
    linkPending.value = false
  }
}

async function copyLink() {
  try {
    await navigator.clipboard.writeText(link.value)
    linkNotice.value = 'لینک کپی شد.'
  } catch {
    linkNotice.value = 'لینک رو از کادر بالا انتخاب و کپی کن.'
  }
}
</script>

<template>
  <li class="planner-item">
    <div class="planner-item-heading">
      <span class="planner-glyph" aria-hidden="true">{{ group.name[0] }}</span>
      <div>
        <h3>{{ group.name }}</h3>
        <p>{{ group.member_count.toLocaleString('fa-IR') }} عضو</p>
      </div>
    </div>
    <div class="planner-actions">
      <button class="btn btn-ghost" type="button" :aria-expanded="expanded === 'members'" :aria-controls="panelId" @click="expand('members')">دیدن اعضا</button>
      <button class="btn btn-ghost" type="button" :aria-expanded="expanded === 'invite'" :aria-controls="panelId" @click="expand('invite')">دعوت دوست</button>
      <a class="btn btn-ghost" :href="planStartUrl(group)">ساخت برنامه با این گروه</a>
    </div>
    <div :id="panelId" v-show="expanded">
      <div v-if="expanded === 'members'" class="planner-inset">
        <p v-if="membersLoading" role="status">در حال دریافت فهرست اعضا…</p>
        <template v-else-if="membersError">
          <p class="planner-error" role="alert">{{ membersError }}</p>
          <button class="btn btn-ghost" type="button" @click="loadMembers">تلاش دوباره</button>
        </template>
        <ul v-else class="planner-member-list" aria-label="اعضای گروه">
          <li v-for="member in members" :key="member.username">
            <strong>{{ member.display_name }}</strong>
            <bdi dir="ltr">{{ member.username }}</bdi>
          </li>
        </ul>
      </div>
      <div v-if="expanded === 'invite'" class="planner-inset planner-invite-tools">
        <form class="planner-form" novalidate @submit.prevent="search">
          <label :for="fieldId">شناسهٔ دوستت</label>
          <div class="planner-field-row">
            <input :id="fieldId" v-model="username" maxlength="120" dir="ltr" autocomplete="off" :disabled="searchPending || sending" @input="resetSearch">
            <button class="btn btn-ghost" :disabled="searchPending || sending">{{ searchPending ? 'در حال جست‌وجو…' : 'پیدا کردن' }}</button>
          </div>
        </form>
        <div v-if="account" class="planner-account">
          <div><strong>{{ account.display_name }}</strong> <bdi dir="ltr">{{ account.username }}</bdi></div>
          <button class="btn btn-primary" type="button" :disabled="sending" @click="sendInvitation">{{ sending ? 'در حال ارسال…' : 'ارسال دعوت' }}</button>
        </div>
        <p v-if="accountError" class="planner-error" role="alert">{{ accountError }}</p>
        <p v-if="accountNotice" class="planner-notice" role="status">{{ accountNotice }}</p>
        <div class="planner-link-tools">
          <button v-if="!link" class="btn btn-ghost" type="button" :disabled="linkPending" @click="createLink">{{ linkPending ? 'در حال ساخت…' : 'ساخت لینک دعوت' }}</button>
          <div v-else class="planner-field-row">
            <input :value="link" aria-label="لینک دعوت" dir="ltr" readonly @focus="($event.target as HTMLInputElement).select()">
            <button class="btn btn-ghost" type="button" @click="copyLink">کپی لینک</button>
          </div>
          <p v-if="linkError" class="planner-error" role="alert">{{ linkError }}</p>
          <p v-if="linkNotice" class="planner-notice" role="status">{{ linkNotice }}</p>
        </div>
      </div>
    </div>
  </li>
</template>
