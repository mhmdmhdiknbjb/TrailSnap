<script setup lang="ts">
import { ref, useId } from 'vue'
import { plannerRequest } from '../plannerDashboard'
import type { Group } from '../plannerDashboard'

const emit = defineEmits<{ created: [group: Group]; cancel: [] }>()
const name = ref('')
const error = ref('')
const pending = ref(false)
const fieldId = useId()

async function submit() {
  if (pending.value) return
  if (!name.value.trim()) {
    error.value = 'نام گروه رو وارد کن.'
    return
  }
  pending.value = true
  error.value = ''
  try {
    const group = await plannerRequest<Group>('/groups', 'POST', { name: name.value.trim() })
    emit('created', group)
  } catch {
    error.value = 'گروه ذخیره نشد. دوباره تلاش کن.'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <form class="planner-form planner-inset" novalidate @submit.prevent="submit">
    <label :for="fieldId">نام گروه</label>
    <input :id="fieldId" v-model="name" maxlength="80" required :disabled="pending">
    <p v-if="error" class="planner-error" role="alert">{{ error }}</p>
    <div class="planner-actions">
      <button class="btn btn-primary" :disabled="pending">{{ pending ? 'در حال ساخت…' : 'ذخیرهٔ گروه' }}</button>
      <button class="btn btn-ghost" type="button" :disabled="pending" @click="emit('cancel')">انصراف</button>
    </div>
  </form>
</template>
