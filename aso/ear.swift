// swift ear.swift <locale> <wav>...         JSON lines: the numbers 0 to 999 in words, then what macOS hears in each file
// swift ear.swift --install <locale>        fetch Apple's speech model for that language first
// Runs on this Mac only. Exit 3: this Mac or macOS cannot do it, 4: the model is not installed.
import AVFoundation
import Speech

func stop(_ code: Int32, _ why: String) -> Never {
    FileHandle.standardError.write((why + "\n").data(using: .utf8)!)
    exit(code)
}

#if compiler(>=6.2)
@available(macOS 26, *)
func listen(_ arguments: [String]) async throws {
    let install = arguments.first == "--install"
    let args = arguments.dropFirst(install ? 1 : 0)
    guard let wanted = args.first, SpeechTranscriber.isAvailable,
          let locale = await SpeechTranscriber.supportedLocale(equivalentTo: Locale(identifier: wanted))
    else { stop(3, "macOS cannot listen to this language") }

    func reserve() async throws {       // macOS keeps five languages for all Swift scripts together
        let held = await AssetInventory.reservedLocales
        if held.count >= AssetInventory.maximumReservedLocales, !held.contains(where: { $0.identifier == locale.identifier }) {
            await AssetInventory.release(reservedLocale: held[0])
        }
        try await AssetInventory.reserve(locale: locale)
    }
    if install {
        try await reserve()
        let module = SpeechTranscriber(locale: locale, preset: .transcription)
        try await AssetInventory.assetInstallationRequest(supporting: [module])?.downloadAndInstall()
    }
    guard await SpeechTranscriber.installedLocales.contains(where: { $0.identifier == locale.identifier })
    else { stop(4, "no speech model for \(wanted)") }
    try await reserve()

    func say<T: Encodable>(_ value: T) throws {
        print(String(decoding: try JSONEncoder().encode(value), as: UTF8.self))
    }
    let speller = NumberFormatter()
    speller.numberStyle = .spellOut
    speller.locale = locale
    try say((0...999).map { speller.string(from: $0 as NSNumber)! })
    for path in args.dropFirst() {
        let module = SpeechTranscriber(locale: locale, preset: .transcription)
        let analyzer = SpeechAnalyzer(modules: [module])
        async let heard = module.results.reduce(into: "") { $0 += String($1.text.characters) }
        if let last = try await analyzer.analyzeSequence(from: AVAudioFile(forReading: URL(fileURLWithPath: path))) {
            try await analyzer.finalizeAndFinish(through: last)
        } else {
            await analyzer.cancelAndFinishNow()
        }
        try say(await heard)
    }
}

if #available(macOS 26, *) {
    do { try await listen(Array(CommandLine.arguments.dropFirst())) } catch { stop(1, error.localizedDescription) }
} else {
    stop(3, "needs macOS 26")
}
#else
stop(3, "needs macOS 26 with its own Xcode or command line tools")
#endif
