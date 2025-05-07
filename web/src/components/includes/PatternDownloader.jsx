import React, { useState, useEffect } from 'react'
import { Dropdown, Button } from 'semantic-ui-react'
import { useParams } from 'react-router'
import { useSelector } from 'react-redux'
import { toast } from 'react-toastify'
import api from '../../api'
import utils from '../../utils/utils'

export default function PatternDownloader({ object, text }) {
  const [downloading, setDownloading] = useState(false)
  const { username, projectPath } = useParams()
  const { user, project } = useSelector(state => {
    const user = state.users.users.filter(u => state.auth.currentUserId === u._id)[0]
    const project = state.projects.projects.filter(p => p.path === projectPath && p.owner && p.owner.username === username)[0]
    return { user, project }
  })

  const downloadWif = (object, asLiftPlan) => {
    setDownloading(true)
    api.objects.getWif(object._id, asLiftPlan, ({ wif }) => {
      utils.downloadUrl(`data:text/plain;charset=utf-8,${encodeURIComponent(wif.replace(/\\n/g, '\n'))}`, `${object.name.replace(/ /g, '_')}.wif`)
      setDownloading(false)
    }, err => {
      toast.error(err.message)
      setDownloading(false)
    })
  }

  const downloadImage = (object, withPlan, asLiftPlan) => {
    setDownloading(true)
    api.objects.getImage(object._id, withPlan, asLiftPlan, ({ url }) => {
      utils.downloadUrl(url, `${object.name.replace(/ /g, '_')}_liftplan.png`)
      setDownloading(false)
    }, err => {
      toast.error(err.message)
      setDownloading(false)
    })
  }

  if (!object) return null
  return (
    <Dropdown direction='left' icon={null} trigger={<Button size='tiny' secondary icon='download' content={text || 'Download pattern'} loading={downloading} disabled={downloading} />}>
      <Dropdown.Menu>
        {object.previewUrl &&
          <Dropdown.Item onClick={e => utils.downloadDrawdownImage(object)} content='Download pattern' icon='file outline' />}
        {(utils.canEditProject(user, project) || project.openSource) &&
          <>
            <Dropdown.Divider /> 
            <Dropdown.Item icon='file outline' content='Download plan' onClick={e => downloadImage(object, true, false)} />
            <Dropdown.Item icon='file outline' content='Download plan (liftplan)' onClick={e => downloadImage(object, true, true)} />
            <Dropdown.Divider />
            <Dropdown.Item onClick={e => downloadWif(object, false)} content='Download pattern in WIF format' icon='text file' />
            <Dropdown.Item onClick={e => downloadWif(object, true)} content='Download pattern in WIF format (liftplan)' icon='text file' />
          </>}
      </Dropdown.Menu>
    </Dropdown>)
}
