import { computed, ref } from "vue"

export type CartItem = {
  id: string
  name: string
  price: number
  qty: number
}

const items       = ref<CartItem[]>([])
const orderGroupId = ref<string | null>(null)  // ✅ add this

export function useCart() {
  function addItem(item: { id: string; name: string; price: number }, qty = 1) {
    const existing = items.value.find((x) => x.id === item.id)
    if (existing) existing.qty += qty
    else items.value.push({ ...item, qty })
  }

  function removeItem(id: string) {
    items.value = items.value.filter((x) => x.id !== id)
  }

  function setQty(id: string, qty: number) {
    const target = items.value.find((x) => x.id === id)
    if (!target) return
    if (qty <= 0) removeItem(id)
    else target.qty = qty
  }

  function clear() {
    items.value = []
  }

  function setOrderGroupId(id: string) {  // ✅ add this
    orderGroupId.value = id
  }

  const total = computed(() => items.value.reduce((sum, x) => sum + x.price * x.qty, 0))
  const count = computed(() => items.value.reduce((sum, x) => sum + x.qty, 0))

  return { items, total, count, addItem, removeItem, setQty, clear, orderGroupId, setOrderGroupId }
}