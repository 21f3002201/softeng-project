import api from './axios'

export const placeOrder = (restaurantId: string, customerPh: string, tableNo: number | null, items: { menu_id: string, quantity: number }[]) => {
  return api.post('/orders', {
    restaurant_id: restaurantId,
    customer_ph: customerPh,
    orders: items,
    ...(tableNo && { table_no: tableNo })
  })
}

export const getOrderSummary = (orderGroupId: string) => {
  return api.get('/orders/summary', {
    params: { order_group_id: orderGroupId }
  })
}


export const cancelOrder = (orderGroupId: string, customerPh: string) => {
  return api.patch(`/orders/${orderGroupId}/cancel`, null, {
    params: { customer_ph: customerPh }
  })
}