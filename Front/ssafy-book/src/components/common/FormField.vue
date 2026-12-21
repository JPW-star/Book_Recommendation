<script setup>
/**
 * FormField — label + 컨트롤 + 힌트 + 에러를 접근성 있게 묶는다(label-for, aria-describedby, aria-invalid).
 *
 * 1) 내장 컨트롤: v-model 과 as='input'|'textarea'|'select' 사용
 *    <FormField v-model="form.username" label="아이디" :error="errors.username" autocomplete="username" required />
 *    <FormField v-model="form.content" as="textarea" label="내용" :rows="8" :maxlength="1000" show-count />
 *    <FormField v-model="form.mood" as="select" label="분위기" :options="moods" placeholder="선택하세요" />
 * 2) 커스텀 컨트롤: 기본 슬롯 { id, describedBy, invalid, required } 를 컨트롤에 연결
 *    <FormField label="별점" v-slot="{ id, describedBy }"><StarRating :id="id" :aria-describedby="describedBy" interactive v-model="r" /></FormField>
 *
 * Props: label(필수), modelValue, as, type, id(없으면 자동), hint, error, required, disabled, placeholder,
 *        options([{value,label,disabled?}]), rows, maxlength, showCount, hideLabel(시각적으로만 숨김)
 * 그 밖의 속성(name, autocomplete, inputmode, min, @blur 등)은 컨트롤에 전달되고, class/style 은 바깥 래퍼에 붙는다.
 * Emits: update:modelValue
 * 공백 제거(trim)는 제출할 때 직접 한다.
 */
import { computed, useAttrs, useId } from 'vue'

defineOptions({ inheritAttrs: false })

const model = defineModel({ type: [String, Number, null], default: '' })

const props = defineProps({
  label: { type: String, required: true },
  as: {
    type: String,
    default: 'input',
    validator: (v) => ['input', 'textarea', 'select'].includes(v),
  },
  type: { type: String, default: 'text' },
  id: { type: String, default: '' },
  hint: { type: String, default: '' },
  error: { type: String, default: '' },
  required: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
  placeholder: { type: String, default: '' },
  options: { type: Array, default: () => [] },
  rows: { type: Number, default: 4 },
  maxlength: { type: Number, default: undefined },
  showCount: { type: Boolean, default: false },
  hideLabel: { type: Boolean, default: false },
})

const attrs = useAttrs()
const autoId = useId()

const fieldId = computed(() => props.id || `field-${autoId}`)
const hintId = computed(() => `${fieldId.value}-hint`)
const errorId = computed(() => `${fieldId.value}-error`)
const countId = computed(() => `${fieldId.value}-count`)

const describedBy = computed(
  () =>
    [
      props.hint && hintId.value,
      props.error && errorId.value,
      props.showCount && props.maxlength && countId.value,
    ]
      .filter(Boolean)
      .join(' ') || undefined,
)

const wrapperAttrs = computed(() => ({ class: attrs.class, style: attrs.style }))
const controlAttrs = computed(() => {
  const { class: _class, style: _style, ...rest } = attrs
  return rest
})

const slotProps = computed(() => ({
  id: fieldId.value,
  describedBy: describedBy.value,
  invalid: Boolean(props.error),
  required: props.required,
}))

const length = computed(() => Array.from(String(model.value ?? '')).length)

function onInput(event) {
  const { value } = event.target
  model.value = props.type === 'number' && value !== '' ? Number(value) : value
}
</script>

<template>
  <div
    class="field"
    :class="[{ 'field--invalid': error, 'field--disabled': disabled }, wrapperAttrs.class]"
    :style="wrapperAttrs.style"
  >
    <div class="field__label-row">
      <label :for="fieldId" class="field__label" :class="{ 'sr-only': hideLabel }">
        {{ label }}
        <span v-if="required" class="field__required" aria-hidden="true">*</span>
      </label>
      <slot name="label-extra" />
    </div>

    <slot v-bind="slotProps">
      <textarea
        v-if="as === 'textarea'"
        :id="fieldId"
        class="field__control field__control--textarea"
        :value="model ?? ''"
        :rows="rows"
        :maxlength="maxlength"
        :placeholder="placeholder || undefined"
        :required="required"
        :disabled="disabled"
        :aria-invalid="error ? 'true' : undefined"
        :aria-describedby="describedBy"
        v-bind="controlAttrs"
        @input="onInput"
      />
      <select
        v-else-if="as === 'select'"
        :id="fieldId"
        class="field__control field__control--select"
        :value="model ?? ''"
        :required="required"
        :disabled="disabled"
        :aria-invalid="error ? 'true' : undefined"
        :aria-describedby="describedBy"
        v-bind="controlAttrs"
        @change="onInput"
      >
        <option v-if="placeholder" value="" disabled>{{ placeholder }}</option>
        <option
          v-for="option in options"
          :key="option.value"
          :value="option.value"
          :disabled="option.disabled"
        >
          {{ option.label }}
        </option>
      </select>
      <input
        v-else
        :id="fieldId"
        class="field__control"
        :type="type"
        :value="model ?? ''"
        :maxlength="maxlength"
        :placeholder="placeholder || undefined"
        :required="required"
        :disabled="disabled"
        :aria-invalid="error ? 'true' : undefined"
        :aria-describedby="describedBy"
        v-bind="controlAttrs"
        @input="onInput"
      />
    </slot>

    <div v-if="hint || error || (showCount && maxlength)" class="field__meta">
      <div class="field__messages">
        <p v-if="error" :id="errorId" class="field__error" role="alert">{{ error }}</p>
        <p v-if="hint" :id="hintId" class="field__hint">{{ hint }}</p>
      </div>
      <p v-if="showCount && maxlength" :id="countId" class="field__count">
        <span class="sr-only">입력한 글자 수</span>{{ length }} / {{ maxlength }}
      </p>
    </div>
  </div>
</template>

<style scoped>
.field {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
}

.field__label-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--sp-2);
}

.field__label {
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text-strong);
}

.field__required {
  margin-left: 2px;
  color: var(--danger-strong);
}

.field__control {
  width: 100%;
  min-height: 48px;
  padding: var(--sp-3) var(--sp-4);
  font-size: var(--fs-16);
  color: var(--text-strong);
  background: var(--surface);
  border: 1.5px solid var(--border-strong);
  border-radius: var(--radius-md);
  transition:
    border-color var(--dur-fast) var(--ease),
    box-shadow var(--dur-fast) var(--ease);
}

.field__control:hover:not(:disabled) {
  border-color: var(--garden-500);
}

.field__control:focus-visible,
.field__control:focus {
  border-color: var(--garden-600);
  box-shadow: var(--focus-ring);
}

.field__control:disabled {
  background: var(--warm-100);
  cursor: not-allowed;
  opacity: 0.7;
}

.field__control--textarea {
  min-height: 120px;
  line-height: 1.6;
}

.field__control--select {
  appearance: none;
  padding-right: var(--sp-10);
  background-image:
    linear-gradient(45deg, transparent 50%, var(--garden-600) 50%),
    linear-gradient(135deg, var(--garden-600) 50%, transparent 50%);
  background-position:
    calc(100% - 20px) 50%,
    calc(100% - 14px) 50%;
  background-size: 6px 6px;
  background-repeat: no-repeat;
}

.field--invalid .field__control {
  border-color: var(--danger);
}

.field--invalid .field__control:focus {
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--danger) 30%, transparent);
}

.field__meta {
  display: flex;
  justify-content: space-between;
  gap: var(--sp-3);
  font-size: var(--fs-14);
}

.field__messages {
  display: flex;
  flex-direction: column;
  gap: var(--sp-1);
}

.field__hint {
  color: var(--text-muted);
}

.field__error {
  color: var(--danger-strong);
  font-weight: 500;
}

.field__count {
  margin-left: auto;
  color: var(--text-muted);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
</style>
