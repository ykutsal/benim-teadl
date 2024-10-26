import React, { useState, useEffect } from 'react'
import { Input, Divider, Loader, Segment, Card, Dropdown, Button, Form, TextArea } from 'semantic-ui-react'
import { useSelector, useDispatch } from 'react-redux'
import { Link, useParams } from 'react-router-dom'
import { toast } from 'react-toastify'
import actions from '../../../actions'
import api from '../../../api'
import UserChip from '../../includes/UserChip'

export default function ForumTopic () {
  const [newReply, setNewReply] = useState('')
  const [topics, setTopics] = useState([])
  const [loadingReplies, setLoadingReplies] = useState(false)
  const dispatch = useDispatch()
  const { id, topicId } = useParams()

  const { user, group, topic, replies } = useSelector(state => {
    const group = state.groups.groups.filter(g => g._id === id)[0]
    const user = state.users.users.filter(u => state.auth.currentUserId === u._id)[0]
    const topic = state.groups.topics.filter(t => t._id === topicId)[0]
    const replies = state.groups.topicReplies.filter(r => r.topic === topicId)
    return { user, group, topic, replies }
  })

  useEffect(() => {
    setLoadingReplies(true)
    api.groups.getForumTopicReplies(group._id, topicId, ({ topic, replies }) => {
      setLoadingReplies(false)
      dispatch(actions.groups.receiveTopics([topic]))
      dispatch(actions.groups.receiveTopicReplies(replies))
    }, err => {
      toast.error(err.message)
      setLoadingReplies(false)
    })
  }, [group._id, topicId])

  function handleReply () {
    if (!newReply) return
    api.groups.createForumTopicReply(group._id, topicId, { content: newReply }, reply => {
      setNewReply('')
      dispatch(actions.groups.receiveTopicReplies([reply]))
    }, err => {
      toast.error(err.message)
    })
  }

  return (
    <div>
      <Button basic as={Link} to={`/groups/${id}/forum`}>View all topics</Button>
      <h2>{topic?.title || 'Topic'}</h2>

      {!loadingReplies && replies.length === 0 && <p>No replies yet</p>}

      {replies.map(reply => (
        <Segment key={reply._id}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
            <UserChip user={reply.author} compact />
            <div style={{ fontSize: 12, color: 'rgb(150,150,150)' }}>{new Date(reply.createdAt).toLocaleString()}</div>
          </div>
          <p>{reply.content}</p>
        </Segment>
      ))}
      
      <Form>
        <TextArea placeholder='Write a reply to this topic...' value={newReply} onChange={e => setNewReply(e.target.value)} />
        <Button color='teal' onClick={handleReply} style={{ marginTop: 10 }}>Reply</Button>
      </Form>

    </div>
  )
}
