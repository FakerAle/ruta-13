// swift aligera.swift entrada.mp4 salida.mp4 [megabits=6] : mismo tamano, menos peso (H.264 + AAC).
import AVFoundation
let a = CommandLine.arguments, ent = AVURLAsset(url: URL(fileURLWithPath: a[1])), sal = URL(fileURLWithPath: a[2]), mb = a.count > 3 ? Double(a[3])! : 6; try? FileManager.default.removeItem(at: sal)
let sem = DispatchSemaphore(value: 0)
Task {
    do {
        let v = try await ent.loadTracks(withMediaType: .video)[0], s = try await ent.loadTracks(withMediaType: .audio)[0], t = try await v.load(.naturalSize)
        let r = try AVAssetReader(asset: ent), w = try AVAssetWriter(outputURL: sal, fileType: .mp4); w.shouldOptimizeForNetworkUse = true
        let rv = AVAssetReaderTrackOutput(track: v, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange]), rs = AVAssetReaderTrackOutput(track: s, outputSettings: [AVFormatIDKey: kAudioFormatLinearPCM])
        let wv = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: Int(t.width), AVVideoHeightKey: Int(t.height), AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: Int(mb * 1_000_000), AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel]])
        let ws = AVAssetWriterInput(mediaType: .audio, outputSettings: [AVFormatIDKey: kAudioFormatMPEG4AAC, AVSampleRateKey: 48000, AVNumberOfChannelsKey: 2, AVEncoderBitRateKey: 160000])
        r.add(rv); r.add(rs); w.add(wv); w.add(ws); r.startReading(); w.startWriting(); w.startSession(atSourceTime: .zero); let g = DispatchGroup()
        for (i, o) in [(wv, rv), (ws, rs)] { g.enter(); var fin = false; i.requestMediaDataWhenReady(on: DispatchQueue(label: "c\(i.mediaType.rawValue)")) { while i.isReadyForMoreMediaData && !fin { if let b = o.copyNextSampleBuffer() { i.append(b) } else { fin = true; i.markAsFinished(); g.leave() } } } }
        g.notify(queue: .global()) { w.finishWriting { _ = r.status; print(w.status == .completed ? "listo" : "FALLO \(String(describing: w.error))"); sem.signal() } }
    } catch { print("FALLO", error); sem.signal() }
}
sem.wait()
