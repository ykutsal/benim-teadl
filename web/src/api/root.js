import api from '.'

export const root = {
  getUsers (success, fail) {
    api.authenticatedRequest('GET', '/root/users', null, success, fail)
  },
  getGroups (success, fail) {
    api.authenticatedRequest('GET', '/root/groups', null, success, fail)
  },
  getToBeModerated (success, fail) {
    api.authenticatedRequest('GET', '/root/moderation', null, success, fail)
  },
  moderate (itemType, itemId, allowed, success, fail) {
    api.authenticatedRequest(allowed ? 'PUT' : 'DELETE', `/root/moderation/${itemType}/${itemId}`, null, success, fail)
  }
}
