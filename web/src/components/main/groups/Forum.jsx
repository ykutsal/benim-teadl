import React, { useState, useEffect } from 'react'
import { Input, Divider, Loader, Segment, Card, Dropdown, Button } from 'semantic-ui-react'
import { useSelector, useDispatch } from 'react-redux'
import { useParams } from 'react-router-dom'
import { toast } from 'react-toastify'
import actions from '../../../actions'
import api from '../../../api'

export default function Forum () {
  const [loadingTopics, setLoadingTopics] = useState(false)
  const dispatch = useDispatch()
  const { id } = useParams()

  const { group, topics } = useSelector(state => {
    const group = state.groups.groups?.filter(g => g._id === id)[0]
    const topics = state.groups.topics.filter(t => t.groupId === id) 
    const user = state.users.users.filter(u => state.auth.currentUserId === u._id)[0]
    return { user, group, topics }
  })

  useEffect(() => {
    setLoadingTopics(true)
    api.groups.getForumTopics(group._id, topics => {
      setLoadingTopics(false)
      dispatch(actions.groups.receiveTopics(topics))
    }, err => {
      toast.error(err.message)
      setLoadingTopics(false)
    })
  }, [group._id])

  return (
    <div>
      <h1>Forum</h1>
      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        <Input placeholder='Search topics...' />
        <Button primary>New Topic</Button>
      </div>
      {loadingTopics
        ? <Loader active />
        : (
          <Card.Group>
            {topics.map(topic => (
              <Card key={topic._id}>
                <Card.Content>
                  <Card.Header>{topic.title}</Card.Header>
                  <Card.Meta>{topic.user.name}</Card.Meta>
                  <Card.Description>{topic.body}</Card.Description>
                </Card.Content>
                <Card.Content extra>
                  <Dropdown text='Actions'>
                    <Dropdown.Menu>
                      <Dropdown.Item>Edit</Dropdown.Item>
                      <Dropdown.Item>Delete</Dropdown.Item>
                    </Dropdown.Menu>
                  </Dropdown>
                </Card.Content>
              </Card>
            ))}
          </Card.Group>)}
    </div>
  )
}
