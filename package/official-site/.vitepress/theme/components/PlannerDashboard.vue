<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import { ArrowDownLeft, CalendarDays, Copy, Inbox, Plus, UsersRound } from 'lucide-vue-next'
import PlannerWorkspace from './PlannerWorkspace.vue'
import PlannerGroupForm from './PlannerGroupForm.vue'
import PlannerGroupRow from './PlannerGroupRow.vue'
import { planDate, planDetailUrl, plannerRequest, planStatus, requirePlannerProfile } from '../plannerDashboard'
import type { Dashboard, Group, Invitation } from '../plannerDashboard'

const data = ref<Dashboard>()
const metrics = [
  { title: 'برنامه‌ها', field: 'plans', target: '#my-plans', icon: CalendarDays },
  { title: 'گروه‌ها', field: 'groups', target: '#my-groups', icon: UsersRound },
  { title: 'دعوت‌های دریافتی', field: 'invitations', target: '#incoming-invitations', icon: Inbox },
] as const
const loading = ref(true)
const loadError = ref('')
const invitationError = ref('')
const invitationNotice = ref('')
const answering = ref('')
const creatingGroup = ref(false)
const openPanel = ref<{ groupId: string; panel: 'members' | 'invite' }>()
const copyMessage = ref('')

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    if (await requirePlannerProfile()) data.value = await plannerRequest<Dashboard>('/dashboard')
  } catch {
    loadError.value = 'داشبورد بارگذاری نشد. دوباره تلاش کن.'
  } finally {
    loading.value = false
  }
  if (data.value && location.hash) {
    await nextTick()
    document.getElementById(location.hash.slice(1))?.scrollIntoView()
  }
}

function openGroupPanel(groupId: string, panel: 'members' | 'invite' | null) {
  openPanel.value = panel ? { groupId, panel } : undefined
}

function groupCreated(group: Group) {
  data.value?.groups.unshift(group)
  creatingGroup.value = false
  openGroupPanel(group.id, 'invite')
}

async function answer(invitation: Invitation, decision: 'accepted' | 'declined') {
  if (!data.value || answering.value) return
  invitationError.value = ''
  invitationNotice.value = ''
  answering.value = invitation.group_id
  try {
    await plannerRequest('/invitations/' + invitation.group_id + '/answer', 'POST', { decision })
    data.value.invitations = data.value.invitations.filter(item => item.group_id !== invitation.group_id)
    invitationNotice.value = decision === 'accepted' ? 'به گروه «' + invitation.group_name + '» پیوستی.' : 'دعوت رد شد.'
    data.value = await plannerRequest<Dashboard>('/dashboard')
  } catch {
    invitationError.value = invitationNotice.value
      ? 'برای دیدن اطلاعات تازه، داشبورد رو دوباره بارگذاری کن.'
      : 'پاسخ به دعوت ذخیره نشد. دوباره تلاش کن.'
  } finally {
    answering.value = ''
  }
}

async function copyAccount() {
  if (!data.value) return
  try {
    await navigator.clipboard.writeText(data.value.me.username)
    copyMessage.value = 'شناسه کپی شد.'
  } catch {
    copyMessage.value = 'می‌تونی شناسه رو انتخاب و کپی کنی.'
  }
}

onMounted(load)
</script>

<template>
  <PlannerWorkspace page="dashboard">
    <div v-if="loading" class="planner-panel" role="status">در حال بارگذاری داشبورد…</div>
    <section v-else-if="loadError" class="planner-panel">
      <h1>داشبورد</h1>
      <p class="planner-error" role="alert">{{ loadError }}</p>
      <button class="btn btn-ghost" type="button" @click="load">تلاش دوباره</button>
    </section>
    <template v-else-if="data">
      <section class="console-page-heading" aria-labelledby="planner-greeting">
        <div>
          <h1 id="planner-greeting">داشبورد</h1>
          <p>{{ data.me.display_name }}، به فضای برنامه‌ریزی‌ات خوش اومدی.</p>
        </div>
        <a class="btn btn-primary" href="/plans/new"><Plus :size="17" aria-hidden="true" /> ساخت برنامه</a>
      </section>

      <div class="console-metrics" aria-label="خلاصهٔ داشبورد">
        <a v-for="metric in metrics" :key="metric.field" class="console-metric" :href="metric.target">
          <span class="console-metric-label">{{ metric.title }}</span>
          <span class="console-metric-icon"><component :is="metric.icon" :size="18" aria-hidden="true" /></span>
          <strong>{{ data[metric.field].length.toLocaleString('fa-IR') }}</strong>
          <ArrowDownLeft class="console-metric-arrow" :size="16" aria-hidden="true" />
        </a>
      </div>

      <div class="console-board">
        <section class="planner-panel planner-groups" aria-labelledby="my-groups">
          <div class="planner-section-heading">
            <h2 id="my-groups">گروه‌های من</h2>
            <button class="btn btn-ghost" type="button" :aria-expanded="creatingGroup" @click="creatingGroup = !creatingGroup">ساخت گروه <span aria-hidden="true">+</span></button>
          </div>
          <PlannerGroupForm v-if="creatingGroup" @created="groupCreated" @cancel="creatingGroup = false" />
          <p v-if="!data.groups.length && !creatingGroup" class="planner-empty">یک گروه بساز تا بتونی دوستات رو دعوت کنی و برای قرارهای بعدی هم از همین گروه استفاده کنی.</p>
          <ul v-if="data.groups.length" class="planner-list">
            <PlannerGroupRow
              v-for="group in data.groups" :key="group.id" :group="group"
              :expanded="openPanel?.groupId === group.id ? openPanel.panel : null"
              @expand="openGroupPanel(group.id, $event)"
            />
          </ul>
        </section>

        <section class="planner-panel planner-plans" aria-labelledby="my-plans">
          <h2 id="my-plans">برنامه‌های من</h2>
          <div v-if="!data.plans.length" class="console-empty">
            <span class="console-empty-icon"><CalendarDays :size="22" aria-hidden="true" /></span>
            <p>هنوز برنامه‌ای نداری</p>
            <a class="btn btn-ghost" href="/plans/new">ساخت برنامه</a>
          </div>
          <template v-else>
            <div class="console-plan-row console-plan-labels" aria-hidden="true"><span>برنامه</span><span>تاریخ</span><span>وضعیت</span><span>اقدام</span></div>
            <ul class="planner-list">
              <li v-for="plan in data.plans" :key="plan.id" class="console-plan-row">
                <div>
                  <h3>{{ plan.title }}</h3>
                  <p>{{ plan.group_name }}</p>
                </div>
                <div class="console-plan-date">
                  <time v-if="plan.scheduled_at" :datetime="plan.scheduled_at">{{ planDate(plan.scheduled_at) }}</time>
                  <span v-else>تعیین نشده</span>
                </div>
                <span class="planner-status">{{ planStatus(plan.status) }}</span>
                <a class="btn btn-ghost" :href="planDetailUrl(plan)">{{ plan.status === 'draft' ? 'دیدن پیش‌نویس' : 'دیدن جزئیات قرار' }}</a>
              </li>
            </ul>
          </template>
        </section>
        <section class="planner-panel console-account-panel" aria-labelledby="public-handle">
          <h2 id="public-handle">شناسهٔ عمومی</h2>
          <p>برای دریافت دعوت، شناسه‌ات رو برای دوستات بفرست.</p>
          <div class="planner-field-row">
            <input id="my-planner-handle" :value="data.me.username" aria-label="شناسهٔ عمومی شما" dir="ltr" readonly @focus="($event.target as HTMLInputElement).select()">
            <button type="button" class="btn btn-ghost" @click="copyAccount"><Copy :size="15" aria-hidden="true" /> کپی</button>
          </div>
          <p v-if="copyMessage" role="status">{{ copyMessage }}</p>
        </section>

        <section class="planner-panel planner-inbox" aria-labelledby="incoming-invitations">
          <h2 id="incoming-invitations">دعوت‌های دریافتی</h2>
          <p v-if="invitationNotice" class="planner-notice" role="status">{{ invitationNotice }}</p>
          <p v-if="invitationError" class="planner-error" role="alert">{{ invitationError }}</p>
          <p v-if="!data.invitations.length" class="planner-empty">دعوت تازه‌ای نداری.</p>
          <ul v-else class="planner-list">
            <li v-for="invitation in data.invitations" :key="invitation.group_id" class="planner-item">
              <h3>{{ invitation.group_name }}</h3>
              <p>دعوت از طرف {{ invitation.sender_name }}</p>
              <div class="planner-actions">
                <button class="btn btn-primary" type="button" :disabled="Boolean(answering)" @click="answer(invitation, 'accepted')">{{ answering === invitation.group_id ? 'در حال ثبت…' : 'پذیرفتن' }}</button>
                <button class="btn btn-ghost" type="button" :disabled="Boolean(answering)" @click="answer(invitation, 'declined')">رد کردن</button>
              </div>
            </li>
          </ul>
        </section>
      </div>
    </template>
  </PlannerWorkspace>
</template>
