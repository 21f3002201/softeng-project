<template>
  <div class="bg-white p-8 rounded-2xl shadow-lg text-center w-[340px]">

    <h2 class="text-xl font-semibold mb-4">
      Scan to Order
    </h2>

    <qrcode-vue
      :value="qrValue"
      :size="220"
      level="H"
    />

    <p class="text-gray-500 text-sm mt-4">
      Table {{ tableNumber }}
    </p>

  </div>
</template>

<script setup>
import QrcodeVue from "qrcode.vue"

const tableNumber = 12

const qrValue = `http://localhost:5173/customer/menu?table=${tableNumber}`
</script>