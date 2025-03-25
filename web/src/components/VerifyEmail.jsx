import React, { useState, useEffect } from 'react'
import {
  Card, Loader, Message
} from 'semantic-ui-react'
import { toast } from 'react-toastify'
import api from '../api'

export default function VerifyEmail () {
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false)
  const [error, setError] = useState()

  useEffect(() => {
    verifyEmail()
  }, [])

  const verifyEmail = () => {
    const params = new URLSearchParams(window.location.search)
    const token = params.get('token')
    setLoading(true)
    api.accounts.verifyEmail(token, () => {
      setLoading(false)
      toast.info('Email verified successfully.')
      setSuccess(true)
    }, (err) => {
      setLoading(false)
      toast.error(err.message)
      setError(err.message)
    })
  }

  return (
    <Card.Group centered style={{ marginTop: 50 }}>
      <Card raised color='yellow'>
        <Card.Content>
          <Card.Header>Verifying your email...</Card.Header>
          {loading &&
            <div style={{ textAlign: 'center', marginTop: 20 }}>
              <Loader active inline='centered' />
            </div>}
          {success &&
            <Message positive>
              Email verified successfully. You can now close this page.
            </Message>}
          {error &&
            <Message negative>
              {error}
            </Message>}
        </Card.Content>
      </Card>
    </Card.Group>
  )
}
