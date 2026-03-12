<template>
<div class="min-h-screen bg-gray-50 flex items-center justify-center">

<div class="bg-white shadow-lg rounded-2xl p-10 w-[500px]">

<h2 class="text-2xl font-semibold text-center mb-8">
How would you like your order?
</h2>

<div class="grid grid-cols-2 gap-6">

<button
class="p-6 border rounded-xl hover:border-indigo-500 hover:shadow"
@click="$router.push('/customer/menu')"
>
🍽️  
Dine In
</button>

<button
class="p-6 border rounded-xl hover:border-indigo-500 hover:shadow"
@click="$router.push('/customer/menu')"
>
🥡  
Takeout
</button>

</div>

</div>

</div>
</template>