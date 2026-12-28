<script setup>
import { ref, computed, onMounted } from 'vue'
import BarangRow from './components/Barang.vue'

const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

const items = ref([])
const loading = ref(false)
const errorMsg = ref('')
const toastMsg = ref('')
const searchQuery = ref('')
const sortAsc = ref(true)

const form = ref({
  nama: '',
  kategori: '',
  jumlah_stok: 0,
  lokasi_gudang: ''
})

async function fetchBarang() {
  loading.value = true
  errorMsg.value = ''
  try {
    const res = await fetch(`${API_BASE}/barang`)
    if (!res.ok) throw new Error('Gagal memuat data dari server')
    items.value = await res.json()
  } catch (err) {
    errorMsg.value = err.message
  } finally {
    loading.value = false
  }
}

function showToast(msg) {
  toastMsg.value = msg
  setTimeout(() => {
    toastMsg.value = ''
  }, 3000)
}

async function tambahBarang() {
  if (
    form.value.nama.trim().length < 2 ||
    form.value.kategori.trim().length < 2 ||
    form.value.lokasi_gudang.trim().length < 2
  ) {
    showToast('Nama, kategori, dan lokasi minimal 2 karakter')
    return
  }

  try {
    const res = await fetch(`${API_BASE}/barang`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        ...form.value,
        nama: form.value.nama.trim(),
        kategori: form.value.kategori.trim(),
        lokasi_gudang: form.value.lokasi_gudang.trim()
      })
    })
    if (!res.ok) throw new Error('Validasi gagal')
    form.value = { nama: '', kategori: '', jumlah_stok: 0, lokasi_gudang: '' }
    showToast('Barang berhasil ditambahkan!')
    await fetchBarang()
  } catch (err) {
    showToast(`Gagal menambah: ${err.message}`)
  }
}

async function ubahStok(id, stokBaru) {
  if (stokBaru < 0) return
  try {
    const res = await fetch(`${API_BASE}/barang/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ jumlah_stok: stokBaru })
    })
    if (!res.ok) throw new Error('Gagal memperbarui stok')
    await fetchBarang()
  } catch (err) {
    showToast(`Error update stok: ${err.message}`)
  }
}

async function hapusBarang(id) {
  if (!confirm('Yakin ingin menghapus barang ini?')) return
  try {
    const res = await fetch(`${API_BASE}/barang/${id}`, { method: 'DELETE' })
    if (!res.ok) throw new Error('Gagal menghapus barang')
    showToast('Barang berhasil dihapus')
    await fetchBarang()
  } catch (err) {
    showToast(`Error hapus: ${err.message}`)
  }
}

const filteredItems = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  const list = items.value.filter(
    (b) =>
      b.nama.toLowerCase().includes(q) ||
      b.kategori.toLowerCase().includes(q) ||
      b.lokasi_gudang.toLowerCase().includes(q)
  )
  return [...list].sort((a, b) =>
    sortAsc.value
      ? a.nama.localeCompare(b.nama, 'id')
      : b.nama.localeCompare(a.nama, 'id')
  )
})

const totalUnit = computed(() => items.value.reduce((s, b) => s + b.jumlah_stok, 0))
const lowStockCount = computed(
  () => items.value.filter((b) => b.jumlah_stok <= (b.min_stok ?? 10)).length
)
const categoryCount = computed(() => new Set(items.value.map((b) => b.kategori)).size)

const categoryBars = computed(() => {
  const map = {}
  items.value.forEach((b) => {
    map[b.kategori] = (map[b.kategori] || 0) + b.jumlah_stok
  })
  const maxVal = Math.max(...Object.values(map), 1)
  return Object.entries(map).map(([name, total]) => ({
    name,
    total,
    pct: Math.round((total / maxVal) * 100)
  }))
})

onMounted(fetchBarang)
</script>

<template>
  <main class="container">
    <header class="header">
      <h1>📦 Warehouse & Stock Management</h1>
      <button type="button" class="btn-refresh" @click="fetchBarang">Muat Ulang</button>
    </header>

    <div v-if="toastMsg" class="toast">{{ toastMsg }}</div>

    <!-- KPI Cards -->
    <section class="kpi-grid">
      <div class="kpi-card">
        <h3>{{ items.length }}</h3>
        <p>Total Barang</p>
      </div>
      <div class="kpi-card warn">
        <h3>{{ lowStockCount }}</h3>
        <p>Menipis + Habis</p>
      </div>
      <div class="kpi-card">
        <h3>{{ categoryCount }}</h3>
        <p>Jumlah Kategori</p>
      </div>
      <div class="kpi-card">
        <h3>{{ totalUnit }}</h3>
        <p>Total Unit Stok</p>
      </div>
    </section>

    <!-- Form Tambah -->
    <form class="add-form" @submit.prevent="tambahBarang">
      <input v-model="form.nama" placeholder="Nama Barang" required />
      <input v-model="form.kategori" placeholder="Kategori" required />
      <input
        v-model.number="form.jumlah_stok"
        type="number"
        min="0"
        placeholder="Stok"
        required
      />
      <input v-model="form.lokasi_gudang" placeholder="Lokasi Gudang (Rak A1)" required />
      <button type="submit" class="btn-primary">+ Tambah</button>
    </form>

    <!-- Pencarian & Sort -->
    <div class="toolbar">
      <input v-model="searchQuery" placeholder="Cari nama, kategori, atau lokasi..." />
      <button type="button" @click="sortAsc = !sortAsc">
        Urutkan: {{ sortAsc ? 'A → Z' : 'Z → A' }}
      </button>
    </div>

    <!-- Tabel -->
    <div v-if="loading" class="empty-state">Memuat data inventaris...</div>
    <div v-else-if="errorMsg" class="error-box">
      <span>{{ errorMsg }}</span>
      <button type="button" @click="fetchBarang">Coba Lagi</button>
    </div>
    <div v-else class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Nama</th>
            <th>Kategori</th>
            <th>Lokasi</th>
            <th>Stok</th>
            <th>Status</th>
            <th>Aksi</th>
          </tr>
        </thead>
        <tbody>
          <BarangRow
            v-for="item in filteredItems"
            :key="item.id"
            :item="item"
            @ubah-stok="ubahStok"
            @hapus="hapusBarang"
          />
          <tr v-if="filteredItems.length === 0">
            <td colspan="6" class="empty-state">
              Belum ada barang yang cocok atau data inventaris masih kosong.
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Grafik Batang Kategori -->
    <section v-if="categoryBars.length" class="chart-card">
      <h2>Ringkasan Stok per Kategori</h2>
      <div v-for="bar in categoryBars" :key="bar.name" class="bar-row">
        <div class="bar-meta">
          <span>{{ bar.name }}</span>
          <span>{{ bar.total }} unit</span>
        </div>
        <div class="bar-track">
          <div class="bar-fill" :style="{ width: bar.pct + '%' }"></div>
        </div>
      </div>
    </section>
  </main>
</template>

<style scoped>
.container {
  max-width: 1120px;
  margin: 0 auto;
  padding: 28px 20px 56px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
  background: linear-gradient(135deg, #ffd6e0 0%, #e3d7ff 55%, #c8f2dc 100%);
  padding: 20px 24px;
  border-radius: 20px;
}

.header h1 {
  margin: 0;
  font-size: clamp(1.4rem, 3vw, 2rem);
  line-height: 1.2;
}

.toast {
  background: #eefbf4;
  border: 1px solid #62ba8f;
  color: #21593f;
  padding: 12px 16px;
  border-radius: 12px;
  margin-bottom: 16px;
  font-weight: 600;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}

.kpi-card {
  background: #ffffff;
  border: 1px solid #e6def5;
  border-radius: 16px;
  padding: 16px 18px;
  text-align: left;
  box-shadow: 0 4px 14px rgba(74, 68, 88, 0.05);
}

.kpi-card h3 {
  margin: 0;
  font-size: 1.75rem;
  line-height: 1.1;
}

.kpi-card p {
  margin: 6px 0 0;
  font-size: 0.9rem;
  color: #6a617b;
  font-weight: 600;
}

.kpi-card.warn {
  background: #fff7fa;
  border-color: #f4b3c4;
}

.add-form {
  display: grid;
  grid-template-columns: 2fr 1.2fr 0.8fr 1.4fr auto;
  gap: 10px;
  margin-bottom: 14px;
  background: #ffffff;
  padding: 14px;
  border-radius: 16px;
  border: 1px solid #e6def5;
}

.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 16px;
}

.toolbar input {
  flex: 1 1 240px;
}

input {
  width: 100%;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid #d5cde6;
  background: #fff;
  color: #3d354c;
}

button {
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid #c7b2f5;
  background: #f5f0ff;
  color: #3d354c;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}

.btn-primary {
  background: #3d354c;
  border-color: #3d354c;
  color: #ffffff;
}

.table-wrap {
  width: 100%;
  overflow-x: auto;
  background: #ffffff;
  border-radius: 16px;
  border: 1px solid #e6def5;
  box-shadow: 0 4px 14px rgba(74, 68, 88, 0.05);
}

table {
  width: 100%;
  border-collapse: collapse;
  min-width: 720px;
}

th,
td {
  padding: 12px 14px;
  text-align: left;
  border-bottom: 1px solid #f1eaf7;
  vertical-align: middle;
}

thead th {
  background: #faf7ff;
  font-size: 0.85rem;
  color: #5b526d;
}

.empty-state {
  padding: 24px;
  text-align: center;
  color: #6a617b;
}

.chart-card {
  margin-top: 20px;
  background: #ffffff;
  border: 1px solid #e6def5;
  border-radius: 16px;
  padding: 18px 20px;
}

.bar-row {
  margin-bottom: 12px;
}

.bar-meta {
  display: flex;
  justify-content: space-between;
  font-size: 0.9rem;
  font-weight: 600;
  margin-bottom: 5px;
}

.bar-track {
  height: 12px;
  background: #f1eaf7;
  border-radius: 999px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #62ba8f, #9a82d9);
}

.error-box {
  background: #fff1f5;
  border: 1px solid #f0a3b8;
  color: #7d2641;
  padding: 14px 16px;
  border-radius: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

@media (max-width: 900px) {
  .kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .add-form {
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 600px) {
  .header {
    flex-direction: column;
    align-items: flex-start;
  }
  .kpi-grid,
  .add-form {
    grid-template-columns: 1fr;
  }
}
</style>