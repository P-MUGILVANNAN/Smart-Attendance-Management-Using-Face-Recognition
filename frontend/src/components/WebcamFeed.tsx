import React, { useRef, useEffect, useState, useCallback } from 'react';
import { Camera, CameraOff, RefreshCw, AlertCircle } from 'lucide-react';

interface WebcamFeedProps {
  onFrameCapture?: (base64Image: string) => void;
  isStreaming?: boolean;
  captureIntervalMs?: number;
  overlayChildren?: React.ReactNode;
}

export const WebcamFeed: React.FC<WebcamFeedProps> = ({
  onFrameCapture,
  isStreaming = false,
  captureIntervalMs = 800,
  overlayChildren,
}) => {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [hasPermission, setHasPermission] = useState<boolean | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Initialize camera stream
  useEffect(() => {
    let stream: MediaStream | null = null;

    const startCamera = async () => {
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: {
            width: { ideal: 640 },
            height: { ideal: 480 },
            facingMode: 'user',
          },
          audio: false,
        });

        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
        setHasPermission(true);
        setErrorMsg(null);
      } catch (err: any) {
        setHasPermission(false);
        setErrorMsg(err.message || 'Unable to access web camera.');
      }
    };

    startCamera();

    return () => {
      if (stream) {
        stream.getTracks().forEach((track) => track.stop());
      }
    };
  }, []);

  // Frame capturing loop
  useEffect(() => {
    if (!isStreaming || !hasPermission || !onFrameCapture) return;

    const interval = setInterval(() => {
      if (videoRef.current && canvasRef.current) {
        const video = videoRef.current;
        const canvas = canvasRef.current;

        if (video.readyState === 4) {
          canvas.width = video.videoWidth || 640;
          canvas.height = video.videoHeight || 480;
          const ctx = canvas.getContext('2d');
          if (ctx) {
            ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
            const base64Data = canvas.toDataURL('image/jpeg', 0.85);
            onFrameCapture(base64Data);
          }
        }
      }
    }, captureIntervalMs);

    return () => clearInterval(interval);
  }, [isStreaming, hasPermission, captureIntervalMs, onFrameCapture]);

  return (
    <div className="relative w-full aspect-video bg-slate-900 rounded-2xl overflow-hidden shadow-inner border border-slate-800">
      <video
        ref={videoRef}
        autoPlay
        playsInline
        muted
        className="w-full h-full object-cover transform -scale-x-100"
      />
      <canvas ref={canvasRef} className="hidden" />

      {/* Visual Scanning Line when active */}
      {isStreaming && (
        <div className="absolute inset-x-0 h-0.5 bg-gradient-to-r from-transparent via-cyan-400 to-transparent shadow-[0_0_12px_rgba(34,211,238,0.8)] animate-radar pointer-events-none" />
      )}

      {/* Permission / Error State */}
      {hasPermission === false && (
        <div className="absolute inset-0 bg-slate-900/95 flex flex-col items-center justify-center p-6 text-center text-slate-300">
          <AlertCircle className="w-12 h-12 text-rose-500 mb-3" />
          <h4 className="font-semibold text-white text-lg">Camera Access Denied</h4>
          <p className="text-sm text-slate-400 max-w-sm mt-1">{errorMsg}</p>
          <p className="text-xs text-slate-500 mt-4">Please grant camera permissions in your browser address bar.</p>
        </div>
      )}

      {/* Dynamic Overlay Elements */}
      {overlayChildren}
    </div>
  );
};

