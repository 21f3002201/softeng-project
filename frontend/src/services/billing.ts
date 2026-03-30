import { apiRequest } from '../lib/http'

export type Invoice = {
  invoice_id: string
  order_id: string
  restaurant_id: string
  table_no: number
  amount: number
  status: string
  payment_requested_at?: string | null
  paid_at?: string | null
}

export type InvoiceResponse = {
  invoices: Invoice[]
  count: number
}

export type ReceivablesResponse = {
  total_receivable: number
  pending_payments: number
}

export async function fetchInvoices(status?: string): Promise<InvoiceResponse> {
  const query = status ? `?status=${encodeURIComponent(status)}` : ''
  return apiRequest<InvoiceResponse>(`/billing/invoices${query}`, { method: 'GET' })
}

export async function fetchReceivables(): Promise<ReceivablesResponse> {
  return apiRequest<ReceivablesResponse>('/billing/accountsreceivable', { method: 'GET' })
}

export async function notifyPayment(orderId: string): Promise<{ order_id: string; status: string; message: string }> {
  return apiRequest<{ order_id: string; status: string; message: string }>(`/billing/notify-payment/${orderId}`, {
    method: 'POST'
  })
}

export async function completePayment(orderId: string): Promise<{ order_id: string; status: string; message: string }> {
  return apiRequest<{ order_id: string; status: string; message: string }>(`/billing/payments/${orderId}/complete`, {
    method: 'POST'
  })
}
