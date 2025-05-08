import React from 'react'
import { Card } from 'semantic-ui-react'
import { Link } from 'react-router'
import UserChip from './UserChip'
import PatternDownloader from './PatternDownloader'

export default function PatternCard ({ object, project, user }) {
  if (!object) return null
  return (
    <Card raised key={object._id}>
      <Link to={`/${user?.username}/${project?.path}/${object._id}`}>
        <div style={{ height: 170, backgroundImage: `url(${object.previewUrl})`, backgroundSize: 'cover', backgroundPosition: 'top right', position: 'relative' }} />
      </Link>
      <Card.Content style={{ cursor: 'pointer' }} as={Link} to={`/${user?.username}/${project?.path}/${object._id}`}>
        <p style={{ wordBreak: 'break-all' }}>{object.name}</p>
        {project?.path &&
          <p style={{ fontSize: 11, color: 'black' }}>{project.name || project.path}</p>}
      </Card.Content>
      <Card.Content extra>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          {user &&
            <UserChip user={user} />}
          <PatternDownloader object={object} project={project} subtle />
        </div>
      </Card.Content>
    </Card>
  )
}
