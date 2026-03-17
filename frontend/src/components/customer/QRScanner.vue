<template>
  <div class="border-2 border-dashed rounded-xl p-6 flex flex-col items-center">

    <div class="w-48 h-48 bg-gray-100 rounded-lg flex items-center justify-center">
      <span class="text-gray-400">Camera Preview</span>
    </div>

    <button
      class="mt-6 bg-indigo-600 text-white px-5 py-2 rounded-lg hover:bg-indigo-700"
      @click="$router.push('/customer/order-type')"
    >
      Simulate Scan
    </button>

  </div>
</template>