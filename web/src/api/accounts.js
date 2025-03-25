import api from '.'

export const accounts = {
  updateEmail (email, success, fail) {
    api.authenticatedRequest('PUT', '/accounts/email', { email }, success, fail)
  },
  updatePassword (currentPassword, newPassword, success, fail) {
    api.authenticatedRequest('PUT', '/accounts/password', { currentPassword, newPassword }, success, fail)
  },
  delete (password, success, fail) {
    api.authenticatedRequest('DELETE', '/accounts', { password }, success, fail)
  },
  requestEmailVerification (success, fail) {
    api.authenticatedRequest('POST', '/accounts/email/verificationRequests', {}, success, fail)
  },
  verifyEmail (token, success, fail) {
    api.authenticatedRequest('PUT', '/accounts/email/verified', { token }, success, fail)
  }
}
