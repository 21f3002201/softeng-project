import { apiRequest } from '../lib/http'

export type KitchenOrder = {
  id: string
  restaurant_id: string
  table_no: number
  status: string
  total_amount: number
  created_at?: string | null
  served_at?: string | null
}

export type KitchenOrdersResponse = {
  orders: KitchenOrder[]
  count: number
}

export async function fetchKitchenOrders(status?: string): Promise<KitchenOrdersResponse> {
  const query = status ? `?status=${encodeURIComponent(status)}` : ''
  return apiRequest<KitchenOrdersResponse>(`/kitchen/orders${query}`, { method: 'GET' })
}

export async function completeKitchenOrder(orderId: string): Promise<{ status: string; order_id: string }> {
  return apiRequest<{ status: string; order_id: string }>(`/kitchen/orders/${orderId}/complete`, {
    method: 'POST'
  })
}

export async function updateKitchenInventory(menuId: number, isAvailable: boolean, restaurantId?: string): Promise<{ menu_id: number; is_available: boolean; message: string }> {
  return apiRequest<{ menu_id: number; is_available: boolean; message: string }>('/kitchen/inventory/update', {
    method: 'POST',
    body: {
      menu_id: menuId,
      is_available: isAvailable,
      restaurant_id: restaurantId
    }
  })
}
