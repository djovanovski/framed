// swift film.swift <page.html> <seconds> <out.mp4> [sound]...      the video page as a film without a voice, with only what macOS has
// WebKit draws each picture, AVFoundation writes the file. The page is the one HyperFrames gets: it has window.__timelines.root,
// and scenes (.clip) with data-start and data-duration.
import AVFoundation
import WebKit

func stop(_ why: String) -> Never {
    FileHandle.standardError.write((why + "\n").data(using: .utf8)!)
    exit(1)
}

var size = CGSize(width: 1080, height: 1920)       // the page's own, see load()
let fps: Int32 = 30

@MainActor
func load(_ page: URL) async throws -> WKWebView {
    let web = WKWebView(frame: CGRect(origin: .zero, size: size))
    web.loadFileURL(page, allowingReadAccessTo: page.deletingLastPathComponent())
    let ready = "document.readyState === 'complete' && !!(window.__timelines && window.__timelines.root)"
    var waited = 0
    while (try? await web.evaluateJavaScript(ready)) as? Bool != true {
        waited += 1
        if waited > 300 { stop("the page did not load in 30 seconds. It needs the internet for one small file, GSAP") }
        try await Task.sleep(nanoseconds: 100_000_000)
    }
    let root = try await web.evaluateJavaScript("[+document.querySelector('#root').dataset.width, +document.querySelector('#root').dataset.height]") as? [Double]
    if let root, root.count == 2, root[0] > 0, root[1] > 0 {       // an App Preview is 886x1920, the others 1080x1920
        size = CGSize(width: root[0], height: root[1])
        web.frame = CGRect(origin: .zero, size: size)
    }
    _ = try await web.callAsyncJavaScript("await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode()))",
                                          contentWorld: .page)
    return web
}

/// The page as it is at that second.
@MainActor
func picture(_ web: WKWebView, at second: Double) async throws -> CGImage {
    let shot = WKSnapshotConfiguration()
    shot.snapshotWidth = NSNumber(value: Double(size.width))
    let seek = """
        for (const s of document.querySelectorAll('.clip')) {
            const a = +s.dataset.start; s.style.visibility = t >= a - 1e-6 && t < a + +s.dataset.duration - 1e-6 ? 'visible' : 'hidden'
        }
        window.__timelines.root.time(t)
        """
    _ = try await web.callAsyncJavaScript(seek, arguments: ["t": second], contentWorld: .page)
    let picture = try await web.takeSnapshot(configuration: shot)
    guard let image = picture.cgImage(forProposedRect: nil, context: nil, hints: nil) else { stop("WebKit drew nothing") }
    return image
}

@MainActor
func film(_ page: URL, _ seconds: Double, _ out: URL, _ sounds: [URL]) async throws {
    let web = try await load(page)
    let writer = try AVAssetWriter(outputURL: out, fileType: .mp4)
    writer.shouldOptimizeForNetworkUse = true
    let video = AVAssetWriterInput(mediaType: .video, outputSettings: [
        AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: size.width, AVVideoHeightKey: size.height,
        AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2,
                                    AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2,
                                    AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2],
        AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 11_000_000, AVVideoProfileLevelKey: AVVideoProfileLevelH264High40]])
    let frames = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: video, sourcePixelBufferAttributes: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
        kCVPixelBufferWidthKey as String: size.width, kCVPixelBufferHeightKey as String: size.height])
    writer.add(video)

    var sound: (AVAssetReader, AVAssetReaderOutput, AVAssetWriterInput)?
    let length = CMTime(seconds: seconds, preferredTimescale: 600)
    if !sounds.isEmpty {      // all of them at once, mixed into one track
        let mixed = AVMutableComposition(), mix = AVMutableAudioMix()
        for url in sounds {
            let asset = AVURLAsset(url: url)
            guard let track = try await asset.loadTracks(withMediaType: .audio).first else { stop("no sound in \(url.lastPathComponent)") }
            let have = try await asset.load(.duration)
            if have < length { print("WARNING: \(url.lastPathComponent) is shorter than the video, so it stops early") }
            let into = mixed.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
            try into.insertTimeRange(CMTimeRange(start: .zero, duration: min(have, length)), of: track, at: .zero)
            let level = AVMutableAudioMixInputParameters(track: into)
            level.setVolumeRamp(fromStartVolume: 1, toEndVolume: 0, timeRange: CMTimeRange(start: length - CMTime(value: 720, timescale: 600), end: length))
            mix.inputParameters.append(level)
        }
        let reader = try AVAssetReader(asset: mixed)
        let pcm = AVAssetReaderAudioMixOutput(audioTracks: mixed.tracks(withMediaType: .audio), audioSettings: [
            AVFormatIDKey: kAudioFormatLinearPCM, AVSampleRateKey: 48000, AVNumberOfChannelsKey: 2])
        pcm.audioMix = mix
        reader.timeRange = CMTimeRange(start: .zero, duration: length)
        reader.add(pcm)
        let input = AVAssetWriterInput(mediaType: .audio, outputSettings: [
            AVFormatIDKey: kAudioFormatMPEG4AAC, AVSampleRateKey: 48000, AVNumberOfChannelsKey: 2, AVEncoderBitRateKey: 256_000])
        writer.add(input)
        sound = (reader, pcm, input)
    }
    guard writer.startWriting() else { throw writer.error! }
    writer.startSession(atSourceTime: .zero)
    if let (reader, pcm, input) = sound {
        reader.startReading()
        input.requestMediaDataWhenReady(on: DispatchQueue(label: "music")) {
            while input.isReadyForMoreMediaData {
                guard let piece = pcm.copyNextSampleBuffer() else { return input.markAsFinished() }
                input.append(piece)
            }
        }
    }

    for n in 0..<Int32((seconds * Double(fps)).rounded()) {
        let image = try await picture(web, at: Double(n) / Double(fps))
        while !video.isReadyForMoreMediaData {
            if writer.status == .failed { throw writer.error! }
            try await Task.sleep(nanoseconds: 2_000_000)
        }
        var made: CVPixelBuffer?
        CVPixelBufferPoolCreatePixelBuffer(nil, frames.pixelBufferPool!, &made)
        let buffer = made!
        CVPixelBufferLockBaseAddress(buffer, [])
        let canvas = CGContext(data: CVPixelBufferGetBaseAddress(buffer), width: Int(size.width), height: Int(size.height), bitsPerComponent: 8,
                               bytesPerRow: CVPixelBufferGetBytesPerRow(buffer), space: CGColorSpace(name: CGColorSpace.sRGB)!,
                               bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
        canvas.interpolationQuality = .high
        canvas.draw(image, in: CGRect(origin: .zero, size: size))
        CVPixelBufferUnlockBaseAddress(buffer, [])
        guard frames.append(buffer, withPresentationTime: CMTime(value: CMTimeValue(n), timescale: fps)) else { throw writer.error! }
    }
    video.markAsFinished()
    await writer.finishWriting()
    if writer.status != .completed { throw writer.error! }
}

// swift film.swift --stills <page.html> <folder> <second>...      one picture for each of those seconds
@MainActor
func stills(_ page: URL, _ folder: URL, _ seconds: [Double]) async throws {
    let web = try await load(page)
    for (n, second) in seconds.enumerated() {
        let image = NSBitmapImageRep(cgImage: try await picture(web, at: second))
        try image.representation(using: .png, properties: [:])!.write(to: folder.appendingPathComponent("still\(n).png"))
    }
}

// swift film.swift --sheet <in.mp4> <out.png>      two pictures a second, side by side, to look the whole video over
@MainActor
func sheet(_ film: URL, _ out: URL) async throws {
    let asset = AVURLAsset(url: film), across = 10, w = 200, h = 356
    let count = max(1, Int(try await asset.load(.duration).seconds * 2))
    let eye = AVAssetImageGenerator(asset: asset)
    eye.maximumSize = CGSize(width: w, height: h)
    eye.requestedTimeToleranceBefore = .zero
    eye.requestedTimeToleranceAfter = .zero
    let rows = (count + across - 1) / across
    let canvas = CGContext(data: nil, width: across * w, height: rows * h, bitsPerComponent: 8, bytesPerRow: 0,
                           space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    for n in 0..<count {
        let image = try await eye.image(at: CMTime(value: CMTimeValue(n), timescale: 2)).image
        canvas.draw(image, in: CGRect(x: n % across * w, y: (rows - 1 - n / across) * h, width: w, height: h))
    }
    try NSBitmapImageRep(cgImage: canvas.makeImage()!).representation(using: .png, properties: [:])!.write(to: out)
}

let given = CommandLine.arguments.dropFirst().map { $0 }
let looking = given.first == "--sheet", drafting = given.first == "--stills"
guard given.count >= 3, looking || drafting || Double(given[1]) != nil else { stop("film.swift <page.html> <seconds> <out.mp4> [sound]...") }
NSApplication.shared.setActivationPolicy(.prohibited)       // no icon in the Dock
Task { @MainActor in
    do {
        if looking {
            try await sheet(URL(fileURLWithPath: given[1]), URL(fileURLWithPath: given[2]))
            exit(0)
        }
        if drafting {
            try await stills(URL(fileURLWithPath: given[1]), URL(fileURLWithPath: given[2]), given.dropFirst(3).compactMap(Double.init))
            exit(0)
        }
        try await film(URL(fileURLWithPath: given[0]), Double(given[1])!, URL(fileURLWithPath: given[2]), given.dropFirst(3).map { URL(fileURLWithPath: $0) })
        exit(0)
    } catch { stop("\(error)") }
}
NSApplication.shared.run()
