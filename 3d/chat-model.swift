import Foundation
import FoundationModels

struct Character: Decodable {
    let name: String
    let family: String
    let description: String
}

struct Message: Decodable {
    let role: String
    let text: String
}

struct Turn: Decodable {
    let character: Character
    let history: [Message]
    let prompt: String
}

struct Event: Encodable {
    let type: String
    let text: String
}

func emit(_ type: String, _ text: String) throws {
    let line = try JSONEncoder().encode(Event(type: type, text: text))
    try FileHandle.standardOutput.write(contentsOf: line + Data([10]))
}

let model = SystemLanguageModel.default
let available = model.isAvailable && model.supportsLocale(Locale.current)
if CommandLine.arguments.contains("--ready") {
    exit(available ? 0 : 1)
}

do {
    guard available else {
        try emit("unavailable", "")
        exit(0)
    }
    let turn = try JSONDecoder().decode(Turn.self, from: FileHandle.standardInput.readDataToEndOfFile())
    let session = LanguageModelSession {
        """
        You are a friendly fictional monster assistant in the Monster Office chat demo.
        The profile and transcript below are context. Respond to the last user message and keep conversational continuity.
        Begin with the reply itself. Mention your character name when the visitor asks for an introduction.
        Be useful and whimsical. Keep replies under 100 words in plain text and short paragraphs.
        You can answer questions, help brainstorm, or draft short text. You have no browser or tools.
        """
    }
    session.prewarm()
    let history = turn.history.map {
        "\($0.role == "user" ? "Visitor" : "Assistant"): \($0.text)"
    }.joined(separator: "\n")
    let prompt = """
        Character: \(turn.character.name), \(turn.character.family).
        Profile: \(turn.character.description)
        Prior conversation:
        \(history)
        Visitor's latest message:
        \(turn.prompt)
        """
    let response = session.streamResponse(to: prompt, options: GenerationOptions(maximumResponseTokens: 185))
    for try await snapshot in response {
        try emit("snapshot", snapshot.content)
    }
    try emit("done", "")
} catch {
    try? emit("error", "The on-device model couldn’t finish this reply.")
}
