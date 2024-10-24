import React, { useState, useEffect } from 'react'
import { Input, Divider, Loader, Segment, Card, Dropdown, Button } from 'semantic-ui-react'
import { useSelector, useDispatch } from 'react-redux'
import { useParams } from 'react-router-dom'
import { toast } from 'react-toastify'
import actions from '../../../actions'
import api from '../../../api'

export default function ForumTopic () {
  const [topics, setTopics] = useState([])
  const [loadingTopics, setLoadingTopics] = useState(false)
  const dispatch = useDispatch()
  const { id } = useParams()

  const { group } = useSelector(state => {
    let group
    state.groups.groups.forEach((g) => {
      if (g._id === id) group = g
    })
    const user = state.users.users.filter(u => state.auth.currentUserId === u._id)[0]
    return { user, group }
  })

  useEffect(() => {
    setLoadingTopics(true)
    api.groups.getForumTopics(group._id, ({ topics }) => {
      setLoadingTopics(false)
      setTopics(topics)
    }, err => {
      toast.error(err.message)
      setLoadingTopics(false)
    })
  }, [group._id])

  return (
    <div>

    </div>
  )
}
