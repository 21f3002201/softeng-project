import api from './axios'

export const getRestaurants = () => {
  return api.get('/restaurants')  // you'll need this API too — let me know if not built yet
}