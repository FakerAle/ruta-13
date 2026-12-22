// swift cuadros.swift video carpeta t1 t2 ... : saca cuadros en esos segundos
import AVFoundation
import AppKit
let a = CommandLine.arguments; let v = AVURLAsset(url: URL(fileURLWithPath: a[1])); let g = AVAssetImageGenerator(asset: v); g.requestedTimeToleranceBefore = .zero; g.requestedTimeToleranceAfter = .zero; g.maximumSize = CGSize(width: 400, height: 900)
let sem = DispatchSemaphore(value: 0)
Task { print("dura", try await v.load(.duration).seconds); for x in a.dropFirst(3) { do { let (im, t) = try await g.image(at: CMTime(seconds: Double(x)!, preferredTimescale: 6000)); let d = NSBitmapImageRep(cgImage: im).representation(using: .png, properties: [:])!; try d.write(to: URL(fileURLWithPath: a[2] + "/c_" + x + ".png")); print(x, t.seconds) } catch { print(x, "no", error.localizedDescription) } }; sem.signal() }
sem.wait()
