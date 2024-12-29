import React from 'react'
import { createRoot } from 'react-dom/client'
import { RouterProvider, createBrowserRouter } from 'react-router-dom'
import { createStore } from 'redux'
import { Provider } from 'react-redux'
import * as Sentry from '@sentry/react'
import 'react-toastify/dist/ReactToastify.css'
import 'pell/dist/pell.min.css'

import reducers from './reducers'

import ErrorElement from './components/includes/ErrorElement'

import App from './components/App'
import Home from './components/main/Home'

import MarketingHome from './components/marketing/Home'
import PrivacyPolicy from './components/marketing/PrivacyPolicy'
import TermsOfUse from './components/marketing/TermsOfUse'
import OnineSafety from './components/marketing/OnlineSafety'
import Report from './components/main/Report'

import ForgottenPassword from './components/ForgottenPassword'
import ResetPassword from './components/ResetPassword'

import Settings from './components/main/settings/Settings'
import SettingsIdentity from './components/main/settings/Identity'
import SettingsNotification from './components/main/settings/Notification'
import SettingsAccount from './components/main/settings/Account'

import Profile from './components/main/users/Profile'
import ProfileEdit from './components/main/users/EditProfile'
import ProfileProjects from './components/main/users/ProfileProjects'

import NewProject from './components/main/projects/New'
import Project from './components/main/projects/Project'
import ProjectObjects from './components/main/projects/ProjectObjects'
import ProjectSettings from './components/main/projects/Settings'
import ObjectDraft from './components/main/projects/objects/Draft'
import ObjectList from './components/main/projects/ObjectList'

import NewGroup from './components/main/groups/New'
import Group from './components/main/groups/Group'
import GroupFeed from './components/main/groups/Feed'
import GroupForum from './components/main/groups/Forum'
import GroupForumTopic from './components/main/groups/ForumTopic'
import GroupMembers from './components/main/groups/Members'
import GroupProjects from './components/main/groups/Projects'
import GroupSettings from './components/main/groups/Settings'

import Explore from './components/main/explore/Explore'

import Docs from './components/docs'
import DocsHome from './components/docs/Home'
import DocsDoc from './components/docs/Doc'

import Root from './components/main/root'

export const store = createStore(reducers)

if (import.meta.env.VITE_SENTRY_DSN) {
  Sentry.init({
    dsn: import.meta.env.VITE_SENTRY_DSN,
    integrations: [
      Sentry.browserTracingIntegration(),
      Sentry.replayIntegration()
    ],
    tracesSampleRate: 1.0,
    replaysSessionSampleRate: 0.1,
    replaysOnErrorSampleRate: 1.0
  })
}

const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    errorElement: <ErrorElement />,
    children: [
      { path: '', element: <MarketingHome /> },
      { path: 'root', element: <Root /> },
      { path: 'explore', element: <Explore /> },
      { path: 'privacy', element: <PrivacyPolicy /> },
      { path: 'terms-of-use', element: <TermsOfUse /> },
      { path: 'online-safety', element: <OnineSafety /> },
      { path: 'report', element: <Report /> },
      { path: 'password/forgotten', element: <ForgottenPassword /> },
      { path: 'password/reset', element: <ResetPassword /> },
      {
        path: 'settings',
        element: <Settings />,
        errorElement: <ErrorElement />,
        children: [
          { path: 'identity', element: <SettingsIdentity />, errorElement: <ErrorElement /> },
          { path: 'notifications', element: <SettingsNotification />, errorElement: <ErrorElement /> },
          { path: 'account', element: <SettingsAccount />, errorElement: <ErrorElement /> },
          { path: '', element: <SettingsIdentity />, errorElement: <ErrorElement /> }
        ]
      },
      { path: 'projects/new', element: <NewProject /> },
      { path: 'projects', element: <Home /> },
      { path: 'groups/new', element: <NewGroup /> },
      {
        path: 'groups/:id',
        element: <Group />,
        children: [
          { path: 'feed', element: <GroupFeed />, errorElement: <ErrorElement /> },
          { path: 'forum', element: <GroupForum />, errorElement: <ErrorElement /> },
          { path: 'forum/topics/:topicId', element: <GroupForumTopic />, errorElement: <ErrorElement /> },
          { path: 'forum/topics/:topicId/page/:page', element: <GroupForumTopic />, errorElement: <ErrorElement /> },
          { path: 'members', element: <GroupMembers />, errorElement: <ErrorElement /> },
          { path: 'projects', element: <GroupProjects />, errorElement: <ErrorElement /> },
          { path: 'settings', element: <GroupSettings />, errorElement: <ErrorElement /> },
          { path: '', element: <GroupFeed />, errorElement: <ErrorElement /> }
        ]
      },
      {
        path: 'docs',
        element: <Docs />,
        children: [
          { path: ':doc', element: <DocsDoc /> },
          { path: '', element: <DocsHome /> }
        ]
      },
      {
        path: ':username/:projectPath',
        element: <Project />,
        children: [
          { path: 'settings', element: <ProjectSettings />, errorElement: <ErrorElement /> },
          { path: ':objectId/edit', element: <ObjectDraft />, errorElement: <ErrorElement /> },
          { path: ':objectId', element: <ProjectObjects />, errorElement: <ErrorElement /> },
          { path: '', element: <ObjectList />, errorElement: <ErrorElement /> }
        ]
      },
      {
        path: ':username',
        element: <Profile />,
        children: [
          { path: 'edit', element: <ProfileEdit /> },
          { path: '', element: <ProfileProjects /> }
        ]
      }
    ]
  }
])

const container = document.getElementById('root')
const root = createRoot(container)
root.render(
  <Provider store={store}>
    <RouterProvider router={router} />
  </Provider>
)
