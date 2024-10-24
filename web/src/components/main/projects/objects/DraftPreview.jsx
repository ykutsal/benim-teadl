import React, { useEffect, useState } from 'react'
import { useDispatch } from 'react-redux'
import { toast } from 'react-toastify'
import { Loader } from 'semantic-ui-react'
import actions from '../../../../actions'
import api from '../../../../api'

import ElementPan from '../../../includes/ElementPan'
import { StyledPattern } from '../../../main/projects/objects/Draft'
import Warp from './Warp'
import Weft from './Weft'
import Tieups from './Tieups'
import Drawdown from './Drawdown'

function DraftPreview ({ object }) {
  const [loading, setLoading] = useState(false)
  const [pattern, setPattern] = useState()
  const dispatch = useDispatch()
  const objectId = object?._id

  useEffect(() => {
    dispatch(actions.objects.updateEditor({ tool: 'pan' }))
    setLoading(true)
    api.objects.get(objectId, (o) => {
      setLoading(false)
      if (o.pattern) {
        setPattern(o.pattern)
      }
    }, err => {
      setLoading(false)
      toast.error(err.message)
    })
  }, [dispatch, objectId])

  if (loading) return <Loader active />
  if (!pattern) return null
  const { warp, weft, tieups } = pattern
  if (!warp || !weft || !tieups) return null
  const baseSize = 6
  const cellStyle = { width: `${baseSize || 10}px`, height: `${baseSize || 10}px` }
  return (
    <ElementPan
      startX={5000}
      startY={0}
    >
      <StyledPattern
        className={`pattern preview-${objectId}`}
        style={{
          width: '2000px',
          height: '1000px'
        }}
      >
        <Warp baseSize={baseSize} cellStyle={cellStyle} warp={warp} weft={weft} updatePattern={() => {}} />
        <Weft cellStyle={cellStyle} warp={warp} weft={weft} baseSize={baseSize} updatePattern={() => {}} />
        <Tieups cellStyle={cellStyle} warp={warp} weft={weft} tieups={tieups} updatePattern={() => {}} baseSize={baseSize} />
        <Drawdown warp={warp} weft={weft} tieups={tieups} baseSize={baseSize} />
      </StyledPattern>
    </ElementPan>
  )
}

export default DraftPreview
