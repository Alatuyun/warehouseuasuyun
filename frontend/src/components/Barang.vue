<script setup>
import { computed } from 'vue'

const props = defineProps({
  item: { type: Object, required: true }
})

const emit = defineEmits(['ubah-stok', 'hapus'])

const status = computed(() => {
  const minStok = props.item.min_stok ?? 10
  if (props.item.jumlah_stok === 0) return { label: 'Habis', cls: 'badge-habis' }
  if (props.item.jumlah_stok <= minStok) return { label: 'Menipis', cls: 'badge-menipis' }
  return { label: 'Aman', cls: 'badge-aman' }
})
</script>

<template>
  <tr>
    <td><strong>{{ item.nama }}</strong></td>
    <td>{{ item.kategori }}</td>
    <td>{{ item.lokasi_gudang }}</td>
    <td>
      <div class="stok-ctrl">
        <button
          type="button"
          class="btn-sm"
          :disabled="item.jumlah_stok <= 0"
          @click="emit('ubah-stok', item.id, item.jumlah_stok - 1)"
        >
          −
        </button>
        <span class="stok-num">{{ item.jumlah_stok }}</span>
        <button
          type="button"
          class="btn-sm"
          @click="emit('ubah-stok', item.id, item.jumlah_stok + 1)"
        >
          +
        </button>
      </div>
    </td>
    <td>
      <span class="badge" :class="status.cls">{{ status.label }}</span>
    </td>
    <td>
      <button type="button" class="btn-del" @click="emit('hapus', item.id)">
        Hapus
      </button>
    </td>
  </tr>
</template>

<style scoped>
.stok-ctrl {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.stok-num {
  min-width: 28px;
  text-align: center;
  font-weight: 700;
}

.btn-sm {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  border: 1px solid #d5cde6;
  background: #f6f2ff;
  color: #3d354c;
  font-weight: 700;
  cursor: pointer;
}

.btn-sm:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.badge-aman {
  background: #c8f2dc;
  color: #21593f;
}

.badge-menipis {
  background: #fff3b0;
  color: #6b4b06;
}

.badge-habis {
  background: #ffd6e0;
  color: #7d2641;
}

.btn-del {
  padding: 5px 10px;
  border-radius: 8px;
  border: 1px solid #f0a3b8;
  background: #fff1f5;
  color: #7d2641;
  font-weight: 600;
  cursor: pointer;
}
</style>
