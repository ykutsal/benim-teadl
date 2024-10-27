import React, { useState, useEffect } from 'react'
import { Input, Divider, Loader, Segment, Card, Dropdown, Button, Form, TextArea } from 'semantic-ui-react'
import { useSelector, useDispatch } from 'react-redux'
import { Link, useParams, useLocation } from 'react-router-dom'
import { toast } from 'react-toastify'
import actions from '../../../actions'
import api from '../../../api'
import utils from '../../../utils/utils'
import UserChip from '../../includes/UserChip'

export default function ForumTopic () {
  const [newReply, setNewReply] = useState('')
  const [totalReplies, setTotalReplies] = useState(0)
  const [totalPages, setTotalPages] = useState(1)
  const [topics, setTopics] = useState([])
  const [loadingReplies, setLoadingReplies] = useState(false)
  const dispatch = useDispatch()
  const { hash } = useLocation();
  const { id, topicId, page : pageParam } = useParams()
  const page = parseInt(pageParam) || 1

  const { user, group, topic, replies } = useSelector(state => {
    const group = state.groups.groups.filter(g => g._id === id)[0]
    const user = state.users.users.filter(u => state.auth.currentUserId === u._id)[0]
    const topic = state.groups.topics.filter(t => t._id === topicId)[0]
    const replies = state.groups.topicReplies.filter(r => r.topic === topicId)
    return { user, group, topic, replies }
  })

  useEffect(() => {
    setLoadingReplies(true)
    api.groups.getForumTopicReplies(group._id, topicId, page, ({ topic, replies, totalReplies, totalPages }) => {
      setLoadingReplies(false)
      dispatch(actions.groups.receiveTopics([topic]))
      dispatch(actions.groups.receiveTopicReplies(replies))
      setTotalReplies(totalReplies)
      setTotalPages(totalPages)
    }, err => {
      toast.error(err.message)
      setLoadingReplies(false)
    })
  }, [group._id, topicId, page])

  useEffect(() => {
    if (hash === '#forum-reply') {
      setTimeout(() => {
        const element = document.getElementById('forum-reply')
        element.scrollIntoView({ behavior: 'smooth' })
      }, 400)
    }
  }, [hash])

  function handleReply () {
    if (!newReply) return
    api.groups.createForumTopicReply(group._id, topicId, { content: newReply }, reply => {
      setNewReply('')
      dispatch(actions.groups.receiveTopicReplies([reply]))
    }, err => {
      toast.error(err.message)
    })
  }

  function handleDeleteReply (replyId) {
    utils.confirm('Delete reply', 'Really delete this reply? This cannot be undone.').then(() => {
      api.groups.deleteForumTopicReply(group._id, topicId, replyId, () => {
        dispatch(actions.groups.deleteTopicReply(replyId))
      }, err => {
        toast.error(err.message)
      })
    }).catch(() => {})
  }

  const BASE_ROUTE = `/groups/${id}/forum/topics/${topicId}`

  return (
    <div>
      <Button basic as={Link} to={`/groups/${id}/forum`}>View all topics</Button>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 20 }}>
        <h2>{topic?.title || 'Topic'}</h2>
        {utils.hasGroupPermission(user, group, 'postForumTopicReplies') && totalPages > 0 &&
          <Button color='teal' size='small' as={Link} to={`${BASE_ROUTE}/page/${totalPages}#forum-reply`} onClick={e => {
            if (page === totalPages) {
              e.preventDefault()
              document.querySelector('#forum-reply textarea').focus()
            }
          }}>
            Write a reply to this topic
          </Button>}
      </div>
      {loadingReplies && <Loader active />}
      {!loadingReplies && replies.length === 0 && <p>No replies yet</p>}

      {replies.map(reply => (
        <Segment key={reply._id}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <UserChip user={reply.author} compact />
            <div style={{ fontSize: 12, color: 'rgb(150,150,150)', display: 'flex' }}>
              <div>{new Date(reply.createdAt).toLocaleString()}</div>
              {(utils.isGroupAdmin(user, group) || user._id === reply.author._id) &&
                  <div role="button" style={{ textDecoration: 'underline', cursor: 'pointer', marginLeft: 10 }} onClick={() => handleDeleteReply(reply._id)}>Delete</div>}
            </div>
          </div>
          <p>{reply.content}</p>
        </Segment>
      ))}

      {totalPages > 1 &&
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', marginTop: 20, marginBottom: 20 }}>
          <Button size='tiny' disabled={page === 1} as={Link} to={`${BASE_ROUTE}/page/${page - 1}`}>Previous page</Button>
          <span style={{ margin: '0 10px' }}>Page {page} of {totalPages}</span>
          <Button size='tiny' disabled={page === totalPages} as={Link} to={`${BASE_ROUTE}/page/${page + 1}`}>Next page</Button>
        </div>
      }

      {utils.hasGroupPermission(user, group, 'postForumTopicReplies') &&
        (page >= totalPages
          ? (
            <Form id="forum-reply">
              <TextArea placeholder='Write a reply to this topic...' value={newReply} onChange={e => setNewReply(e.target.value)} />
              <Button color='teal' onClick={handleReply} style={{ marginTop: 10 }}>Post your reply</Button>
            </Form>)
          : (
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', marginTop: 20 }}>
              <Button color='teal' as={Link} to={`${BASE_ROUTE}/page/${totalPages}#forum-reply`}>Write a reply to this topic</Button>
            </div>))}

    </div>
  )
}
