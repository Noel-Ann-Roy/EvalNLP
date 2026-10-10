import { useEffect, useRef, useState } from 'react'
import * as tf from '@tensorflow/tfjs'
import * as faceLandmarksDetection from '@tensorflow-models/face-landmarks-detection'
import * as cocoSsd from '@tensorflow-models/coco-ssd'

type CameraStatus = 'requesting' | 'ready' | 'denied' | 'unsupported'

// How long a condition must persist before we log a flag, and the cooldown
// before the same flag type can fire again - avoids spamming one flag per
// detection tick (every ~2s) while a condition continues uninterrupted.
const CONFIRM_TICKS = 2
const COOLDOWN_MS = 20000
const DETECT_INTERVAL_MS = 2500

export function useCameraProctoring(
  active: boolean,
  onFlag: (flagType: string) => void
) {
  const [status, setStatus] = useState<CameraStatus>('requesting')
  const [statusText, setStatusText] = useState('Requesting camera access...')
  const videoRef = useRef<HTMLVideoElement>(null)
  const streamRef = useRef<MediaStream | null>(null)

  const faceModelRef = useRef<faceLandmarksDetection.FaceLandmarksDetector | null>(null)
  const objectModelRef = useRef<cocoSsd.ObjectDetection | null>(null)

  const noFaceStreak = useRef(0)
  const multiFaceStreak = useRef(0)
  const lookingAwayStreak = useRef(0)
  const lastFlagTime = useRef<Record<string, number>>({})

  function tryFlag(type: string) {
    const now = Date.now()
    const last = lastFlagTime.current[type] ?? 0
    if (now - last > COOLDOWN_MS) {
      lastFlagTime.current[type] = now
      onFlag(type)
    }
  }

  useEffect(() => {
    if (!active) return
    let cancelled = false
    let intervalId: number | undefined

    async function setup() {
      if (!navigator.mediaDevices?.getUserMedia) {
        setStatus('unsupported')
        setStatusText('Camera not supported in this browser.')
        return
      }

      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: { width: 320, height: 240 } })
        if (cancelled) return
        streamRef.current = stream
        if (videoRef.current) {
          videoRef.current.srcObject = stream
          await videoRef.current.play()
        }
      } catch {
        setStatus('denied')
        setStatusText('Camera access denied - proceeding without video monitoring.')
        return
      }

      setStatusText('Loading detection models...')
      await tf.ready()

      const faceModel = await faceLandmarksDetection.createDetector(
        faceLandmarksDetection.SupportedModels.MediaPipeFaceMesh,
        { runtime: 'tfjs', maxFaces: 3 }
      )
      const objectModel = await cocoSsd.load()

      if (cancelled) return
      faceModelRef.current = faceModel
      objectModelRef.current = objectModel

      setStatus('ready')
      setStatusText('Camera active - monitoring')

      intervalId = window.setInterval(runDetection, DETECT_INTERVAL_MS)
    }

    async function runDetection() {
      const video = videoRef.current
      if (!video || video.readyState < 2 || !faceModelRef.current || !objectModelRef.current) return

      try {
        const faces = await faceModelRef.current.estimateFaces(video)

        if (faces.length === 0) {
          noFaceStreak.current += 1
          multiFaceStreak.current = 0
          if (noFaceStreak.current >= CONFIRM_TICKS) tryFlag('no_face')
        } else if (faces.length > 1) {
          multiFaceStreak.current += 1
          noFaceStreak.current = 0
          if (multiFaceStreak.current >= CONFIRM_TICKS) tryFlag('multiple_faces')
        } else {
          noFaceStreak.current = 0
          multiFaceStreak.current = 0

          // Rough head-pose heuristic: compare horizontal offset of the nose
          // tip from the midpoint between the eyes against the face width.
          // This is a heuristic proxy for "looking away," not true gaze
          // tracking - it flags a sustained sideways head turn, not exact
          // eye direction.
          const keypoints = faces[0].keypoints
          const leftEye = keypoints.find((k) => k.name === 'leftEye')
          const rightEye = keypoints.find((k) => k.name === 'rightEye')
          const noseTip = keypoints.find((k) => k.name === 'noseTip')

          if (leftEye && rightEye && noseTip) {
            const eyeMidX = (leftEye.x + rightEye.x) / 2
            const eyeDist = Math.abs(rightEye.x - leftEye.x)
            const offset = Math.abs(noseTip.x - eyeMidX)
            const ratio = eyeDist > 0 ? offset / eyeDist : 0

            if (ratio > 0.35) {
              lookingAwayStreak.current += 1
              if (lookingAwayStreak.current >= CONFIRM_TICKS) tryFlag('looking_away')
            } else {
              lookingAwayStreak.current = 0
            }
          }
        }

        const objects = await objectModelRef.current.detect(video)
        const hasPhone = objects.some((o) => o.class === 'cell phone' && o.score > 0.6)
        if (hasPhone) tryFlag('phone_detected')
      } catch {
        // A single failed detection tick shouldn't break the session - skip and retry next interval.
      }
    }

    setup()

    return () => {
      cancelled = true
      if (intervalId) window.clearInterval(intervalId)
      streamRef.current?.getTracks().forEach((t) => t.stop())
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [active])

  return { videoRef, status, statusText }
}