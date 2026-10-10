import { useEffect, useRef, useState } from 'react'
import { submitFlag } from '../lib/api'

export function useProctoring(sessionId: number | null, active: boolean) {
  const [flagCount, setFlagCount] = useState(0)
  const [lastFlag, setLastFlag] = useState<string | null>(null)
  const enteredFullscreen = useRef(false);

  function log(flagType: string) {
    if (!sessionId) return
    submitFlag(sessionId, flagType)
      .then((res) => setFlagCount(res.total_flags))
      .catch(() => {})
    setLastFlag(flagType)
    setTimeout(() => setLastFlag(null), 2500)
  }

  useEffect(() => {
    if (!active || !sessionId) return

    function handleVisibilityChange() {
      if (document.hidden) log('tab_switch')
    }
    function handleBlur() {
      log('window_blur')
    }
    function handleFullscreenChange() {
      if (!document.fullscreenElement && enteredFullscreen.current) {
        log('fullscreen_exit')
      }
    }
    function handlePaste(e: ClipboardEvent) {
      log('paste_attempt')
    }
    function handleContextMenu(e: MouseEvent) {
      e.preventDefault()
    }

    document.addEventListener('visibilitychange', handleVisibilityChange)
    window.addEventListener('blur', handleBlur)
    document.addEventListener('fullscreenchange', handleFullscreenChange)
    document.addEventListener('paste', handlePaste, true)
    document.addEventListener('contextmenu', handleContextMenu)

    return () => {
      document.removeEventListener('visibilitychange', handleVisibilityChange)
      window.removeEventListener('blur', handleBlur)
      document.removeEventListener('fullscreenchange', handleFullscreenChange)
      document.removeEventListener('paste', handlePaste, true)
      document.removeEventListener('contextmenu', handleContextMenu)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [active, sessionId])

  async function requestFullscreen() {
    try {
      await document.documentElement.requestFullscreen()
      enteredFullscreen.current = true
    } catch {
      // user or browser denied fullscreen - session still proceeds, just unproctored on this front
    }
  }

  function exitFullscreen() {
    enteredFullscreen.current = false
    if (document.fullscreenElement) {
      document.exitFullscreen().catch(() => {})
    }
  }

  return { flagCount, lastFlag, requestFullscreen, exitFullscreen }
}