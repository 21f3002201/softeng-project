import api from './axios'

export const getMenu = (restaurantId, availableOnly = true) => {
  return api.get('/menu', {
    params: {
      restaurant_id: restaurantId,
      available_only: availableOnly
    }
  })
}