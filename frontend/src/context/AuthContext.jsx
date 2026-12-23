import { useCallback, useEffect, useMemo, useState } from 'react'
import { setApiActiveContext } from '../services/api.js'
import {
  fetchMe,
  fetchMyContexts,
  login as apiLogin,
  logout as apiLogout,
} from '../services/utilisateursService.js'
import { AuthContext } from './useAuth.js'

const CONTEXT_STORAGE_KEY = 'trackpanne-active-context'

function pickInitialContext(contextInfo) {
  const list = contextInfo?.contextes || []
  if (!list.length) {
    return null
  }
  const savedKey = window.localStorage.getItem(CONTEXT_STORAGE_KEY)
  const found = list.find((item) => item.key === savedKey)
  return found || contextInfo.contexte_par_defaut || list[0]
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [contextInfo, setContextInfo] = useState({
    contextes: [],
    roles: [],
    selection_requise: false,
    contexte_par_defaut: null,
  })
  const [activeContext, setActiveContext] = useState(null)
  const [loading, setLoading] = useState(true)

  const applyContext = useCallback((ctx) => {
    setActiveContext(ctx)
    if (ctx) {
      window.localStorage.setItem(CONTEXT_STORAGE_KEY, ctx.key)
      setApiActiveContext(ctx.role_code, ctx.structure_id)
    } else {
      window.localStorage.removeItem(CONTEXT_STORAGE_KEY)
      setApiActiveContext('', '')
    }
  }, [])

  const loadSession = useCallback(async () => {
    try {
      const [meData, ctxData] = await Promise.all([fetchMe(), fetchMyContexts()])
      setUser(meData)
      setContextInfo(ctxData)
      applyContext(pickInitialContext(ctxData))
    } catch {
      setUser(null)
      setContextInfo({
        contextes: [],
        roles: [],
        selection_requise: false,
        contexte_par_defaut: null,
      })
      applyContext(null)
    } finally {
      setLoading(false)
    }
  }, [applyContext])

  useEffect(() => {
    let active = true
    Promise.all([fetchMe(), fetchMyContexts()])
      .then(([meData, ctxData]) => {
        if (!active) return
        setUser(meData)
        setContextInfo(ctxData)
        applyContext(pickInitialContext(ctxData))
      })
      .catch(() => {
        if (!active) return
        setUser(null)
        setContextInfo({
          contextes: [],
          roles: [],
          selection_requise: false,
          contexte_par_defaut: null,
        })
        applyContext(null)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [applyContext])

  const login = useCallback(
    async (email, password) => {
      const data = await apiLogin(email, password)
      setUser(data.utilisateur)
      setContextInfo(data.contextes)
      applyContext(pickInitialContext(data.contextes))
      return data
    },
    [applyContext]
  )

  const logout = useCallback(async () => {
    try {
      await apiLogout()
    } finally {
      setUser(null)
      setContextInfo({
        contextes: [],
        roles: [],
        selection_requise: false,
        contexte_par_defaut: null,
      })
      applyContext(null)
    }
  }, [applyContext])

  const selectContextByKey = useCallback(
    (key) => {
      const next = (contextInfo.contextes || []).find((ctx) => ctx.key === key)
      if (next) {
        applyContext(next)
      }
    },
    [applyContext, contextInfo.contextes]
  )

  const value = useMemo(
    () => ({
      user,
      contextInfo,
      activeContext,
      loading,
      login,
      logout,
      selectContextByKey,
      refreshSession: loadSession,
    }),
    [user, contextInfo, activeContext, loading, login, logout, selectContextByKey, loadSession]
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
