<template>
<div class="bg-white rounded-xl shadow hover:shadow-lg transition">

<div class="h-32 bg-gray-200 rounded-t-xl"></div>

<div class="p-4">

<h3 class="font-semibold">
{{ item.name }}
</h3>

<p class="text-gray-500 text-sm">
₹{{ item.price }}
</p>

<button
class="mt-3 w-full bg-indigo-600 text-white py-1 rounded-lg"
>
Add to Cart
</button>

</div>

</div>
</template>

<script setup>
defineProps({
item:Object
})
</script>