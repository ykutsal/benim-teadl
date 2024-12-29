import React from 'react'
import { Helmet } from 'react-helmet'
import { Link } from 'react-router-dom'
import { Container } from 'semantic-ui-react'
import utils from '../../utils/utils.js'

export default function OnlineSafetyNotice () {
  const APP_NAME = utils.appName()
  const EMAIL = import.meta.env.VITE_CONTACT_EMAIL
  const ONLINE_SAFETY_PERSON = import.meta.env.VITE_ONLINE_SAFETY_PERSON
  const ONLINE_SAFETY_EMAIL = import.meta.env.VITE_ONLINE_SAFETY_EMAIL
  const APP_DOMAIN = import.meta.env.VITE_APP_DOMAIN
  return (
    <Container style={{ marginTop: 50, marginBottom: 50 }}>
      <Helmet title='Online Safety' />
      <h1>Online Safety</h1>
      <p>This notice is designed to be accessible, understandable, and easy to read without legal and other jargon. If you have any comments, questions, or concerns about this notice, please get in touch with us by emailing {EMAIL}.</p>
      <p>This document will have slight changes made to it occasionally. Please refer back to it from time to time.</p>

      <h2>Complaints</h2>
      <p>If you would like to complain about this notice, or how we may have treated a previous request or complaint from you, then please do so using our <Link to='/report'>dedicated reports and complaints page</Link>.</p>

      <h2>About</h2>
      <p>The concept of online safety is hugely important to small communities like {APP_NAME}. By "online safety", we refer to the ability for people to use our services without the fear of being abused or harassed, and without people being exposed to harmful or abusive content.</p>
      <p>{APP_NAME} uses the UK Government's <a href="https://www.gov.uk/government/publications/online-safety-act-explainer/online-safety-act-explainer" target="_blank" rel="noreferrer">Online Safety Act</a> as a guide and framework for our processes.</p>
      <p>{APP_NAME} is a platform that is partly based on the concept of user-generated content. As such, it is a "U2U" service (user-to-user) under the Online Safety Act. This also means that we have legal duties to ensure that we comply with the act and ensure that the risk of harms related to online safety are minimised.</p>

      <h2>Applicability</h2>
      <p>Using the guidance information <a href="https://www.ofcom.org.uk/siteassets/resources/documents/online-safety/information-for-industry/illegal-harms/summary-of-our-decisions.pdf?v=387523" target="_blank" rel="noopener noreferrer">available from Ofcom</a>, we assess that:</p>
      <ul>
        <li><strong>{APP_NAME} running at {APP_DOMAIN} is a "smaller service"</strong> because it has fewer than 7 million monthly UK active users.</li>
        <li><strong>{APP_NAME} running at {APP_DOMAIN} is "low risk"</strong> as a result of our risk assessment against the 17 kinds of priority illegal content listed in the Online Safety Act.</li>
      </ul>

      <h2>Accountability</h2>
      <p>The named individual responsible for online safety duties (including the handling of reporting and complaints) for the service hosted at {APP_DOMAIN} is {ONLINE_SAFETY_PERSON}.</p>
    </Container>
  )
}
