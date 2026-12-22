// swift junta.swift video.mov sonido.wav desfase inicio duracion salida.mp4 [ancho]
// desfase: segundos del WAV que corresponden al primer cuadro del video. inicio y duracion son del video.
import AVFoundation
import CoreMedia
let a = CommandLine.arguments; guard a.count >= 7 else { print("uso: video wav desfase inicio duracion salida [ancho]"); exit(1) }
let v = AVURLAsset(url: URL(fileURLWithPath: a[1])), s = AVURLAsset(url: URL(fileURLWithPath: a[2])); let des = Double(a[3])!, ini = Double(a[4])!, dur = Double(a[5])!; let out = URL(fileURLWithPath: a[6]); try? FileManager.default.removeItem(at: out); let ancho = a.count > 7 ? Double(a[7])! : 1080
func T(_ x: Double) -> CMTime { CMTime(seconds: x, preferredTimescale: 48000) }
let sem = DispatchSemaphore(value: 0)
Task {
    do {
        let comp = AVMutableComposition(); let vt = try await v.loadTracks(withMediaType: .video)[0]; let st = try await s.loadTracks(withMediaType: .audio)[0]
        let cv = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!, ca = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
        try cv.insertTimeRange(CMTimeRange(start: T(ini), duration: T(dur)), of: vt, at: .zero)
        let a0 = ini + des; if a0 >= 0 { try ca.insertTimeRange(CMTimeRange(start: T(a0), duration: T(dur)), of: st, at: .zero) } else { try ca.insertTimeRange(CMTimeRange(start: .zero, duration: T(dur + a0)), of: st, at: T(-a0)) }
        let tam = try await vt.load(.naturalSize); let k = ancho / tam.width; let alto = (tam.height * k / 2).rounded() * 2
        let vc = AVMutableVideoComposition(); vc.renderSize = CGSize(width: ancho, height: alto); vc.frameDuration = CMTime(value: 1, timescale: 60); let ins = AVMutableVideoCompositionInstruction(); ins.timeRange = CMTimeRange(start: .zero, duration: T(dur)); let l = AVMutableVideoCompositionLayerInstruction(assetTrack: cv); l.setTransform(CGAffineTransform(scaleX: k, y: alto / tam.height), at: .zero)
        l.setOpacityRamp(fromStartOpacity: 1, toEndOpacity: 0, timeRange: CMTimeRange(start: T(dur - 0.5), duration: T(0.5))); ins.layerInstructions = [l]; vc.instructions = [ins]
        let mix = AVMutableAudioMix(); let p = AVMutableAudioMixInputParameters(track: ca); p.setVolumeRamp(fromStartVolume: 0, toEndVolume: 1, timeRange: CMTimeRange(start: .zero, duration: T(0.15))); p.setVolumeRamp(fromStartVolume: 1, toEndVolume: 0, timeRange: CMTimeRange(start: T(dur - 0.8), duration: T(0.8))); mix.inputParameters = [p]
        let e = AVAssetExportSession(asset: comp, presetName: AVAssetExportPresetHighestQuality)!; e.videoComposition = vc; e.audioMix = mix; e.shouldOptimizeForNetworkUse = true
        try await e.export(to: out, as: .mp4); print("listo", out.path, Int(ancho), Int(alto))
    } catch { print("FALLO", error) }
    sem.signal()
}
sem.wait()
